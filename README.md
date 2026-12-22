# SparshAI

**Touch-first chemistry learning, starting with one molecule done properly.**

SparshAI is an accessibility prototype for exploring chemical structures through a visual atom graph, spoken explanations and a six-dot Braille cell. The current engineering scope is intentionally narrow: **benzene (C6H6)**. We are not expanding into graphs, circuits, general-purpose diagrams or a broad chatbot platform until this molecule workflow is reliable.

> Important scope boundary: the current backend resolves a known benzene structure / supported benzene SMILES into a deterministic atom-and-bond graph. It does **not** yet recognize a molecule from an NCERT photograph. Image-to-structure recognition is a future milestone and must not be represented as working today.

## Current end-to-end flow

```text
Verified benzene identifier / supported SMILES (c1ccccc1)
        ↓
FastAPI chemistry service
        ↓
Deterministic C6H6 graph (6 carbon atoms, 6 aromatic bonds)
        ↓
Explore Lab selects C1–C6 and fetches atom + neighbour details
        ↓
Spoken explanation (browser speech) + limited English Braille preview
        ↓
One six-dot Braille cell command → simulation or USB serial → ESP32
```

## What exists now

### Frontend
- Next.js App Router, React and TypeScript.
- Light theme by default and persistent dark theme preference.
- Collapsible workspace navigation and Explore Lab.
- Interactive benzene learning visual with atom selection and neighbour/connection exploration.
- Browser speech explanations through Web Speech API (voice availability depends on the browser/OS).
- Quick knowledge check with answer feedback.
- Braille preview explicitly labelled as demo output.
- Device page with API status and simulation/serial messaging.

### Backend
- FastAPI application with interactive OpenAPI docs.
- `GET /health` service health and runtime mode.
- `POST /v1/braille/translate` limited English demo mapping.
- `POST /v1/diagram/validate` schema and graph-reference validation.
- `GET /v1/chemistry/benzene` returns the verified C6H6 atom/bond graph and atom navigation sequence.
- `POST /v1/chemistry/structure` resolves the supported benzene SMILES forms; unsupported structures are rejected rather than guessed.
- `POST /v1/chemistry/atom` returns the selected carbon atom, its two ring neighbours and a deterministic explanation.
- `GET /v1/device/status` device transport status.
- `POST /v1/device/command` validated board commands; simulation by default, USB serial when configured.
- `WS /v1/device/events` basic event-channel scaffold (not live firmware telemetry yet).
- Automated API tests for health, translation, validation and simulation commands.

### Hardware starter
- ESP32 Arduino sketch for a six-dot Braille cell prototype (the only physical output target in this pilot).
- Newline-delimited JSON serial command format at 115200 baud.
- Supports the starter command set documented in the firmware README.
- **Hardware warning:** Servo pins, power, travel angles and linkage must be checked against the real mechanism. Do not attach a learner's fingers to an uncalibrated prototype. Add mechanical stops, current limiting and an emergency stop before human testing.

## Stack

| Layer | Technology |
|---|---|
| Web | Next.js 15, React 19, TypeScript |
| UI | Tailwind CSS, Framer Motion, Lucide |
| API | Python 3.11–3.14, FastAPI, Pydantic, Uvicorn |
| Serial | pySerial, newline-delimited JSON |
| Firmware | ESP32 Arduino framework, ArduinoJson, ESP32Servo |
| Local orchestration | Docker Compose |

## Quick start — frontend

Install Node.js 20.9+ (Node 22 LTS recommended), then from the repository root:

```powershell
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

Open `http://localhost:3000`. The frontend expects the API at `http://localhost:8000` by default. If the API runs elsewhere, change `NEXT_PUBLIC_API_URL` in `.env.local` and restart Next.js.

## Backend setup on Windows

### Recommended first: Docker Desktop

This is the recommended path if you are using Windows on an ARM laptop. The error `failed-wheel-build-for-install -> pydantic-core` commonly means pip could not find a compatible prebuilt wheel for the selected Python/Windows architecture and attempted a Rust source build. It is not an application-code error. Docker runs the backend in a supported Linux environment and avoids that Windows-native wheel build.

1. Install and start Docker Desktop (WSL 2 backend enabled).
2. From the repository root, run:

```powershell
docker compose up --build -d
docker compose logs -f api
```

3. Open `http://localhost:8000/health` and `http://localhost:8000/docs`.
4. Stop it with `docker compose down`.

### Native Python fallback

Use Python 3.12 or 3.13. On Windows ARM64, native installation may still require a Rust toolchain if a matching Pydantic Core wheel is unavailable; use Docker if that happens.

```powershell
py -3.13 -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r backend\requirements.txt
python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Or use the helper script:

```powershell
.\scripts\start-backend.ps1
```

If PowerShell blocks activation, you do not need to activate the environment; call its interpreter directly:

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

## Verify the backend

With the API running:

```powershell
.\scripts\check-backend.ps1
```

Or open `http://localhost:8000/docs` and try the endpoints. Expected health response includes `"ok": true`.

Run automated tests (native Python environment with dev dependencies installed):

```powershell
python -m pip install -r backend\requirements-dev.txt
python -m pytest backend\tests -q
```

## API examples

Translate a short English demo word:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/v1/braille/translate -ContentType 'application/json' -Body '{"text":"carbon","language":"en-demo"}'
```

Validate a structured benzene-like graph (this validates data; it does not detect a diagram from an image):

```json
{
  "title": "benzene",
  "nodes": [
    {"id": "c1", "label": "Carbon 1", "kind": "atom"},
    {"id": "c2", "label": "Carbon 2", "kind": "atom"}
  ],
  "edges": [{"source": "c1", "target": "c2", "relation": "bonded to"}]
}
```

Send a board command (simulation unless serial is configured):

```json
{
  "action": "SET_CELL",
  "dots": [1, 2, 4],
  "cell_index": 0
}
```

## Connect an ESP32

1. Install ArduinoJson v7 and ESP32Servo in Arduino IDE.
2. Open `firmware/esp32_sparsh_board/esp32_sparsh_board.ino`.
3. Verify board model, servo pins, external power supply, common ground, mechanical linkage and safe travel angles for your actual hardware.
4. Flash the sketch and check its startup acknowledgement in Serial Monitor at 115200 baud.
5. Stop any other program using the ESP32 serial port (including Arduino Serial Monitor).
6. Set `SPARSH_SERIAL_PORT` to the correct port, e.g. `COM5`, and optionally `SPARSH_SERIAL_BAUD=115200`.
7. Restart FastAPI and check `GET /v1/device/status` before sending commands.

For native Windows PowerShell, set environment variables for the current terminal:

```powershell
$env:SPARSH_SERIAL_PORT = "COM5"
$env:SPARSH_SERIAL_BAUD = "115200"
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

Docker serial passthrough is OS-specific and is not configured in the default compose file. Use native Python for USB serial hardware tests on Windows.

## Architecture

```text
Browser (Next.js :3000)
  ├─ Explore Lab / learning interactions
  ├─ browser speech + demo Braille preview
  └─ HTTP requests
       │
       ▼
FastAPI (:8000)
  ├─ health + API docs
  ├─ demo Braille mapping (not production)
  ├─ diagram IR validation (no image extraction)
  └─ device command/status
       │
       ├─ simulation mode (default)
       └─ USB serial / JSONL
              │
              ▼
        ESP32 firmware starter
        six servo-driven Braille dots
```

## Development checkpoints

| Checkpoint | Status | Evidence / boundary |
|---|---|---|
| C0 — Problem and pitch | Done | SparshAI pitch and accessibility use case documented. |
| C1 — Frontend workspace | Implemented | Next.js workspace, light/dark themes, navigation and responsive layout. |
| C2 — Benzene Explore Lab | Implemented | Six selectable carbon atoms, ring-neighbour explanations, browser speech and quiz. |
| C3 — Deterministic benzene graph | Implemented | Backend returns six carbon atoms, six aromatic bonds, C6H6 formula and two neighbours per atom. |
| C4 — Chemistry API wiring | Implemented | Frontend checks the chemistry endpoint and requests selected-atom details from FastAPI. |
| C5 — Six-dot Braille preview | Demo only | Limited English mapping; not certified Bharati Braille or scientific notation. |
| C6 — ESP32 six-dot firmware | Starter implemented | JSON serial commands, acknowledgements, SET_CELL/CLEAR/STOP/NEXT/PREV. Not yet bench-verified on the team's physical board. |
| C7 — Backend regression tests | Passed in build environment | 10 tests passed, including chemistry graph, SMILES scope, atom lookup and simulation command. |
| C8 — Photo-to-structure recognition | Not implemented | NCERT image / PDF recognition is deliberately not claimed as working. |
| C9 — Physical board integration | Pending bench test | Verify servo pin map, power, dot height, mechanical travel, serial port and acknowledgement with actual hardware. |
| C10 — User validation | Pending | Test molecule comprehension and Braille usability with blind learners and educators. |

## Chemistry API quick checks

Fetch the supported benzene graph:

```powershell
Invoke-RestMethod http://localhost:8000/v1/chemistry/benzene | ConvertTo-Json -Depth 8
```

Resolve the supported aromatic SMILES:

```powershell
$body = @{ smiles = "c1ccccc1" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8000/v1/chemistry/structure -ContentType "application/json" -Body $body
```

Fetch atom 1 and its two neighbours:

```powershell
$body = @{ atom_index = 1 } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8000/v1/chemistry/atom -ContentType "application/json" -Body $body
```

Unsupported SMILES such as `CCO` intentionally return HTTP 422. The pilot must abstain instead of inventing a structure.

## Current limitations

1. **No photo recognition yet.** A photograph of an NCERT structure is not automatically converted to SMILES in this version. The supported input is the known benzene identifier or the supported SMILES strings.
2. **Only benzene is supported.** Other molecules are rejected. This is intentional scope control, not general chemistry coverage.
3. **Braille mapping is demo-only.** Do not label it Bharati Braille, Nemeth or UEB. Production mapping requires a reviewed translation library and testing with Braille readers.
4. **One physical Braille cell.** The ESP32 sketch controls six servo-driven dots. It does not create a raised 2D benzene ring. The frontend molecule drawing is visual; the physical device currently outputs one Braille cell at a time.
5. **Firmware needs bench validation.** Pin map, servo angles, power supply, common ground, mechanical stops and emergency stop must be checked on the actual hardware before touching or user testing.
6. **No live firmware telemetry stream.** The API waits for serial command acknowledgements; the WebSocket event route is still a scaffold.

## Next work — do not expand the product scope

1. Bench-test the six-dot cell with the exact ESP32 board and servo mechanism.
2. Validate dot ordering and Braille character mapping with a qualified Braille reader / educator.
3. Make the benzene interaction reliable: atom selection, neighbour trace, explanation playback, Braille-cell output and retry/error handling.
4. Only after that, add a constrained NCERT benzene image recognition step with confidence scoring and human confirmation. Do not silently infer uncertain structures.

## Repository layout

```text
sparshai/
├── app/                         # Next.js routes and styles
├── components/                  # Workspace UI components
├── lib/                         # Frontend helpers
├── backend/
│   ├── app/main.py              # FastAPI routes and serial adapter
│   ├── app/chemistry.py         # Deterministic benzene graph + atom navigation
│   ├── tests/                   # API tests
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── Dockerfile
├── firmware/esp32_sparsh_board/ # ESP32 Arduino firmware starter
├── scripts/                     # Windows start and health-check helpers
├── docs/                        # Project notes
└── docker-compose.yml
```

## License

No license has been selected yet. Add one after the team decides how the source code and hardware designs should be shared.
