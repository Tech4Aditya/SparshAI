# SparshAI ESP32 six-dot Braille cell

This firmware drives one six-dot refreshable Braille cell. It is the only physical output target in the current pilot. It does **not** drive a 2D tactile molecule grid.

## Protocol

- USB serial, 115200 baud.
- One JSON object per line; one JSON acknowledgement per command.
- `SET_CELL`: `{\"action\":\"SET_CELL\",\"dots\":[1,2,4],\"cell_index\":0}`. Dots are numbered 1–6.
- `CLEAR` / `STOP`: lower all six dots.
- `NEXT` / `PREV`: update the logical cell index and clear the physical cell. The host must send the next `SET_CELL` pattern.

## Arduino dependencies

- ESP32 board support package (Arduino IDE Boards Manager)
- ArduinoJson 7
- ESP32Servo

## Pin and power warning

The default sketch uses GPIO `{13, 14, 25, 26, 27, 32}`. GPIO12 was deliberately removed because it is a strapping pin on classic ESP32 boards. Verify pin availability on the exact board you own. Power servos from a suitably rated external supply, connect grounds, and do not power six servos from the ESP32 3.3V rail. Calibrate angles with no fingers near the mechanism. Add mechanical stops, current limiting and a physical emergency stop before any learner testing.

## Bring-up

1. Flash the sketch and open Serial Monitor at 115200 baud.
2. Expect a JSON `BOOT` acknowledgement.
3. Send a `SET_CELL` JSON line and verify the returned `ok: true` acknowledgement.
4. Configure `SPARSH_SERIAL_PORT` for the same COM port in the FastAPI process. Close Serial Monitor before starting FastAPI because only one process can own the port.
5. Call `GET /v1/device/status`, then send a cell through `POST /v1/device/command`.

This is a bench prototype, not a medically or educationally validated assistive device. Servo geometry, raised-dot height, spacing, force and durability still need physical calibration and accessibility testing.
