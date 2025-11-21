#!/usr/bin/env python3
"""
Arm Pose Controller Node
Subscribes to /arm/target_pose and moves the robot arm accordingly
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from interbotix_xs_modules.xs_robot.arm import InterbotixManipulatorXS


class ArmPoseController(Node):
    def __init__(self):
        super().__init__('arm_pose_controller')
        
        # Declare parameters
        self.declare_parameter('robot_model', 'wx200')
        self.declare_parameter('robot_name', 'wx200')
        
        # Get parameters
        robot_model = self.get_parameter('robot_model').value
        robot_name = self.get_parameter('robot_name').value
        
        # Initialize the robot arm
        self.get_logger().info(f'Initializing robot: {robot_model}')
        try:
            self.bot = InterbotixManipulatorXS(
                robot_model=robot_model,
                robot_name=robot_name,
                moving_time=2.0,      # 2 seconds to complete movements
                accel_time=0.5        # 0.5 seconds acceleration
            )
            self.get_logger().info('Robot arm initialized successfully!')
        except Exception as e:
            self.get_logger().error(f'Failed to initialize robot: {e}')
            raise
        
        # Subscribe to target pose commands
        self.pose_sub = self.create_subscription(
            String,
            '/arm/target_pose',
            self.pose_callback,
            10
        )
        
        # Publisher for status feedback (optional but recommended)
        self.status_pub = self.create_publisher(
            String,
            '/arm/status',
            10
        )
        
        # Track current pose
        self.current_pose = 'unknown'
        
        self.get_logger().info('Arm Pose Controller ready!')
        self.get_logger().info('Listening for commands on /arm/target_pose')
        self.get_logger().info('Publishing status on /arm/status')
        
        # Move to home on startup
        self.move_to_pose('home')
    
    def pose_callback(self, msg):
        """Handle incoming pose commands"""
        target_pose = msg.data.lower().strip()
        
        self.get_logger().info(f'Received command: "{target_pose}"')
        
        # Validate and execute the command
        if target_pose in ['home', 'sleep']:
            self.move_to_pose(target_pose)
        else:
            self.get_logger().warn(f'Unknown pose command: "{target_pose}". Valid: home, sleep')
            self.publish_status(f'error: unknown_pose_{target_pose}')
    
    def move_to_pose(self, pose_name):
        """Move the arm to the specified pose"""
        try:
            self.get_logger().info(f'Moving to {pose_name} pose...')
            self.publish_status(f'moving_to_{pose_name}')
            
            if pose_name == 'home':
                self.bot.arm.go_to_home_pose()
            elif pose_name == 'sleep':
                self.bot.arm.go_to_sleep_pose()
            
            self.current_pose = pose_name
            self.get_logger().info(f'Successfully moved to {pose_name} pose')
            self.publish_status(f'at_{pose_name}')
            
        except Exception as e:
            self.get_logger().error(f'Failed to move to {pose_name}: {e}')
            self.publish_status(f'error: {pose_name}_failed')
    
    def publish_status(self, status):
        """Publish current status"""
        msg = String()
        msg.data = status
        self.status_pub.publish(msg)
        self.get_logger().debug(f'Published status: {status}')
    
    def shutdown(self):
        """Clean shutdown"""
        self.get_logger().info('Shutting down arm controller')
        try:
            self.bot.arm.go_to_sleep_pose()
            self.bot.shutdown()
        except:
            pass


def main(args=None):
    rclpy.init(args=args)
    
    node = ArmPoseController()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Keyboard interrupt detected')
    finally:
        node.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
