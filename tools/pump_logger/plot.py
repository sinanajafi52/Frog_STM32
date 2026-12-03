import argparse
import csv

import matplotlib.pyplot as plt


def moving_average(values, n):
    """Average of the last n values at each point."""
    result = []
    for i in range(len(values)):
        window = values[max(0, i - n + 1): i + 1]
        result.append(sum(window) / len(window))
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Plot the chip temperature from a logger CSV file.")
    parser.add_argument("--file", default="log.csv", help="CSV file from logger.py (default log.csv)")
    parser.add_argument("--avg", type=int, default=10, help="moving average length (default 10)")
    parser.add_argument("--png", default="temp.png", help="picture to save (default temp.png)")
    args = parser.parse_args()

    temps = []
    try:
        with open(args.file) as f:
            reader = csv.reader(f)
            next(reader)                          # skip header
            for row in reader:
                temps.append(float(row[2]))       # column 2 = temp_c
    except FileNotFoundError:
        print(f"file not found: {args.file}")
        return           # column 2 = temp_c

    if len(temps) == 0:
        print(f"no data in {args.file}")
        return

    plt.plot(temps, label="raw")
    plt.plot(moving_average(temps, args.avg), linewidth=3, label=f"average of {args.avg}")
    plt.xlabel("sample (1 per second)")
    plt.ylabel("chip temperature (C)")
    plt.title("Pump chip temperature")
    plt.grid(True)
    plt.legend()
    plt.savefig(args.png)
    print(f"saved {args.png}")
    plt.show()


if __name__ == "__main__":
    main()