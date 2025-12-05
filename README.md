# MirrorDrive 

This repository provides a physics-based simulation of a 1:10 scale F1TENTH-style RC car together with a closed-loop racetrack environment. The setup is designed as a compact yet realistic testbed for developing and evaluating:

- classical control algorithms,
- motion planning and trajectory tracking methods, and
- AI-based approaches such as reinforcement learning or end-to-end driving networks.

Out of the box, the environment can be used to:

1. Spawn the 1:10 scale vehicle on the track in simulation.
2. Stream camera and lidar data via ROS 2 topics.
3. Plug in custom perception and control nodes for autonomous driving experiments.

This makes the project a convenient starting point for rapid prototyping of perception–control pipelines and sim-to-real experiments with F1TENTH-like platforms.

## Sensors

The simulated vehicle mirrors a real 1:10-scale RC car equipped with the following sensors:

- **LiDAR**  
  - RPLIDAR A2M12 (360° planar LiDAR)

- **Cameras**
  - Raspberry Pi v3
  - Intel RealSense D435i

The same sensor configuration is available on the physical platform, which makes it possible to transfer perception and control pipelines from simulation to the real vehicle with minimal changes.

---

## Requirements

- ROS 2 **Humble**
- **Gazebo Sim Harmonic**
- **RViz2**
- `ros_gz` (ROS–Gazebo bridge)

---

## Running MirrorDrive on Your Local Machine

0. Install **ROS 2 Humble**

Follow the official ROS 2 Humble installation guide:  
[ROS 2 Humble installation](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)

1. Install **Gazebo Sim (Harmonic)** and the ROS–Gazebo bridge for Humble

For more details on Gazebo–ROS integration, see:  
[Gazebo Sim + ROS 2 integration](https://gazebosim.org/docs/latest/ros_installation/)

Then install the bridge packages (for ROS 2 Humble):

```bash
sudo apt-get update
sudo apt-get install ros-humble-ros-gz
sudo apt-get install ros-humble-ros-gzharmonic
```

2. Set environment variables:

```bash
mkdir -p your_path/.gazebo/models
cp -r your_path/MirrorDrive_ws/src/mirrordrive/worlds/A2se_mappe your_path/.gazebo/models/
cp -r your_path/MirrorDrive_ws/src/mirrordrive/worlds/A2se_mappe_OL your_path/.gazebo/models/
export IGN_GAZEBO_RESOURCE_PATH=$IGN_GAZEBO_RESOURCE_PATH:your_path/.gazebo/models
```
If you also want this to be set automatically every time you open a new terminal (recommended), add the following line to your ~/.bashrc:

```bash
echo 'export IGN_GAZEBO_RESOURCE_PATH=$IGN_GAZEBO_RESOURCE_PATH:your_path/.gazebo/models' >> ~/.bashrc
source ~/.bashrc
```

## Typical Workflow

A common workflow when using MirrorDrive is:

1. **Start the simulation**
   ```bash
   cd your_path/MirrorDrive_ws
   colcon build && source install/setup.bash
   ros2 launch mirrordrive rc_car_spawn.launch.py
   ```

2. **Start AI-based road segmentation and PD lane-keeping controller**
    Open a new terminal:
    ```bash
    cd your_path/MirrorDrive_ws
    source install/setup.bash
    ros2 run roadseg roadSegnode
    ```
> **Note:**  
> To use the AI-based road segmentation, a segmentation model must be trained first  
> (e.g., a YOLOv8 segmentation model).  
> The trained model file (e.g., `best.pt`) has to be placed in:
>
> `your_path/MirrorDrive_ws/src/roadseg/roadseg/segModels`
>
> Make sure the filename in this folder matches the path used in `roadSegnode.py`.


## Docker-Based Installation

The simulation can also be executed using Docker, which ensures a consistent environment across different systems.

### Prerequisites
- Docker
- Docker Compose
- NVIDIA Container Toolkit (for GPU support)

### Steps to Run with Docker
```bash
docker compose up --build

docker exec -it mirrordrive_sim /bin/bash

ros2 launch mirrordrive rc_car_spawn.launch.py
```


To simulation can be seen in a web-browser: [localhost:8080](http://localhost:8080/vnc.html)
