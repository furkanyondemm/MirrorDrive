FROM ros:humble
ENV ROS_VERSION=humble
ENV DEBIAN_FRONTEND=noninteractive
SHELL ["/bin/bash", "-c"]

# Dependencies
RUN apt-get update -y --fix-missing && \
    apt-get install -y python3-pip \
                       ros-${ROS_VERSION}-rviz2 

# Install GAZEBO 
RUN sudo apt-get install -y ros-${ROS_VERSION}-ros-gz

# Install python packages
RUN pip3 install matplotlib tqdm
RUN pip install torch torchvision
									
# Install OpenCV
RUN apt install -y python3-opencv
RUN apt install -y python3-cv-bridge
RUN pip install --force-reinstall numpy==1.26.0 

# Activate Plots for Matplotlib
RUN python3 -m pip install PyQt5
		
# MirrorDrive
COPY . /mirrordrive
WORKDIR /mirrordrive
RUN source /opt/ros/${ROS_VERSION}/setup.bash && \
    colcon build
    
# Copy Files for mirrordrive
WORKDIR /root/.gazebo/
RUN mkdir -p models
COPY src/mirrordrive/worlds/A2se_mappe/ /root/.gazebo/models/A2se_mappe
COPY src/mirrordrive/worlds/A2se_mappe_OL/ /root/.gazebo/models/A2se_mappe_OL
COPY src/mirrordrive/worlds/racetrack.sdf /root/.gazebo/models/racetrack.sdf

# Future entrypoint-ros.sh
RUN echo "source /opt/ros/${ROS_DISTRO}/setup.bash" >> ~/.bashrc
RUN echo "source /mirrordrive/install/setup.bash" >> ~/.bashrc
RUN echo 'export IGN_GAZEBO_RESOURCE_PATH=$IGN_GAZEBO_RESOURCE_PATH:/root/.gazebo/models/' >> ~/.bashrc
RUN echo "export XDG_RUNTIME_DIR=/mirrordrive" >> ~/.bashrc
RUN echo "export RUNLEVEL=3" >> ~/.bashrc

#COPY entrypoint-ros.sh /entrypoint-ros.sh
#RUN chmod +x /entrypoint-ros.sh
# USER ubuntu
#ENTRYPOINT ["/entrypoint-ros.sh"]
WORKDIR '/home'
ENTRYPOINT ["/bin/bash"]


