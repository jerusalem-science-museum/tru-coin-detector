# Coin Detector

This museum exhibit uses a Pro Micro and an MLX90393 magnetic sensor to recognize the calibrated magnetic profile of a 10-shekel coin. A separate Python program displays a Jerusalem map and animates the coin's signal.

- [Arduino firmware](Arduino/Coin-Detector/Coin-Detector.ino) reads the magnetic sensor, reports the detection result over serial, and controls the exhibit's audio and LED outputs.
- [Python display](Python/jerusalem_display.py) runs the map animation and responds to keyboard input. Use a regular keyboard for now. The current firmware reports over serial, and sending USB keystrokes from the Pro Micro is a future integration step.

## Run the display

Use Python 3.10 or newer on a computer with a graphical desktop. Run the commands below from the project root on Linux or macOS.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r Python/requirements.txt
python Python/jerusalem_display.py
```

The display opens fullscreen. Add `--windowed` to the last command for a resizable window.

## Display controls

| Key | Action |
| --- | --- |
| `1` | Show the dot at its current position and start recording trail points. |
| `0` | Hide the dot and record its last position. The trail follows the visibility setting below. |
| Arrow keys | Move the destination and show a temporary crosshair. |
| `Esc` | Close the display. |

The map starts with the signal hidden. The dot follows a random route to the destination, blinks there, and starts another route. The route keeps running while the signal is hidden, so the trail has gaps where no points were recorded.

## Configure the display

Edit [Python/consts.py](Python/consts.py) and restart the program to apply changes.

- `DESTINATION` is an `(x, y)` pair in original map pixels, with `(0, 0)` at the top-left corner. Use the arrow keys to try a position during a session, then edit `DESTINATION` to make the change permanent.
- `WALK_SECONDS` and `DESTINATION_SECONDS` set how long the dot walks and how long it stays at the destination. `PATH_RANDOMNESS` controls how much it wanders.
- `BLINK_WHILE_WALKING` controls whether the moving dot blinks. The visible dot always blinks at the destination.
- `TAIL_LENGTH`, `TAIL_DOT_INTERVAL`, and `TAIL_OPACITY` control the trail. `HIDE_TRAIL_WHEN_SIGNAL_LOST` controls whether pressing `0` immediately hides the trail or lets its existing points fade in view.

## Detector firmware

Open the [Arduino sketch](Arduino/Coin-Detector/Coin-Detector.ino) in the Arduino IDE and select the board profile for the Pro Micro's ATmega32U4. The sketch uses the `JQ8400_Serial` library for the audio module.

The calibration button uses the current three-axis magnetic reading as the reference for the current power session. The firmware compares subsequent readings against that reference and reports `Coin OK` or `Coin NOT GOOD` over serial.
