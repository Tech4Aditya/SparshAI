# SparshAI — Learn beyond sight

SparshAI is an accessibility-first science learning workspace concept. This repository now includes a Next.js interface, a FastAPI service scaffold, and ESP32 firmware starter for a six-dot refreshable Braille cell.

> **Prototype boundary:** The browser UI can simulate tactile interactions. The API can validate structured diagrams and send a constrained serial command if a board is configured. The firmware is a bench prototype sketch for six servo-driven dots. No physical board, actuator calibration, validated Indian-language Braille engine, image-to-diagram AI pipeline, or user-tested accessibility outcome is included. Do not describe these as completed capabilities.

## Product experience

- Light mode by default, persistent dark mode, settings drawer.
- Collapsible desktop navigation; mobile navigation drawer.
- Interactive benzene structure with atom selection and connection tracing.
- Browser speech explanations using the Web Speech API.
- Knowledge check with answer feedback.
- Braille preview marked as a limited demo mapping.
- Device screen with live API status and explicit simulation/connection messaging.
- Responsive layout with a compact “Understand → Translate → Explore” product flow.

## Stack

- **Frontend:** Next.js 15 App Router, React 19, TypeScript, Tailwind CSS, Framer Motion, Lucide.
- **Backend:** Python 3.11+, FastAPI, Pydantic, Uvicorn, optional pySerial.
- **Hardware starter:** ESP32 Arduino framework, ArduinoJson, ESP32Servo.
- **Transport:** newline-delimited JSON over USB serial at 115200 baud.

## Run the frontend

```bash
npm install
npm run dev
```

Open `http://localhost:3000`.

Optional frontend API URL:

```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Run the backend locally

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Health: `GET http://localhost:8000/health`
- API docs: `http://localhost:8000/docs`
- Braille demo: `POST /v1/braille/translate`
- Diagram IR validation: `POST /v1/diagram/validate`
- Board status: `GET /v1/device/status`
- Board command: `POST /v1/device/command`

The Braille endpoint deliberately supports only a small English demonstration mapping and rejects unsupported characters. It is not Bharati Braille, Nemeth, UEB, or a production translator.

## Run backend with Docker

From the repository root:

```bash
docker compose up --build
```

The backend runs on port `8000`. Docker does not automatically expose a host serial port; use a local Python run for hardware testing or explicitly configure device passthrough for your operating system.

## Connect an ESP32 bench prototype

1. Install ArduinoJson v7 and ESP32Servo in Arduino IDE.
2. Open `firmware/esp32_sparsh_board/esp32_sparsh_board.ino`.
3. Confirm the servo pins, power supply, mechanical linkage and safe angles for your actual board before powering it.
4. Flash the ESP32 and verify its `BOOT` acknowledgement in Serial Monitor at 115200 baud.
5. Copy `backend/.env.example` to `backend/.env` or set environment variables directly. Set `SPARSH_SERIAL_PORT` to the correct port (for example `COM5` or `/dev/ttyUSB0`).
6. Start FastAPI locally, then use `/v1/device/command` with a `SET_CELL` command.

Example request:

```json
{
  "action": "SET_CELL",
  "dots": [1, 2, 4],
  "cell_index": 0
}
```

The firmware assumes six independently driven servo mechanisms. It is not compatible with a moving-head pin-grid mechanism without a different actuator driver and firmware. Add mechanical guarding, current limiting, a physical emergency stop, and independent testing before any human contact.

## API examples

Translate a demo word:

```bash
curl -X POST http://localhost:8000/v1/braille/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"carbon","language":"en-demo"}'
```

Validate a diagram structure:

```bash
curl -X POST http://localhost:8000/v1/diagram/validate \
  -H "Content-Type: application/json" \
  -d '{"title":"benzene","nodes":[{"id":"c1","label":"Carbon 1"},{"id":"c2","label":"Carbon 2"}],"edges":[{"source":"c1","target":"c2","relation":"bonded to"}]}'
```

## Architecture

```text
Next.js workspace :3000
       │ HTTP
       ▼
FastAPI :8000
  ├─ /health
  ├─ /v1/braille/translate       limited demo mapping
  ├─ /v1/diagram/validate        typed diagram-IR validation
  └─ /v1/device/*                command validation + serial adapter
       │ USB serial / JSONL
       ▼
ESP32 firmware starter
  └─ six servo-driven Braille dots (bench prototype assumption)
```

## Next engineering milestones

1. Replace the demo Braille map with liblouis and a reviewed Bharati Braille implementation; add subject-specific notation and validation with qualified Braille readers.
2. Build image ingestion and diagram extraction as a separate service. Require confidence thresholds, provenance and human review for uncertain structures.
3. Choose and document the actual actuator mechanism. Rework firmware and driver electronics to match the mechanical design; add hard limits and emergency-stop behavior.
4. Add acknowledgement/retry semantics and real device telemetry; do not equate a serial port being configured with a connected, calibrated board.
5. Co-design and test with blind and deafblind learners and accessibility educators before making learning or usability claims.

## License

Add a license after the team decides how source code and hardware designs should be shared.
