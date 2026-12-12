# GodotDrone with a DJI controller on Mac

Fly GodotDrone with a DJI RC-N3 (or RC-N1) plugged in over USB-C. No gamepad driver needed.

1. `pip3 install pyserial`
2. Plug the controller in and turn it on.
3. `python3 tools/dji_rc.py`
4. Open the project in Godot 3.6 and run it.

Left stick up takes off. Let go of the sticks and it hovers (SPEED mode). Space cuts the motors, Backspace resets.

The helper reads the sticks over the controller's USB serial port and sends them to the game on UDP 127.0.0.1:9777.
