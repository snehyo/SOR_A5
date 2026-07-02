#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from trajectory_msgs.msg import JointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from sensor_msgs.msg import JointState


class MoveArm(Node):

    def __init__(self):
        super().__init__("move_arm")

        # Publisher
        self.pub = self.create_publisher(
            JointTrajectory,
            "/arm_controller/joint_trajectory",
            10
        )

        # Subscriber
        self.sub = self.create_subscription(
            JointState,
            "/joint_states",
            self.joint_state_callback,
            10
        )

        # Target joint angles (CHANGE THESE TO YOUR IK RESULTS)
        self.target = [
            0.0,    # shoulder_pan_joint
            0.60,   # shoulder_lift_joint
            1.00,   # elbow_joint
            -1.60   # wrist_joint
        ]

        self.reached = False

        # Publish every 0.5 s until target is reached
        self.timer = self.create_timer(0.5, self.send_goal)

        self.get_logger().info("MoveArm node started.")

    def send_goal(self):

        if self.reached:
            return

        msg = JointTrajectory()

        msg.joint_names = [
            "shoulder_pan_joint",
            "shoulder_lift_joint",
            "elbow_joint",
            "wrist_joint"
        ]

        point = JointTrajectoryPoint()

        point.positions = self.target
        point.velocities = [0.0] * 4
        point.accelerations = [0.0] * 4

        point.time_from_start.sec = 3
        point.time_from_start.nanosec = 0

        msg.points.append(point)

        self.pub.publish(msg)

        self.get_logger().info("Publishing trajectory...")

    def joint_state_callback(self, msg):

        if self.reached:
            return

        try:
            joint_map = dict(zip(msg.name, msg.position))

            current = [
                joint_map["shoulder_pan_joint"],
                joint_map["shoulder_lift_joint"],
                joint_map["elbow_joint"],
                joint_map["wrist_joint"]
            ]

        except KeyError:
            return

        tolerance = 0.03  # radians (~1.7°)

        if all(abs(c - t) < tolerance for c, t in zip(current, self.target)):

            self.reached = True

            self.timer.cancel()

            self.get_logger().info("=================================")
            self.get_logger().info("✓ TARGET POSITION REACHED")
            self.get_logger().info("Trajectory execution completed.")
            self.get_logger().info("Publishing stopped.")
            self.get_logger().info("=================================")


def main(args=None):

    rclpy.init(args=args)

    node = MoveArm()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()