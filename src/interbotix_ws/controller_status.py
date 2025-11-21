#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
import os
import time

class ControllerStatus(Node):
    def __init__(self):
        super().__init__('controller_status')
        self.subscription = self.create_subscription(
            Joy,
            '/wx200/commands/joy_raw',
            self.joy_callback,
            10)
        
        self.latest_joy = None
        
        # Create a timer to periodically update the display
        self.timer = self.create_timer(0.1, self.update_display)
        
        print("Controller status monitor started!")

    def joy_callback(self, msg):
        self.latest_joy = msg

    def update_display(self):
        if self.latest_joy is None:
            return
        
        # Clear screen
        os.system('clear')
        
        print("=" * 60)
        print("Xbox One Controller Real-time Status Monitor")
        print("=" * 60)
        print(f"Time: {time.strftime('%H:%M:%S')}")
        print()
        
        # Display button status
        print("🔘 Button Status:")
        button_names = [
            "A", "B", "X", "Y", "LB", "RB", "Back/View", "Start/Menu",
            "Xbox/Guide", "LS Press", "RS Press", "Unknown11", "Unknown12", "Unknown13", "Unknown14", "Unknown15"
        ]
        
        for i, button in enumerate(self.latest_joy.buttons):
            name = button_names[i] if i < len(button_names) else f"Button{i}"
            status = "🟢 Pressed" if button else "⚫ Released"
            print(f"  {i:2d}: {name:12s} - {status}")
        
        print()
        
        # Display axis status
        print("🎮 Axis Status:")
        axis_names = [
            "Left Stick X", "Left Stick Y", "Left Trigger", "Right Stick X", "Right Stick Y", "Right Trigger",
            "D-pad X", "D-pad Y", "Axis8", "Axis9", "Axis10", "Axis11", "Axis12", "Axis13", "Axis14", "Axis15"
        ]
        
        for i, axis in enumerate(self.latest_joy.axes):
            name = axis_names[i] if i < len(axis_names) else f"Axis{i}"
            # Use color to indicate non-zero values
            if abs(axis) > 0.1:
                status = f"🔴 {axis:7.3f}"
            else:
                status = f"⚫ {axis:7.3f}"
            print(f"  {i:2d}: {name:12s} - {status}")
        
        print()
        print("Press Ctrl+C to exit")
        print("=" * 60)

def main(args=None):
    rclpy.init(args=args)
    
    controller_status = ControllerStatus()
    
    try:
        rclpy.spin(controller_status)
    except KeyboardInterrupt:
        print("\nProgram stopped")
    
    controller_status.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()