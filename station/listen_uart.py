"""Bottom-terminal UART: python listen_uart.py COM7 115200"""

from __future__ import annotations

import sys
import time

import serial


def main() -> None:
    port = sys.argv[1] if len(sys.argv) > 1 else "COM7"
    baud = int(sys.argv[2]) if len(sys.argv) > 2 else 115200
    ser = serial.Serial(port, baud, timeout=0.2)
    print(f"{port} {baud}. Reset DUT. Ctrl+C to stop.")
    try:
        while True:
            data = ser.read(4096)
            if data:
                sys.stdout.write(data.decode("ascii", errors="replace"))
                sys.stdout.flush()
            else:
                time.sleep(0.02)
    except KeyboardInterrupt:
        print("\nclosed")
    finally:
        ser.close()


if __name__ == "__main__":
    main()
