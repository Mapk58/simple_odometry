#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Quaternion
import math, time

class OdomPublisher(Node):
    def __init__(self):
        super().__init__('odom_publisher')
        self.pub = self.create_publisher(Odometry, '/mavros/odometry/out', 10)
        self.start = time.time()
        self.timer = self.create_timer(0.05, self.tick)

    def tick(self):
        t = time.time() - self.start

        r = 5.0
        w = 0.2
        
        x = r * math.cos(w * t)
        y = r * math.sin(w * t)
        z = 2.0 + 0.2 * math.sin(w * t * 0.5)

        yaw = math.atan2(r * w * math.cos(w * t), -r * w * math.sin(w * t))

        q = Quaternion()
        q.z = math.sin(yaw * 0.5)
        q.w = math.cos(yaw * 0.5)

        msg = Odometry()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'map'
        msg.child_frame_id = 'base_link'

        msg.pose.pose.position.x = x
        msg.pose.pose.position.y = y
        msg.pose.pose.position.z = z
        msg.pose.pose.orientation = q
        msg.pose.covariance = [0.0] * 36
        msg.pose.covariance[0] = 0.05   # X
        msg.pose.covariance[7] = 0.05   # Y
        msg.pose.covariance[14] = 0.05  # Z
        msg.pose.covariance[21] = 0.05  # Roll
        msg.pose.covariance[28] = 0.05  # Pitch
        msg.pose.covariance[35] = 0.05  # Yaw

        msg.twist.twist.linear.x = -r * w * math.sin(w * t)
        msg.twist.twist.linear.y =  r * w * math.cos(w * t)
        msg.twist.twist.linear.z =  0.1 * math.cos(w * t * 0.5)
        msg.twist.twist.angular.z = w
        msg.twist.covariance = [0.0] * 36
        msg.twist.covariance[0] = 0.1   # Vx
        msg.twist.covariance[7] = 0.1   # Vy
        msg.twist.covariance[14] = 0.1  # Vz
        msg.twist.covariance[21] = 0.1  # wx
        msg.twist.covariance[28] = 0.1  # wy
        msg.twist.covariance[35] = 0.1  # wz


        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    n = OdomPublisher()
    try:
        rclpy.spin(n)
    except KeyboardInterrupt:
        pass
    n.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
