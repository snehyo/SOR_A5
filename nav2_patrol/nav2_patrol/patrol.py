#!/usr/bin/env python3

import rclpy
import time
from rclpy.node import Node
from rclpy.action import ActionClient

from nav2_msgs.action import FollowWaypoints
from geometry_msgs.msg import PoseStamped


class WaypointFollower(Node):

    def __init__(self):
        super().__init__('waypoint_follower')

        self._action_client = ActionClient(
            self,
            FollowWaypoints,
            '/follow_waypoints'
        )

        self.send_goal()

    def create_pose(self, x, y, qz, qw):

        pose = PoseStamped()

        pose.header.frame_id = "map"
        pose.header.stamp = self.get_clock().now().to_msg()

        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = 0.0

        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw

        return pose

    def send_goal(self):

        self._action_client.wait_for_server()

        time.sleep(2)

        self.get_logger().info("Sending waypoints...")

        goal_msg = FollowWaypoints.Goal()

        goal_msg.poses = [

            self.create_pose(
                5.012,
                1.563,
                0.012,
                1.000
            ),

            self.create_pose(
                3.104,
                -3.376,
                0.729,
                0.685
            ),

            self.create_pose(
                -2.395,
                -4.460,
                0.650,
                0.760
            ),

        ]

        self.get_logger().info("Sending waypoints...")

        send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):

        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().info("Goal rejected")
            return

        self.get_logger().info("Goal accepted")

        result_future = goal_handle.get_result_async()

        result_future.add_done_callback(self.result_callback)

    def feedback_callback(self, feedback_msg):

        feedback = feedback_msg.feedback

        self.get_logger().info(
            f"Currently travelling to waypoint {feedback.current_waypoint + 1}"
        )

    def result_callback(self, future):

        result = future.result().result

        self.get_logger().info("Finished all waypoints!")

        self.get_logger().info(
            f"Missed Waypoints: {result.missed_waypoints}"
        )

        rclpy.shutdown()


def main(args=None):

    rclpy.init(args=args)

    node = WaypointFollower()

    rclpy.spin(node)


if __name__ == "__main__":
    main()