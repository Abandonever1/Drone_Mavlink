import socket
import threading

front_distance = None

def start_scan_receiver(host="0.0.0.0", port=9000):
    def loop():
        global front_distance

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((host, port))

        print(f"等待虚拟机雷达数据 UDP:{port}")

        while True:
            data, addr = sock.recvfrom(1024)

            try:
                value = float(data.decode())
                print("收到雷达距离:", value)

                if value > 0:
                    front_distance = value
                else:
                    front_distance = None
            except:
                front_distance = None

    threading.Thread(target=loop, daemon=True).start()


def get_front_distance():
    return front_distance