# SparshAI — Learn beyond sight

A polished, interactive frontend prototype for a touch-first science learning assistant. SparshAI explores how blind and deafblind learners can independently understand scientific diagrams through structured explanations, Braille output and tactile interactions.

> **Prototype honesty:** This repository currently contains a frontend simulation. The ESP32 board is not connected, the tactile pin grid is not physically actuated, and the included Braille mapping is a tiny demo mapping—not a certified translator. Do not present simulated functionality as completed hardware or validated accessibility research.

## What is included

- Interactive benzene-ring diagram: select any carbon atom and inspect its neighbours.
- Touch-first exploration flow with trace and explain actions.
- Explore / quiz mode with immediate feedback.
- Six-dot Braille cell preview and word-level demo rendering.
- Device status panel that clearly labels hardware as simulated.
- Responsive dark UI designed for a science learning workspace.

## Stack

- Next.js 15 App Router + React 19
- TypeScript
- Tailwind CSS
- Framer Motion
- Lucide icons

## Run locally

```bash
npm install
npm run dev
```

Open http://localhost:3000.

## Build

```bash
npm run build
npm start
```

## Suggested next engineering milestones

1. Replace `lib/braille.ts` with a server-side liblouis integration. Add explicit language, grade and math-notation selection; validate output with qualified Braille readers.
2. Define a typed diagram intermediate representation (IR): nodes, edges, labels, spatial relationships and source references. Do not let an LLM directly generate actuator commands.
3. Build deterministic renderers for chemistry, circuits and graphs, with confidence checks and a review/fallback path for uncertain image extraction.
4. Add a FastAPI service for image ingestion, OCR/diagram parsing and content routing. Keep model outputs separate from verified render instructions.
5. Implement an ESP32 firmware protocol (BLE or USB serial) with command acknowledgements, actuator limits, emergency stop and safe default state.
6. Conduct compensated usability tests with blind and deafblind students and accessibility educators. Co-design interaction patterns; do not assume sighted-team intuition is sufficient.

## Architecture direction

```text
Phone / Web client
  ├─ voice, text, textbook image
  └─ accessible navigation
          │
          ▼
Content understanding service
  ├─ OCR / diagram extraction
  ├─ typed diagram IR + source mapping
  └─ confidence + human-review fallback
          │
          ▼
Deterministic translation layer
  ├─ liblouis (Braille)
  ├─ chemistry / circuit / graph renderer
  └─ chunking + navigation state
          │
          ▼
Output adapters
  ├─ screen Braille preview + audio
  └─ ESP32 smart board (future hardware integration)
```

## Accessibility and safety notes

- All interactive controls should remain keyboard reachable and have accessible names.
- Braille notation varies by language, grade and subject. A production system must not silently apply a generic mapping to mathematics or chemistry.
- A tactile diagram must preserve topology and spatial relationships, not merely decorate a text answer.
- Verify every output with target users before making learning-outcome or accuracy claims.

## License

Add a license after the team decides how the source and hardware designs should be shared.
