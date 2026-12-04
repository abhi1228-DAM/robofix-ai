import math
import time
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
from tf2_ros import Buffer, TransformListener

class Diagnostic(Node):
    def __init__(self):
        super().__init__("robofix_goal_cost_diagnostic")
        self.global_map = None
        self.local_map = None
        self.create_subscription(OccupancyGrid, "/global_costmap/costmap",
                                 lambda msg: setattr(self, "global_map", msg), 1)
        self.create_subscription(OccupancyGrid, "/local_costmap/costmap",
                                 lambda msg: setattr(self, "local_map", msg), 1)
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self, spin_thread=False)

def main():
    rclpy.init()
    node = Diagnostic()
    deadline = time.monotonic() + 3.0
    while time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    try:
        tf = node.buffer.lookup_transform("map", "vehicle_blue/drive_axle", rclpy.time.Time())
        t = tf.transform.translation
        q = tf.transform.rotation
        yaw = math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))
        print("ROBOT_MAP", round(t.x,3), round(t.y,3), round(yaw,3))
    except Exception as exc:
        print("TF_ERROR", str(exc))
    candidates = [(2.5,1.0),(0.55,1.0),(0.55,-1.0),(1.2,1.0),(1.2,-1.0),
                  (1.0,0.5),(0.5,0.5),(1.0,-0.5)]
    for name, msg in (("GLOBAL",node.global_map),("LOCAL",node.local_map)):
        if msg is None:
            print(name,"NO_MAP")
            continue
        info = msg.info
        origin = info.origin.position
        print(name,"SIZE",info.width,info.height,"RES",info.resolution,
              "ORIGIN",round(origin.x,2),round(origin.y,2))
        for x,y in candidates:
            ix=int((x-origin.x)/info.resolution)
            iy=int((y-origin.y)/info.resolution)
            if 0 <= ix < info.width and 0 <= iy < info.height:
                value=int(msg.data[iy*info.width+ix])
                print("CELL",x,y,value)
            else:
                print("CELL",x,y,"OUTSIDE")
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
