import threading
import time
import scan_receiver

import link_mavlink

from Command import Drone_Controller

scan_receiver.start_scan_receiver()
# 连接无人机
master, target_system, target_component = link_mavlink.link_mav('0.0.0.0', '14550')

# 无人机后台数据接收线程开启
threading.Thread(target=link_mavlink.mavlink_loop, args=(master,), daemon=True).start()
time.sleep(2)

# 创建无人机对象
drone = Drone_Controller(master, target_system, target_component)

# --------------------
# 以下为无人机指令操作
# --------------------
drone.get_drone_data()

drone.change_mode("GUIDED")

if not drone.arm_drone():
    print("解锁失败，程序停止")
    exit()

time.sleep(1)

drone.takeoff(0.5)
for i in range(2):
    drone.get_drone_data()
    time.sleep(1)

# drone.forward(5, 8)
# drone.backward(5, 8)
# drone.left(5, 8)
# drone.right(5, 8)
# drone.up(5, 8)
# drone.down(5, 8)
# drone.turn_left(5, 8)
# drone.turn_right(5, 8)

drone.avoid_forward(speed=0.5, safe_distance=1.5, duration=20)

drone.land()
for i in range(2):
    drone.get_drone_data()
    time.sleep(1)
