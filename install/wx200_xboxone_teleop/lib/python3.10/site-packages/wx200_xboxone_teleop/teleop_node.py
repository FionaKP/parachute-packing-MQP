#!/usr/bin/env python3
"""
Xbox One Teleoperation Node for WidowX-200
Reads controller config and controls the robot arm
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from interbotix_xs_modules.xs_robot.arm import InterbotixManipulatorXS
import yaml
import os


class XboxOneTeleopNode(Node):
    def __init__(self):
        super().__init__('xboxone_teleop_node')
        
        # Declare parameters
        self.declare_parameter('robot_model', 'wx200')
        self.declare_parameter('config_file', '')
        
        # Get parameters
        robot_model = self.get_parameter('robot_model').value
        config_file = self.get_parameter('config_file').value
        
        # Load configuration
        if not config_file or not os.path.exists(config_file):
            self.get_logger().error(f'Config file not found: {config_file}')
            raise FileNotFoundError(f'Config file not found: {config_file}')
        
        with open(config_file, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.get_logger().info(f'Loaded config from: {config_file}')
        
        # Extract mappings for easy access
        self.btn = self.config['controller']['buttons']
        self.axis = self.config['controller']['axes']
        self.thresh = self.config['controller']['thresholds']
        self.gripper_cfg = self.config['controller']['gripper']
        
        # Initialize robot
        self.get_logger().info(f'Initializing robot: {robot_model}')
        self.bot = InterbotixManipulatorXS(
            robot_model=robot_model,
            robot_name=robot_model,
            moving_time=1.0,
            accel_time=0.3
        )
        
        # State tracking
        self.prev_buttons = []
        self.current_pose = 'unknown'
        self.gripper_effort = self.gripper_cfg['default_effort']
        self.flip_x = False
        self.flip_roll = False
        
        # Subscribe to joystick
        self.joy_sub = self.create_subscription(
            Joy,
            f'/{robot_model}/commands/joy_raw',
            self.joy_callback,
            10
        )
        
        self.get_logger().info('Xbox One teleoperation node ready!')
        self.get_logger().info('Press START (button 9) to move to home position')
    
    def is_button_pressed(self, msg, button_name):
        """Check if button was just pressed (rising edge)"""
        idx = self.btn.get(button_name)
        if idx is None or idx >= len(msg.buttons):
            return False
        
        # Initialize prev_buttons if needed
        if len(self.prev_buttons) != len(msg.buttons):
            self.prev_buttons = [0] * len(msg.buttons)
        
        # Rising edge: button just pressed
        pressed = msg.buttons[idx] == 1 and self.prev_buttons[idx] == 0
        return pressed
    
    def is_button_held(self, msg, button_name):
        """Check if button is currently held"""
        idx = self.btn.get(button_name)
        if idx is None or idx >= len(msg.buttons):
            return False
        return msg.buttons[idx] == 1
    
    def get_axis_value(self, msg, axis_name, apply_deadzone=True):
        """Get axis value with optional deadzone"""
        idx = self.axis.get(axis_name)
        if idx is None or idx >= len(msg.axes):
            return 0.0
        
        value = msg.axes[idx]
        
        if apply_deadzone:
            deadzone = self.thresh['joystick_deadzone']
            if abs(value) < deadzone:
                return 0.0
        
        return value
    
    def joy_callback(self, msg):
        """Handle joystick input"""
        
        # === BUTTON CONTROLS (Discrete Actions) ===
        
        # Home pose
        if self.is_button_pressed(msg, 'home_pose'):
            self.get_logger().info('Moving to HOME pose')
            self.bot.arm.go_to_home_pose()
            self.current_pose = 'home'
        
        # Sleep pose
        if self.is_button_pressed(msg, 'sleep_pose'):
            self.get_logger().info('Moving to SLEEP pose')
            self.bot.arm.go_to_sleep_pose()
            self.current_pose = 'sleep'
        
        # Pose toggle (LB)
        if self.is_button_pressed(msg, 'pose_toggle'):
            if self.current_pose == 'home':
                self.get_logger().info('Toggle: HOME -> SLEEP')
                self.bot.arm.go_to_sleep_pose()
                self.current_pose = 'sleep'
            else:
                self.get_logger().info('Toggle: -> HOME')
                self.bot.arm.go_to_home_pose()
                self.current_pose = 'home'
        
        # Gripper open/close
        if self.is_button_pressed(msg, 'gripper_open'):
            self.get_logger().info('Opening gripper')
            self.bot.gripper.release()
        
        if self.is_button_pressed(msg, 'gripper_close'):
            self.get_logger().info(f'Closing gripper (effort: {self.gripper_effort:.2f})')
            self.bot.gripper.grasp(self.gripper_effort)
        
        # Gripper pressure adjustment
        if self.is_button_pressed(msg, 'gripper_pressure_inc'):
            self.gripper_effort = min(
                self.gripper_cfg['max_effort'],
                self.gripper_effort + self.gripper_cfg['effort_step']
            )
            self.get_logger().info(f'Gripper effort increased: {self.gripper_effort:.2f}')
        
        if self.is_button_pressed(msg, 'gripper_pressure_dec'):
            self.gripper_effort = max(
                self.gripper_cfg['min_effort'],
                self.gripper_effort - self.gripper_cfg['effort_step']
            )
            self.get_logger().info(f'Gripper effort decreased: {self.gripper_effort:.2f}')
        
        # Flip controls
        if self.is_button_pressed(msg, 'flip_ee_x'):
            self.flip_x = not self.flip_x
            self.get_logger().info(f'EE X flip: {self.flip_x}')
        
        if self.is_button_pressed(msg, 'flip_ee_roll'):
            self.flip_roll = not self.flip_roll
            self.get_logger().info(f'EE Roll flip: {self.flip_roll}')
        
        # === AXIS CONTROLS (Continuous Movement) ===
        
        # Get axis values
        ee_x = self.get_axis_value(msg, 'ee_x')
        ee_z = self.get_axis_value(msg, 'ee_z')
        ee_pitch = self.get_axis_value(msg, 'ee_pitch')
        ee_roll = self.get_axis_value(msg, 'ee_roll', apply_deadzone=False)  # Trigger
        waist_cw = self.get_axis_value(msg, 'waist_cw')
        waist_ccw = self.get_axis_value(msg, 'waist_ccw', apply_deadzone=False)  # Trigger
        
        # Apply flips
        if self.flip_x:
            ee_x = -ee_x
        if self.flip_roll:
            ee_roll = -ee_roll
        
        # Movement scaling
        scale = self.thresh['movement_speed']
        
        # Move end-effector with left stick
        if abs(ee_x) > 0 or abs(ee_z) > 0:
            try:
                T_sb = self.bot.arm.get_ee_pose()
                T_sb[0, 3] += ee_x * scale  # X movement
                T_sb[2, 3] += ee_z * scale  # Z movement (up/down)
                self.bot.arm.set_ee_pose_matrix(T_sb)
                self.current_pose = 'custom'
            except Exception as e:
                self.get_logger().warn(f'Movement failed: {e}')
        
        # Waist control with triggers
        trigger_thresh = self.thresh['trigger_activation']
        
        if abs(waist_cw) > trigger_thresh or abs(waist_ccw) > trigger_thresh:
            try:
                current_waist = self.bot.arm.get_single_joint_command('waist')
                
                if abs(waist_cw) > trigger_thresh:
                    self.bot.arm.set_single_joint_position('waist', current_waist + 0.05)
                elif abs(waist_ccw) > trigger_thresh:
                    self.bot.arm.set_single_joint_position('waist', current_waist - 0.05)
            except Exception as e:
                self.get_logger().warn(f'Waist control failed: {e}')
        
        # Update previous button states
        self.prev_buttons = list(msg.buttons)
    
    def shutdown(self):
        """Clean shutdown"""
        self.get_logger().info('Shutting down Xbox One teleoperation')
        self.bot.shutdown()


def main(args=None):
    rclpy.init(args=args)
    
    node = XboxOneTeleopNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
