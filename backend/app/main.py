from __future__ import annotations

import json
import os
import threading
import time
from typing import Literal, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from starlette.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .chemistry import atom_detail, resolve_structure, tactile_sequence
from .ai_chemistry import analyze_image, MAX_IMAGE_BYTES

try:
    import serial  # type: ignore
except Exception:  # pyserial is optional until a board is connected
    serial = None

APP_VERSION = "0.6.0"
SERIAL_PORT = os.getenv("SPARSH_SERIAL_PORT", "")
SERIAL_BAUD = int(os.getenv("SPARSH_SERIAL_BAUD", "115200"))

app = FastAPI(title="SparshAI API", version=APP_VERSION, description="Structured learning and safe tactile-board gateway.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("SPARSH_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

serial_lock = threading.Lock()
serial_connection = None
last_ack: Optional[dict] = None
last_command_at: Optional[float] = None

# Demo English grade-1 mapping for a limited subset only. Never treat this as
# Bharati Braille, Nemeth, UEB or production-grade translation.
DEMO_BRAILLE = {
    "a": [1], "b": [1, 2], "c": [1, 4], "d": [1, 4, 5], "e": [1, 5],
    "f": [1, 2, 4], "g": [1, 2, 4, 5], "h": [1, 2, 5], "i": [2, 4],
    "j": [2, 4, 5], "k": [1, 3], "l": [1, 2, 3], "m": [1, 3, 4],
    "n": [1, 3, 4, 5], "o": [1, 3, 5], "p": [1, 2, 3, 4],
    "q": [1, 2, 3, 4, 5], "r": [1, 2, 3, 5], "s": [2, 3, 4],
    "t": [2, 3, 4, 5], "u": [1, 3, 6], "v": [1, 2, 3, 6],
    "w": [2, 4, 5, 6], "x": [1, 3, 4, 6], "y": [1, 3, 4, 5, 6],
    "z": [1, 3, 5, 6], " ": [],
}

class ChemistryStructureRequest(BaseModel):
    molecule_id: Optional[str] = None
    smiles: Optional[str] = None

class ChemistryAtomRequest(BaseModel):
    atom_index: int = Field(ge=1, le=6)

class TranslateRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    language: Literal["en-demo"] = "en-demo"

class BoardCommand(BaseModel):
    action: Literal["SET_CELL", "CLEAR", "NEXT", "PREV", "STOP"]
    dots: list[int] = Field(default_factory=list, max_length=6)
    cell_index: int = Field(default=0, ge=0, le=19)

class DiagramNode(BaseModel):
    id: str
    label: str
    kind: Literal["atom", "component", "point"] = "atom"

class DiagramEdge(BaseModel):
    source: str
    target: str
    relation: str = "connected"

class DiagramIR(BaseModel):
    title: str
    nodes: list[DiagramNode] = Field(min_length=1, max_length=100)
    edges: list[DiagramEdge] = Field(default_factory=list, max_length=200)


def get_serial():
    global serial_connection
    if not SERIAL_PORT:
        return None
    if serial is None:
        raise RuntimeError("pyserial is not installed")
    with serial_lock:
        if serial_connection is None or not serial_connection.is_open:
            serial_connection = serial.Serial(SERIAL_PORT, SERIAL_BAUD, timeout=1, write_timeout=1)
        return serial_connection


def send_to_board(payload: dict) -> dict:
    global last_ack, last_command_at
    connection = get_serial()
    if connection is None:
        return {"delivered": False, "mode": "simulation", "message": "No serial port configured; command was validated but not sent."}
    raw = json.dumps(payload, separators=(",", ":")) + "\n"
    with serial_lock:
        connection.write(raw.encode("utf-8"))
        connection.flush()
        line = connection.readline().decode("utf-8", errors="replace").strip()
    if not line:
        raise TimeoutError("Board did not acknowledge the command")
    try:
        ack = json.loads(line)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid board acknowledgement: {line[:120]}") from exc
    if not isinstance(ack, dict):
        raise RuntimeError("Invalid board acknowledgement: expected a JSON object")
    last_ack = ack
    last_command_at = time.time()
    if ack.get("ok") is not True:
        raise RuntimeError(ack.get("message") or "The ESP32 rejected the command")
    return {"delivered": True, "mode": "serial", "ack": ack}

@app.get("/health")
def health():
    configured = bool(SERIAL_PORT and serial is not None)
    acknowledged = bool(last_ack and last_ack.get("ok"))
    return {"ok": True, "service": "sparshai-api", "version": APP_VERSION, "device_configured": configured, "device_acknowledged": acknowledged, "device_mode": "serial" if configured else "simulation"}

@app.post("/v1/braille/translate")
def translate(req: TranslateRequest):
    cells = []
    for char in req.text.lower():
        if char not in DEMO_BRAILLE:
            raise HTTPException(422, f"Character {char!r} is outside the limited English demo mapping.")
        cells.append({"character": char, "dots": DEMO_BRAILLE[char]})
    return {"language": req.language, "text": req.text, "cells": cells, "is_production_translation": False, "notice": "Limited English demo mapping only. Not Bharati Braille, Nemeth or UEB."}

@app.post("/v1/diagram/validate")
def validate_diagram(diagram: DiagramIR):
    ids = {node.id for node in diagram.nodes}
    if len(ids) != len(diagram.nodes):
        raise HTTPException(422, "Diagram node IDs must be unique.")
    invalid = [edge.model_dump() for edge in diagram.edges if edge.source not in ids or edge.target not in ids]
    if invalid:
        raise HTTPException(422, {"message": "Every edge must reference existing nodes.", "invalid_edges": invalid})
    return {"valid": True, "title": diagram.title, "node_count": len(diagram.nodes), "edge_count": len(diagram.edges), "nodes": [n.model_dump() for n in diagram.nodes], "edges": [e.model_dump() for e in diagram.edges], "notice": "Validated structure only; this endpoint does not infer diagrams from images."}


@app.get("/v1/chemistry/benzene")
def chemistry_benzene():
    """Return the verified benzene atom/bond graph used by Explore Lab."""
    structure = resolve_structure(molecule_id="benzene")
    return {**structure, "tactile_sequence": tactile_sequence(structure)}

@app.post("/v1/chemistry/structure")
def chemistry_structure(req: ChemistryStructureRequest):
    """Resolve the pilot's supported chemical structure into a deterministic graph."""
    try:
        structure = resolve_structure(smiles=req.smiles, molecule_id=req.molecule_id)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {**structure, "tactile_sequence": tactile_sequence(structure)}

@app.post("/v1/chemistry/atom")
def chemistry_atom(req: ChemistryAtomRequest):
    structure = resolve_structure(molecule_id="benzene")
    try:
        return atom_detail(structure, req.atom_index)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/v1/chemistry/analyze-image")
async def chemistry_analyze_image(file: UploadFile = File(...)):
    """Use OpenAI vision to inspect an image, then validate benzene with RDKit."""
    content = await file.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Image exceeds the 8 MB upload limit.")
    try:
        return await run_in_threadpool(analyze_image, content, file.content_type or "")
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        # Avoid returning provider internals or secrets to the browser.
        raise HTTPException(502, "AI image analysis failed. Check the API key, model access and backend logs.") from exc


class ChatHistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatHistoryMessage] = Field(default_factory=list, max_length=12)

@app.post("/v1/chat")
async def chat(request: ChatRequest):
    """Website AI tutor. API key remains on the backend."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(503, "AI chat is not configured. Set OPENAI_API_KEY in the backend environment.")
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        messages = [{"role": "system", "content": "You are SparshAI, a patient science tutor. Explain concepts clearly in accessible language, use short paragraphs and structured steps where useful. Do not claim that text has been physically rendered. When describing diagrams, explain their components and relationships in words. Be honest about uncertainty."}]
        messages.extend([item.model_dump() for item in request.history[-8:]])
        messages.append({"role": "user", "content": request.message})
        result = await run_in_threadpool(lambda: client.chat.completions.create(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), messages=messages, temperature=0.4, max_tokens=700))
        reply = (result.choices[0].message.content or "I couldn't generate a response. Please try again.").strip()
        return {"ok": True, "reply": reply}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, "AI chat request failed. Check backend logs and model access.") from exc

@app.get("/v1/device/status")
def device_status():
    configured = bool(SERIAL_PORT)
    port_open = False
    if configured:
        try:
            connection = get_serial()
            port_open = bool(connection and connection.is_open)
        except Exception:
            port_open = False
    # A configured/open serial port is not proof that a board has acknowledged.
    acknowledged = bool(last_ack and last_ack.get("ok"))
    return {"configured": configured, "port_open": port_open, "connected": acknowledged, "transport": "serial" if configured else "simulation", "port_configured": configured, "last_ack": last_ack, "last_command_at": last_command_at}

@app.post("/v1/device/command")
def device_command(command: BoardCommand):
    if command.action == "SET_CELL" and any(dot < 1 or dot > 6 for dot in command.dots):
        raise HTTPException(422, "Braille dot positions must be between 1 and 6.")
    payload = command.model_dump()
    try:
        return {"ok": True, "command": payload, **send_to_board(payload)}
    except (RuntimeError, TimeoutError, OSError) as exc:
        raise HTTPException(503, str(exc)) from exc

@app.websocket("/v1/device/events")
async def device_events(ws: WebSocket):
    await ws.accept()
    try:
        await ws.send_json({"type": "status", "transport": "serial" if SERIAL_PORT else "simulation", "message": "SparshAI device event channel ready."})
        while True:
            message = await ws.receive_json()
            await ws.send_json({"type": "received", "payload": message, "note": "Input accepted by event channel; firmware key telemetry is not yet streamed."})
    except WebSocketDisconnect:
        return
