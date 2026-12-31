# SparshAI

### Making chemistry easier to explore through touch, sound and interaction.

SparshAI is an accessibility-focused prototype that helps learners explore a chemical structure through an interactive visual model, spoken explanations and a physical six-dot Braille cell.

The prototype deliberately focuses on **one molecule: benzene (C₆H₆)**. This narrow scope lets us demonstrate the complete learning workflow without pretending that the system can interpret every chemical structure or provide production-grade Braille translation.

> **Prototype status:** The web application and backend provide a working benzene-learning and AI-assisted image-recognition flow. The ESP32 firmware and serial interface are included, but physical servo behaviour must be verified on the assembled board. This is a research/demo prototype, not a certified assistive device.

---
## The idea

A learner should be able to explore a molecule without relying only on a static textbook diagram. SparshAI combines three modes of interaction:

- **Visual:** an interactive benzene structure with selectable atoms and connection details.
- **Audio:** spoken explanations using the browser's built-in speech synthesis.
- **Tactile:** a six-dot Braille-cell hardware interface, with a clearly labelled demo mapping in the current software.

## Demonstration workflow

```text
Upload a textbook image of benzene
              │
              ▼
       OpenAI Vision analysis
              │
              ▼
 Image validation + confidence threshold
              │
              ▼
       RDKit chemistry check
              │
              ▼
      Student reviews the result
              │
              ▼
       Benzene learning view
       ├── Explore six carbon atoms
       ├── Hear spoken explanations
       ├── View demo Braille patterns
       └── Send a cell command to the device
                    │
                    ▼
             ESP32 six-dot cell
```

The AI does not generate arbitrary hardware instructions. The image-analysis result is accepted only when it matches the benzene structure supported by this prototype. The learner is shown a confirmation step before continuing.

## Features

### Learning interface

- Interactive benzene ring with six selectable carbon atoms.
- Atom and neighbouring-atom explanations from the backend.
- Spoken explanations using the Web Speech API (available voices depend on the browser and operating system).
- A short knowledge check with answer feedback.
- Light and dark appearance modes.
- Responsive workspace navigation.

### AI-assisted image recognition

- Accepts JPG, PNG and WEBP images up to 8 MB.
- Checks that the uploaded bytes decode as a supported image and enforces basic image-dimension limits.
- Uses the OpenAI API to inspect the image. The default model is `gpt-4.1-mini`.
- Applies a prototype confidence threshold of 75%.
- Uses RDKit to validate that the returned molecular representation is benzene (C₆H₆), with six atoms and six bonds.
- Rejects unsupported or ambiguous results instead of silently converting them into another molecule.
- Requires the learner to review/confirm the result in the interface.

**Important limitation:** RDKit verifies the chemistry represented by the returned SMILES. It cannot independently prove that the vision model interpreted the uploaded picture correctly. Use clear, complete benzene diagrams for demonstrations and visually review the result.

### Braille and device prototype

- Displays a limited English demo Braille mapping.
- Provides a FastAPI device-command endpoint.
- Supports simulation mode when no serial port is configured.
- Includes ESP32 Arduino firmware for one six-dot cell using newline-delimited JSON over USB serial at 115200 baud.
- Checks the board's JSON acknowledgement and reports rejected or missing acknowledgements as errors.

> **Braille notice:** The current mapping is a demonstration subset only. It is not certified Bharati Braille, Nemeth Code, Unified English Braille (UEB), or a validated chemical-notation translator. Do not use it as an instructional Braille standard.

---


## Screenshots

The following screenshots show the current SparshAI web interface and its main prototype workflows.

### Explore lab — benzene learning workspace

![SparshAI benzene learning workspace](assets/Screenshot%202026-12-31%20210847.png)

### AI Chat

The website includes an AI chat workspace. Responses are designed to be passed to the virtual tactile-board preview.

![SparshAI AI Chat interface](assets/Screenshot%202026-12-31%20210936.png)

### Virtual Braille simulation

Preview the six-dot Braille cells generated from text before using the physical hardware workflow. The current translator remains a limited English demo mapping.

![SparshAI virtual Braille board](assets/Screenshot%202026-12-31%20210957.png)

### Learning progress

![SparshAI learning progress](assets/Screenshot%202026-12-31%20211015.png)

### Device workspace

The device page displays the board preview and connection state. A simulated state is not evidence of physical hardware actuation.

![SparshAI device overview](assets/Screenshot%202026-12-31%20211030.png)

### Accessibility and appearance settings

![SparshAI settings panel](assets/Screenshot%202026-12-31%20211041.png)

### Chemistry image input

Upload a textbook image for the benzene-only image-recognition flow.

![SparshAI chemistry image input](assets/Screenshot%202026-12-31%20211238.png)

> **Adding these screenshots:** Create an `assets/` directory in the repository root and place the seven image files there using the exact filenames shown above. Keep the `.png` extension. GitHub will render the images automatically when the paths match.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling and interaction | Tailwind CSS, Framer Motion, Lucide icons |
| Backend API | Python, FastAPI, Pydantic, Uvicorn |
| Image recognition | OpenAI API, Pillow |
| Chemistry validation | RDKit |
| Hardware communication | pySerial, JSON over USB serial |
| Firmware | ESP32 Arduino framework, ArduinoJson, ESP32Servo |
| Local backend runtime | Docker Compose or native Python |

## Repository structure

```text
sparshai/
├── app/                         # Next.js routes and global styles
├── components/                  # Workspace, molecule and Braille UI
├── lib/                         # Frontend utilities and demo mapping
├── public/                      # Static assets
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI routes and device gateway
│   │   ├── chemistry.py         # Deterministic benzene graph and atom data
│   │   └── ai_chemistry.py      # Image analysis and RDKit validation
│   ├── tests/                   # Backend regression tests
│   ├── Dockerfile
│   └── requirements.txt
├── firmware/
│   └── esp32_sparsh_board/      # ESP32 six-dot cell firmware
├── scripts/                     # Windows backend helper scripts
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Getting started

### Prerequisites

- Node.js **20.9 or newer** (Node.js 22 LTS recommended).
- npm.
- Docker Desktop with the WSL 2 backend enabled, **or** Python 3.12/3.13 for a native backend setup.
- An OpenAI API key for AI image recognition. The rest of the local learning interface can be explored without running image recognition.

### 1. Configure environment variables

From the project root, create the local environment files:

```powershell
Copy-Item .env.example .env
Copy-Item .env.local.example .env.local
```

Add your API key to the root `.env` file:

```dotenv
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini
```

The root `.env` is read by Docker Compose and supplies the key to the backend container. `.env.local` is used by Next.js:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Keep `OPENAI_API_KEY` private.** Do not add the key to `.env.local`, do not prefix it with `NEXT_PUBLIC_`, and never commit `.env` files.

### 2. Start the backend

Docker is the recommended option, particularly on Windows ARM devices where some Python packages may not have native wheels available.

```powershell
docker compose up --build -d
```

Check the backend logs and health endpoint:

```powershell
docker compose logs -f api
Invoke-RestMethod http://localhost:8000/health
```

Interactive API documentation is available at:

```text
http://localhost:8000/docs
```

To stop the backend:

```powershell
docker compose down
```

### 3. Start the frontend

Open a second terminal in the project root:

```powershell
npm install
npm run dev
```

Open **http://localhost:3000** in your browser.

The frontend uses `NEXT_PUBLIC_API_URL` from `.env.local`. Restart the Next.js development server after changing this value.

### Native backend option (without Docker)

Create and activate a virtual environment:

```powershell
py -3.13 -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r backend\requirements.txt
```

Start FastAPI from the project root:

```powershell
python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

If PowerShell blocks environment activation, invoke the virtual environment's Python executable directly. On Windows ARM, use Docker if package installation attempts to compile dependencies or fails to find compatible wheels.

---

## Backend API

The API is served at `http://localhost:8000` by default.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | API health and device runtime mode |
| `GET` | `/v1/chemistry/benzene` | Return the supported benzene graph and tactile sequence |
| `POST` | `/v1/chemistry/structure` | Resolve a supported benzene identifier or SMILES representation |
| `POST` | `/v1/chemistry/atom` | Return details for a selected carbon atom and its neighbours |
| `POST` | `/v1/chemistry/analyze-image` | Analyse an uploaded image for benzene using OpenAI Vision and RDKit |
| `POST` | `/v1/braille/translate` | Convert supported text using the limited English demo mapping |
| `POST` | `/v1/diagram/validate` | Validate a supplied graph structure; does not detect diagrams in images |
| `GET` | `/v1/device/status` | Report configured transport and latest acknowledgement information |
| `POST` | `/v1/device/command` | Validate and send a six-dot cell command, or report simulation mode |
| `WS` | `/v1/device/events` | Basic event-channel scaffold; not live firmware telemetry |

### Example: fetch the benzene graph

```powershell
Invoke-RestMethod http://localhost:8000/v1/chemistry/benzene | ConvertTo-Json -Depth 8
```

### Example: request atom details

```powershell
$body = @{ atom_index = 1 } | ConvertTo-Json
Invoke-RestMethod `
  -Method Post `
  -Uri http://localhost:8000/v1/chemistry/atom `
  -ContentType "application/json" `
  -Body $body
```

### Example: send a demo Braille cell

```powershell
$body = @{
  action = "SET_CELL"
  dots = @(1, 2, 4)
  cell_index = 0
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri http://localhost:8000/v1/device/command `
  -ContentType "application/json" `
  -Body $body
```

Without a configured serial port, the backend runs in **simulation mode**. A successful simulation response means the command was validated; it does not mean a physical board moved.

---

## Connecting the ESP32 board

The firmware is located at `firmware/esp32_sparsh_board/esp32_sparsh_board.ino`.

### Firmware dependencies

Install these through Arduino IDE / Library Manager:

- ESP32 board support package.
- ArduinoJson 7.
- ESP32Servo.

### Hardware bring-up

1. Confirm the exact ESP32 board and the servo pin mapping in the sketch.
2. Use a suitably rated external servo power supply. **Do not power multiple servos from the ESP32 3.3 V pin.**
3. Connect the external supply ground and ESP32 ground.
4. Check the mechanism, linkage, travel angles and physical stops with the mechanism unloaded.
5. Flash the sketch and open Serial Monitor at **115200 baud**.
6. Confirm that the board sends its JSON boot acknowledgement.
7. Send a test command and confirm that the board returns an acknowledgement with `ok: true`.
8. Close Serial Monitor before starting FastAPI; only one process can own the USB serial port at a time.
9. Configure the port and restart the backend.

For a native Windows backend session:

```powershell
$env:SPARSH_SERIAL_PORT = "COM5"   # Replace with the actual port
$env:SPARSH_SERIAL_BAUD = "115200"
python -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

Check the status endpoint before sending commands:

```powershell
Invoke-RestMethod http://localhost:8000/v1/device/status | ConvertTo-Json -Depth 5
```

The default Docker Compose configuration does not pass a Windows USB serial device into the container. Use the native backend option for physical USB serial testing on Windows.

### Hardware safety

Keep hands clear while calibrating servo movement. Before any learner interaction, verify dot height, spacing, force, travel limits, mechanical stops, current draw and an accessible emergency-stop method. Never assume the example pin map or servo angles match your physical assembly.

See [`firmware/esp32_sparsh_board/README.md`](firmware/esp32_sparsh_board/README.md) for the firmware protocol and additional bring-up notes.

---

## Testing and quality checks

Install development dependencies:

```powershell
python -m pip install -r backend\requirements-dev.txt
```

Run the backend tests:

```powershell
python -m pytest backend\tests -q
```

Run the frontend TypeScript check:

```powershell
npm run lint
```

Create a production frontend build:

```powershell
npm run build
```

A passing automated test suite does not replace physical board testing. The hardware must be checked on the actual assembled ESP32/servo mechanism.

## Current prototype boundaries

| Area | Current status | Not yet claimed |
|---|---|---|
| Chemistry | Benzene graph and atom exploration | General molecule support |
| Image recognition | AI-assisted benzene-only recognition with RDKit identity check | Guaranteed interpretation of arbitrary textbook images |
| Audio | Browser speech synthesis | Identical voice availability on every device |
| Braille | Limited English demo mapping and cell preview | Certified Bharati, Nemeth, UEB or chemical Braille translation |
| Hardware | ESP32 firmware and serial command/acknowledgement path | Verified physical performance until bench-tested |
| Accessibility | Keyboard-oriented interactions and spoken explanations | Formal accessibility certification or user-study validation |

## Roadmap for this prototype

The immediate focus is to make the existing demonstration dependable:

1. Validate the benzene image-recognition flow with clear, ambiguous and unsupported images.
2. Test the complete frontend-to-backend-to-ESP32 command path on the assembled board.
3. Calibrate the six tactile dots and verify safe, repeatable movement.
4. Review the interface with accessibility tools and, where possible, blind learners and educators.
5. Document demonstration results and known limitations.

New molecule support and broader diagram recognition are intentionally out of scope for this prototype iteration.

---

## Acknowledgements

SparshAI brings together accessible interaction design, chemistry graph validation, vision-assisted recognition and a low-cost tactile hardware prototype. It is an ongoing prototype: feedback from learners, educators and hardware testing should guide the next iteration.

---

**SparshAI — Explore chemistry beyond the page.**
