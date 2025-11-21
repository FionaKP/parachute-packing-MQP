#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial
import time

class ESP32Node(Node):
    def __init__(self):
        super().__init__('esp32_controller')
        
        # Connect to ESP32
        try:
            self.ser = serial.Serial('/dev/ttyUSB1', 115200, timeout=1)
            time.sleep(2)  # Wait for connection to establish
            self.get_logger().info('Connected to ESP32!')
        except Exception as e:
            self.get_logger().error(f'Failed to connect to ESP32: {e}')
            return
        
        # Subscriber: Listen for LED commands
        self.subscription = self.create_subscription(
            String,
            'esp32/led_command',
            self.led_command_callback,
            10)
        
        # Publisher: Send button press messages
        self.publisher = self.create_publisher(String, 'esp32/button_status', 10)
        
        # Timer: Check for button presses from ESP32
        self.timer = self.create_timer(0.1, self.check_esp32_messages)
        
        self.get_logger().info('ESP32 Controller Node Started!')
        self.get_logger().info('Publish to /esp32/led_command with "on" or "off"')
        self.get_logger().info('Subscribe to /esp32/button_status for button presses')
    
    def led_command_callback(self, msg):
        """Handle LED commands from ROS"""
        command = msg.data.lower()
        
        if command == 'on':
            self.ser.write(b'1')
            self.get_logger().info('LED turned ON')
        elif command == 'off':
            self.ser.write(b'0')
            self.get_logger().info('LED turned OFF')
        else:
            self.get_logger().warn(f'Unknown command: {command}')
    
    def check_esp32_messages(self):
        """Check for messages from ESP32 (button presses)"""
        if self.ser.in_waiting > 0:
            try:
                msg = self.ser.readline().decode().strip()
                if 'BUTTON_PRESSED' in msg:
                    self.get_logger().info('Button pressed on ESP32!')
                    button_msg = String()
                    button_msg.data = 'pressed'
                    self.publisher.publish(button_msg)
            except:
                pass
    
    def __del__(self):
        """Clean up serial connection"""
        if hasattr(self, 'ser'):
            self.ser.close()

def main(args=None):
    rclpy.init(args=args)
    node = ESP32Node()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()