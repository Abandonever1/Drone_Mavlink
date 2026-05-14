from pymavlink import mavutil
import time
import link_mavlink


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

    def land(self):
        self.change_mode("LAND")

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
        time.sleep(duration)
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
