# ESP32 six-dot cell firmware

This sketch is a protocol/bench starter for six servo-driven Braille dots. It assumes the actual mechanism uses six independently driven micro-servos. It does **not** implement the deck's proposed moving-head pin-grid mechanism.

## Serial protocol

- Baud: `115200`
- Encoding: UTF-8 JSON, one object per line.
- Every accepted/rejected command returns one JSON acknowledgement line.

Supported commands:

```json
{"action":"SET_CELL","dots":[1,2,4],"cell_index":0}
{"action":"CLEAR"}
{"action":"NEXT"}
{"action":"PREV"}
{"action":"STOP"}
```

`dots` accepts only integer positions 1–6. `STOP` lowers all dots to the configured safe angle. `NEXT`/`PREV` update the cell index only; the host must send the next cell's pattern.

## Before powering anything

- Confirm servo signal pins and voltage requirements for the exact ESP32 board.
- Use an appropriately rated external servo supply; do not power six servos from the ESP32 3.3 V rail.
- Tie grounds together and add suitable decoupling/current protection.
- Calibrate `DOT_DOWN_ANGLE` and `DOT_UP_ANGLE` with no user contact and with a physical travel stop.
- Add an independent emergency-stop/power-cut circuit and mechanical guarding.
- Test for heat, pinch points, stall current and repeatability.

A servo angle in this sketch is not a validated tactile pin height. Do not place a user's finger on an uncalibrated mechanism.
