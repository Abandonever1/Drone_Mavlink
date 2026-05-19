from pymavlink import mavutil
import time
import link_mavlink
import scan_receiver


class Drone_Controller:
    def __init__(self, master, target_system, target_component):
        self.master = master
        self.target_system = target_system
        self.target_component = target_component

    @staticmethod  # 设为静态，必要时取消设置
    def get_drone_data():
        pos = link_mavlink.get_latest('GLOBAL_POSITION_INT')
        hud = link_mavlink.get_latest('VFR_HUD')

        if pos:
            print("纬度:", pos.lat / 1e7)
            print("经度:", pos.lon / 1e7)
            print("相对高度:", pos.relative_alt / 1000)
            print("海拔高度:", pos.alt / 1000)

        if hud:
            print("VFR高度:", hud.alt)
            print("爬升率:", hud.climb)

    def change_mode(self, mode):
        mode_id = self.master.mode_mapping()[mode]

        self.master.mav.set_mode_send(
            self.target_system,
            mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
            mode_id
        )

        print("切换模式:", mode)
        time.sleep(2)

    def arm_drone(self):
        self.master.mav.command_long_send(
            self.target_system,
            self.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,
            1, 0, 0, 0, 0, 0, 0
        )

        print("发送解锁命令")

        for i in range(20):
            hb = link_mavlink.get_latest("HEARTBEAT")

            if hb:
                armed = hb.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED

                if armed:
                    print("已解锁")
                    return True

            time.sleep(0.5)

        print("解锁失败")
        return False

    def disarm_drone(self):
        self.master.mav.command_long_send(
            self.target_system,
            self.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,
            0, 0, 0, 0, 0, 0, 0
        )

        print("发送上锁命令")

    # 起飞
    def takeoff(self, alt):
        self.master.mav.command_long_send(
            self.target_system,
            self.target_component,
            mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
            0,
            0, 0, 0, 0,
            0, 0,
            alt
        )

        print("发送起飞命令:", alt)

    # 降落
    def land(self):
        self.change_mode("LAND")

    # ----------------
    # 移动指令设计
    # ----------------
    def move_body(self, vx=0, vy=0, vz=0, yaw_rate=0):
        self.master.mav.set_position_target_local_ned_send(
            0,
            self.target_system,
            self.target_component,
            mavutil.mavlink.MAV_FRAME_BODY_NED,
            0b0000011111000111,
            0, 0, 0,
            vx, vy, vz,
            0, 0, 0,
            0, yaw_rate
        )

    def stop(self):
        self.move_body(0, 0, 0, 0)

    def forward(self, speed=1, duration=1):
        self.move_body(vx=speed)
        for i in range(duration):
            time.sleep(1)
            self.get_drone_data()
        self.stop()

    def backward(self, speed=1, duration=1):
        self.move_body(vx=-speed)
        time.sleep(duration)
        self.stop()

    def right(self, speed=1, duration=1):
        self.move_body(vy=speed)
        time.sleep(duration)
        self.stop()

    def left(self, speed=1, duration=1):
        self.move_body(vy=-speed)
        time.sleep(duration)
        self.stop()

    def up(self, speed=1, duration=1):
        self.move_body(vz=-speed)
        time.sleep(duration)
        self.stop()

    def down(self, speed=1, duration=1):
        self.move_body(vz=speed)
        time.sleep(duration)
        self.stop()

    def turn_right(self, speed=0.5, duration=1):
        self.move_body(yaw_rate=speed)
        time.sleep(duration)
        self.stop()

    def turn_left(self, speed=0.5, duration=1):
        self.move_body(yaw_rate=-speed)
        time.sleep(duration)
        self.stop()

    def get_front_distance(self):
        return scan_receiver.get_front_distance()

    def avoid_forward(self, speed=0.5, safe_distance=1.5, duration=10):
        start_time = time.time()

        while time.time() - start_time < duration:
            distance = self.get_front_distance()

            if distance is None:
                print("没有有效前方雷达数据，慢速前进测试")
                self.move_body(vx=0.2, vy=0, vz=0, yaw_rate=0)

            elif distance < safe_distance:
                print(f"前方障碍过近：{distance:.2f} m，左移避障")
                self.move_body(vx=0, vy=-speed, vz=0, yaw_rate=0)

            else:
                print(f"前方安全：{distance:.2f} m，继续前进")
                self.move_body(vx=speed, vy=0, vz=0, yaw_rate=0)

            time.sleep(0.2)

        self.stop()
