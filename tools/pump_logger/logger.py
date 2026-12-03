import argparse
import csv
from datetime import datetime

import serial


def parse_line(line):
    """Turn 'VDDA: 3301 mv, Chip: 27.4 C' into (3301, 27.4), or None."""
    parts = line.strip().split()
    if len(parts) != 6 or parts[0] != "VDDA:":
        return None
    try:
        vdda = int(parts[1])
        temp = float(parts[4])
    except ValueError:
        return None
    return (vdda, temp)


def main():
    parser = argparse.ArgumentParser(
        description="Log VDDA and chip temperature from the pump's UART to a CSV file.")
    parser.add_argument("--port", required=True, help="serial port, e.g. COM3")
    parser.add_argument("--baud", type=int, default=115200, help="baud rate (default 115200)")
    parser.add_argument("--out", default="log.csv", help="output CSV file (default log.csv)")
    args = parser.parse_args()

    try:
        ser = serial.Serial(args.port, args.baud, timeout=1)
    except serial.SerialException as e:
        print(f"could not open {args.port}: {e}")
        return

    print(f"logging {args.port} to {args.out}... (Ctrl+C to stop)")
    count = 0
    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "vdda_mv", "temp_c"])
        try:
            while True:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                result = parse_line(line)
                if result is None:
                    continue
                vdda, temp = result
                now = datetime.now().strftime("%H:%M:%S")
                writer.writerow([now, vdda, temp])
                f.flush()
                count += 1
                print(f"{now}  {vdda} mV  {temp:.1f} C")
        except KeyboardInterrupt:
            print(f"stopped, {count} rows saved to {args.out}")
        finally:
            ser.close()


if __name__ == "__main__":
    main()