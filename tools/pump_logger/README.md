# Pump Logger

A small Python tool that logs telemetry from my STM32 pump board over UART,
saves it to CSV, and plots it.

The firmware (STM32F103, C, HAL) prints one line per second:

    VDDA: 3301 mv, Chip: 27.4 C

`logger.py` reads these lines, ignores anything else (reset messages, broken lines),
and saves time, VDDA and chip temperature to a CSV file.
`plot.py` draws the temperature with a moving average.

![Chip temperature](temp.png)

## What I learned from the data
The internal temperature sensor of the STM32F103 is noisy (about ±1 °C between
samples). The moving average shows the real trend. This is why the firmware
should average several ADC readings.

## Install
    pip install -r requirements.txt

## Usage
    python logger.py --port COM3 --out test1.csv     # Ctrl+C to stop
    python plot.py --file test1.csv --avg 10

    python logger.py --help                          # all options

## Related
The firmware is in this repository (`Core/`).