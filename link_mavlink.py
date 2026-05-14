from pymavlink import mavutil
import threading
import time

latest_msg={}
lock=threading.Lock()

# 连接无人机
def link_mav(UDP_IP, UDP_PORT):
    master = mavutil.mavlink_connection(f'udpin:{UDP_IP}:{UDP_PORT}')
    print("等待心跳...")
    master.wait_heartbeat()
    print("连接成功")
    target_system = master.target_system
    target_component = (master.target_component or mavutil.mavlink.MAV_COMP_ID_AUTOPILOT1)

    print("system:", target_system)
    print("component:", target_component)

    return master, target_system, target_component


# 后台持续收包
def mavlink_loop(master):
    while True:
        msg = master.recv_match(blocking=True, timeout=1)

        if msg is None:
            continue

        msg_type = msg.get_type()

        with lock:
            latest_msg[msg_type] = msg

def get_latest(msg_type):
    with lock:
        return latest_msg.get(msg_type)
