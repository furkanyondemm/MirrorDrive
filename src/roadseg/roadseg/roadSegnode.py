import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import os
from ament_index_python.packages import get_package_share_directory
from ultralytics import YOLO
import time

class YOLOv8SegmentationNode(Node):
    def __init__(self):
        super().__init__('yolov8_segmentation_node')
        self.get_logger().info("YOLOv8 Straßen-Segmentierungsknoten gestartet")

        pkg_share = get_package_share_directory('roadseg')
        model_path = os.path.join(pkg_share, 'segModels', 'best.pt')
        self.get_logger().info(f"Model path: {model_path}")
        self.bridge = CvBridge()
        self.model = YOLO(model_path)

        self.road_class_id = 0  # YOLO-Klassen-ID für 'Straße'

        # Abonnieren des Kamerabildes
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        # Publisher für Steuerbefehle
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        # PID-Regler Parameter
        self.kp = 0.005
        self.ki = 0.0
        self.kd = 0.001
        self.prev_error = 0
        self.integral = 0

    def pid_control(self, error):
        self.integral += error
        derivative = error - self.prev_error
        self.prev_error = error

        steuerung = self.kp * error + self.ki * self.integral + self.kd * derivative
        return steuerung
    
    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Segmentierung mit YOLOv8
            results = self.model.predict(frame, task='segment', verbose=False)[0]
            # Maske für Straße erstellen
            road_mask = np.zeros((frame.shape[0], frame.shape[1]), dtype=np.uint8)
            for seg, cls_id in zip(results.masks.xy, results.boxes.cls):
                if int(cls_id) == self.road_class_id:
                    mask = np.zeros((frame.shape[0], frame.shape[1]), dtype=np.uint8)
                    polygon = np.array([seg], dtype=np.int32)
                    cv2.fillPoly(mask, polygon, 1)
                    road_mask = np.maximum(road_mask, mask)

            # Visualisierung
            overlay = frame.copy()
            overlay[road_mask == 1] = [0, 0, 255]  # Rot einfärben
            #print("Mask unique values:", np.unique(road_mask))
    
            # Straßenmittelpunkt (Querkoordinate) bestimmen
            zeile = int(road_mask.shape[0] * 0.30)
            cv2.line(overlay, (0, zeile), (overlay.shape[1], zeile), (255, 0, 0), 2)
            indices = np.where(road_mask[zeile] == 1)[0]
            if len(indices) > 0:
                center_x = int(np.mean(indices))
                image_center_x = road_mask.shape[1] // 2
                print(f'center_x: {center_x}  image_center_x: {image_center_x}')
                fehler = center_x - image_center_x

                # PID-Regler anwenden
                winkel = self.pid_control(fehler)

                # Twist-Nachricht generieren
                twist = Twist()
                twist.linear.x = 0.55
                twist.angular.z = -max(-1.0, min(1.0, winkel))
                self.cmd_vel_pub.publish(twist)

                # Linie zur Visualisierung des Zentrums
                pt1 = (center_x, road_mask.shape[0])
                pt2 = (center_x, int(road_mask.shape[0] * 0.5))
                cv2.line(overlay, pt1, pt2, (0, 255, 0), 2)

                self.get_logger().info(f"Lenkwinkel: {winkel:.4f}, Fehler: {fehler}, Twist gesendet.")

            else:
                self.get_logger().warn("Straßenzentrum nicht gefunden. Fahrzeug wird gestoppt.")
                stop_twist = Twist()
                stop_twist.linear.x = 0.0
                stop_twist.angular.z = 0.0
                self.cmd_vel_pub.publish(stop_twist)

            # Bild anzeigen
            cv2.imshow("YOLOv8 Straßensegmentierung", overlay)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f"Fehler bei der Bildverarbeitung: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = YOLOv8SegmentationNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
