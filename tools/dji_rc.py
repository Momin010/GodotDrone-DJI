import glob, socket, struct, sys, time
import serial

REQ = bytes.fromhex("550d04330a06eb3440060174 24".replace(" ", ""))
OFFS = {"ch0": 13, "ch1": 16, "ch2": 19, "ch3": 22, "dial": 25}
MAP = {"throttle": "ch2", "yaw": "ch3", "roll": "ch0", "pitch": "ch1"}
INVERT = {"throttle": False, "yaw": False, "roll": False, "pitch": True}


def norm(raw):
    return max(-1.0, min(1.0, (raw - 1024) / 660))


def read_packet(s):
    s.write(REQ)
    if s.read(1) != b"\x55":
        return None
    head = s.read(2)
    if len(head) < 2:
        return None
    n = struct.unpack("<H", head)[0] & 0x3FF
    body = s.read(n - 3)
    d = b"\x55" + head + body
    if len(d) != 38:
        return None
    return {k: norm(int.from_bytes(d[o:o + 2], "little")) for k, o in OFFS.items()}


def find_port():
    for p in sorted(glob.glob("/dev/cu.usbmodem*")):
        try:
            s = serial.Serial(p, 115200, timeout=0.2)
        except serial.SerialException:
            continue
        for _ in range(20):
            if read_packet(s):
                return s
        s.close()
    return None


def main():
    show = "--show" in sys.argv
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    while True:
        s = find_port()
        if not s:
            print("Waiting for DJI controller (USB-C, turned on)...", flush=True)
            time.sleep(1)
            continue
        print("DJI controller on", s.port, "sending to 127.0.0.1:9777", flush=True)
        try:
            while True:
                ch = read_packet(s)
                if not ch:
                    continue
                v = {k: (-1 if INVERT[k] else 1) * ch[c] for k, c in MAP.items()}
                udp.sendto(("%.3f,%.3f,%.3f,%.3f" % (v["throttle"], v["yaw"], v["roll"], v["pitch"])).encode(), ("127.0.0.1", 9777))
                if show:
                    print("\r" + "  ".join("%s %+.2f" % (k, x) for k, x in ch.items()), end="", flush=True)
        except (serial.SerialException, OSError):
            print("Controller lost, reconnecting...", flush=True)
            s.close()
            time.sleep(0.5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
