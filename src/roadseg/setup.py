from setuptools import find_packages, setup

package_name = 'roadseg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/segModels', ['roadseg/segModels/best.pt']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Sakir Furkan Yoendem',
    maintainer_email='sakirfurkan.yoendem@th-nuernberg.de',
    description='Road segmentation node',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'roadSegnode = roadseg.roadSegnode:main',
        ],
    },
)
