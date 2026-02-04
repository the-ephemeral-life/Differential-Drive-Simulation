from setuptools import setup
from glob import glob
import os

package_name = 'diff_drive'

setup(
    name=package_name,
    version='0.0.0',
    packages=[],
    data_files=[
        # Required by ROS 2
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),

        # Install launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py')),

        # Install URDF files
        (os.path.join('share', package_name, 'urdf'),
            glob('urdf/*.urdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='himank',
    maintainer_email='your_email@example.com',
    description='Differential drive robot simulation package',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [],
    },
)
