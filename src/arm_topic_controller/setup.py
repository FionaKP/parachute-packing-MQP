from setuptools import setup
import os
from glob import glob

package_name = 'arm_topic_controller'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name, f'{package_name}.nodes'],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), 
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Fiona',
    maintainer_email='your_email@wpi.edu',
    description='ROS 2 node to control robot arm via topic commands',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'arm_pose_controller = arm_topic_controller.nodes.arm_pose_controller:main',
        ],
    },
)
