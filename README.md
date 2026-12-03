# Pump controller on a Blue Pill (STM32F103)

This is the controller for my peristaltic pump. I first built it on an ESP32
(see my ESP32-Pump repo) and I'm now porting it to an STM32F103 in plain C
with the HAL, mainly to learn how to structure firmware properly.

You turn the encoder to move through a small OLED menu and press it to select.
The stepper is driven by a timer PWM, so the main loop never has to wait.

## The device

<p align="center">
  <img src="docs/frog_running.png" width="45%" alt="Pump running">
  <img src="docs/frog_menu.png" width="45%" alt="Pump main menu">
</p>

*The finished ESP32 version: same mechanics and 3D-printed housing (designed in
Fusion 360 / SolidWorks). The STM32 port uses a 128x64 OLED instead of the
colour TFT shown here.*

## Where it stands

All screens are done: the main menu, Status, Dispenser and the info page.
There is also a watchdog, and the chip reports its own temperature over UART.

- **Status**: set the speed (0–300 RPM) and the direction (CW/CCW), then start
  and stop the motor.
- **Dispenser**: set the speed, an ON time and an OFF time (1–10 s each). After
  START the motor runs in a repeating ON/OFF cycle until you press STOP.

My stepper driver died (I hadn't set the current limit), so the motor code
hasn't run on a real motor yet. I checked the ramp logic by printing the
speed on the OLED. A new DRV8825 is on the way.

## Hardware

- STM32F103C8 "Blue Pill", running at 72 MHz
- SSD1306 OLED, 128x64, over I2C
- Rotary encoder with push button
- Stepper motor with a DRV8825 driver, 1/16 microstepping (3200 steps per turn)

## Pins

| What           | Pin        | Notes                 |
|----------------|------------|-----------------------|
| OLED SCL / SDA | PB6 / PB7  | I2C1                  |
| Encoder CLK    | PA1        | interrupt, pull-up    |
| Encoder DT     | PA4        | input, pull-up        |
| Encoder button | PA5        | input, pull-up        |
| STEP           | PA2        | TIM2 channel 3 (PWM)  |
| DIR            | PB12       | output                |
| EN             | PB13       | output, low = enabled |
| UART (debug)   | PA9 / PA10 | USART1, 115200 baud   |

## How the code is split

I split everything into small modules. Each one keeps its variables private
and only offers a few functions in its header.

- `display`: sets up u8g2 and draws a menu line, bold when it's selected
- `encoder`: counts the rotation in an interrupt and turns the button into
  one click per press (edge detection plus a 50 ms debounce)
- `motor`: holds the target speed, ramps up and down, switches the driver on and off
- `menu`: decides which screen is shown and handles the main menu and info page
- `status`: the Status screen (RPM, direction, start/stop)
- `dispenser`: the Dispenser screen (RPM, ON/OFF time, the ON/OFF cycle)
- `chip_temp`: reads the internal temperature sensor and VREFINT with ADC1 once
  a second and works out VDDA and the chip temperature from them
- `reset_reason`: checks at startup why the chip was reset (power, button,
  software or watchdog) and clears the reset flags
- `main.c`: sets everything up and prints the reset reason, then in the loop
  calls `menu_update()`, `motor_update()` and `chip_temp_update()`, feeds the
  watchdog and prints VDDA and the chip temperature once a second

Each screen has the same two functions: `x_enter()` is called once when the
menu opens it, and `x_update(click)` is called every loop and returns 1 when
BACK is pressed.

## A few things I paid attention to

- The ramp doesn't block. `motor_update()` runs every loop but only changes the
  speed every 5 ms, by 1 RPM. From standstill it jumps to 10 RPM, because steppers
  shake at very low speeds.
- Pressing STOP doesn't cut the motor. It slows down first, and only then
  the PWM and the driver are turned off.
- Speed and direction can only be changed while the motor is stopped.
- Every screen is a small state machine (selecting, editing a value, running),
  and each state change sets up what the new state needs right there.
- The menu reads the button click once and passes it to the active screen.
  A click is used up when it's read, so reading it twice would lose it.
- The Dispenser cycle doesn't block either: it compares `HAL_GetTick()` with the
  moment the current phase started. ON and OFF times are at least 1 s, so the
  motor can never be switched on and off on every loop.
- The OLED is only redrawn when something on the screen changed.
- The independent watchdog (IWDG) resets the chip if the main loop hangs for
  about 1 s. It is frozen while the debugger halts the CPU, so breakpoints
  don't trigger a reset.
- Every feature went through its own branch and pull request before merging.

## Building

Open the project in STM32CubeIDE 1.19. The pin and clock setup is in `PUMP.ioc`.
The display uses [u8g2](https://github.com/olikraus/u8g2) (BSD-2-Clause), which
sits in `Drivers/u8g2`.

## Tools
- [`tools/pump_logger`](tools/pump_logger): Python tool that logs the UART output
  (VDDA, chip temperature) to CSV and plots it with a moving average.

## Next

- Test the motor once the new driver arrives
- Move the remaining magic numbers into constants
- Save the settings to flash
- Port the main loop to FreeRTOS