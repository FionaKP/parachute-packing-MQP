# WX200 Robot Arm Custom Control

Custom teleoperation package for the Interbotix WidowX-200 robot arm with Xbox One controller.

## Prerequisites

- Ubuntu 22.04
- ROS 2 Humble
- Interbotix X-Series packages

## Installation

### 1. Install ROS 2 Humble
```bash
# Follow official ROS 2 Humble installation instructions
```

### 2. Install Interbotix Packages
```bash
cd ~/ros2_ws/src
git clone https://github.com/Interbotix/interbotix_ros_manipulators.git -b humble
git clone https://github.com/Interbotix/interbotix_ros_core.git -b humble
git clone https://github.com/Interbotix/interbotix_ros_toolboxes.git -b humble

# Initialize submodules
cd interbotix_ros_core
git submodule update --init --recursive
cd ~/ros2_ws
```

### 3. Install Dependencies
```bash
sudo apt update
sudo apt install ros-humble-dynamixel-sdk \
                 ros-humble-ros2-control \
                 ros-humble-ros2-controllers \
                 ros-humble-joint-state-publisher
                 
rosdep install --from-paths src --ignore-src -r -y
```

### 4. Clone This Package
```bash
cd ~/ros2_ws/src
git clone https://github.com/YOUR_USERNAME/wx200_custom_control.git
```

### 5. Build
```bash
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

## Usage

### Simulation
```bash
ros2 launch wx200_custom_control wx200_teleop.launch.py use_sim:=true
```

### Real Hardware
```bash
ros2 launch wx200_custom_control wx200_teleop.launch.py
```

### Monitor Controller Status
```bash
ros2 run wx200_custom_control controller_status.py
```

## Xbox One Controller Mapping

See [CONTROLS.md](CONTROLS.md) for detailed button mappings.

## Configuration

Edit `config/xboxone_config.yaml` to customize button mappings.

## License

MIT