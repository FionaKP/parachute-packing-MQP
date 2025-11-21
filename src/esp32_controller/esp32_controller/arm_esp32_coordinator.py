#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial
import time

class ArmESP32Coordinator(Node):
    def __init__(self):
        super().__init__('arm_esp32_coordinator')
        
        # Connect to ESP32
        try:
            self.ser = serial.Serial('/dev/ttyUSB1', 115200, timeout=1)
            time.sleep(2)
            self.get_logger().info('Connected to ESP32!')
        except Exception as e:
            self.get_logger().error(f'Failed to connect to ESP32: {e}')
            return
        
        # Current arm state
        self.current_pose = 'sleep'  # Start at sleep position
        
        # Publishers
        self.arm_command_pub = self.create_publisher(String, 'arm/target_pose', 10)
        
        # Subscribers
        self.arm_status_sub = self.create_subscription(
            String,
            'arm/status',
            self.arm_status_callback,
            10)
        
        # Timer to check ESP32 button
        self.timer = self.create_timer(0.1, self.check_button)
        
        self.get_logger().info('=== Arm-ESP32 Coordinator Started ===')
        self.get_logger().info(f'Current pose: {self.current_pose}')
        self.get_logger().info('Press boot button to toggle between home/sleep')
        self.get_logger().info('LED will be ON when arm is at HOME position')
    
    def check_button(self):
        """Check for button press from ESP32"""
        if self.ser.in_waiting > 0:
            try:
                msg = self.ser.readline().decode().strip()
                
                if 'BUTTON_PRESSED' in msg:
                    self.get_logger().info('=== BUTTON PRESSED ===')
                    self.toggle_pose()
                    
            except Exception as e:
                self.get_logger().error(f'Error reading ESP32: {e}')
    
    def toggle_pose(self):
        """Toggle between home and sleep positions"""
        # Determine new pose
        if self.current_pose == 'sleep':
            new_pose = 'home'
        else:
            new_pose = 'sleep'
        
        self.get_logger().info(f'Commanding arm: {self.current_pose} → {new_pose}')
        
        # Publish arm command
        arm_msg = String()
        arm_msg.data = new_pose
        self.arm_command_pub.publish(arm_msg)
        
        # Update current pose
        self.current_pose = new_pose
    
    def arm_status_callback(self, msg):
        """React to arm status updates"""
        status = msg.data
        self.get_logger().info(f'Arm status: {status}')
        
        # LED logic: ON when at home, OFF otherwise
        if status == 'at_home':
            self.ser.write(b'1')
            self.get_logger().info('LED ON - Arm at HOME')
        elif status == 'at_sleep':
            self.ser.write(b'0')
            self.get_logger().info('LED OFF - Arm at SLEEP')
        elif status == 'moving':
            self.get_logger().info('Arm is moving...')
    
    def __del__(self):
        if hasattr(self, 'ser'):
            self.ser.close()

def main(args=None):
    rclpy.init(args=args)
    node = ArmESP32Coordinator()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
