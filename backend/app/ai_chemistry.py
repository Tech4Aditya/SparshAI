"""Vision-assisted benzene recognition with deterministic chemistry validation."""
from __future__ import annotations

import base64
import json
import os
from typing import Any

from .chemistry import BENZENE_SMILES, resolve_structure, tactile_sequence

MAX_IMAGE_BYTES = 8 * 1024 * 1024
MIN_CONFIDENCE = 0.75
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["recognized", "needs_confirmation", "unsupported"]},
        "molecule_name": {"type": "string"},
        "smiles": {"type": "string"},
        "formula": {"type": "string"},
        "confidence": {"type": "number"},
        "visual_observations": {"type": "array", "items": {"type": "string"}},
        "reason": {"type": "string"}
    },
    "required": ["status", "molecule_name", "smiles", "formula", "confidence", "visual_observations", "reason"],
    "additionalProperties": False
}


def _client():
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add it to backend/.env and restart the API.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("OpenAI SDK is missing. Install backend requirements.") from exc
    return OpenAI(api_key=api_key, timeout=45.0, max_retries=1)


def _validate_with_rdkit(smiles: str, formula: str) -> dict:
    try:
        from rdkit import Chem
        from rdkit.Chem import rdMolDescriptors
    except ImportError as exc:
        raise RuntimeError("RDKit is required for chemical validation. Install backend requirements.") from exc
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError("The AI returned an invalid SMILES string.")
    canonical = Chem.MolToSmiles(mol, canonical=True)
    actual_formula = rdMolDescriptors.CalcMolFormula(mol)
    if canonical != BENZENE_SMILES or actual_formula != "C6H6" or formula != "C6H6":
        raise ValueError("The image result does not validate as the supported benzene structure (C6H6).")
    if mol.GetNumAtoms() != 6 or mol.GetNumBonds() != 6:
        raise ValueError("The recognised graph does not match the six-atom benzene pilot.")
    return {"canonical_smiles": canonical, "formula": actual_formula, "atom_count": mol.GetNumAtoms(), "bond_count": mol.GetNumBonds()}


def _validate_image_bytes(image: bytes, content_type: str) -> None:
    if content_type not in ALLOWED_TYPES:
        raise ValueError("Upload a JPG, PNG or WEBP image.")
    if not image or len(image) > MAX_IMAGE_BYTES:
        raise ValueError("Image must be between 1 byte and 8 MB.")
    try:
        from PIL import Image
        from io import BytesIO
        with Image.open(BytesIO(image)) as decoded:
            decoded.verify()
        with Image.open(BytesIO(image)) as decoded:
            if decoded.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValueError("The uploaded file content is not a supported image.")
            if decoded.width < 120 or decoded.height < 120:
                raise ValueError("Image is too small. Upload a clearer image at least 120 × 120 pixels.")
            if decoded.width * decoded.height > 25_000_000:
                raise ValueError("Image dimensions are too large for this prototype.")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("The uploaded file is not a valid JPG, PNG or WEBP image.") from exc


def analyze_image(image: bytes, content_type: str) -> dict:
    _validate_image_bytes(image, content_type)
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()
    data_url = f"data:{content_type};base64,{base64.b64encode(image).decode('ascii')}"
    response = _client().responses.create(
        model=model,
        input=[{
            "role": "user",
            "content": [
                {"type": "input_text", "text": (
                    "You are reading a chemistry textbook image for an accessibility pilot. "
                    "This pilot supports BENZENE ONLY. Inspect the image and identify whether the "
                    "depicted chemical structure is clearly benzene: a six-carbon aromatic ring, "
                    "formula C6H6. Do not guess from surrounding text alone. If cropped, blurry, "
                    "ambiguous, or not benzene, return needs_confirmation or unsupported. "
                    "Only use a benzene SMILES when visually supported. Return confidence from 0 to 1."
                )},
                {"type": "input_image", "image_url": data_url, "detail": "high"}
            ]
        }],
        text={"format": {"type": "json_schema", "name": "benzene_image_analysis", "strict": True, "schema": SCHEMA}}
    )
    try:
        result = json.loads(response.output_text)
    except Exception as exc:
        raise RuntimeError("The AI returned an unreadable analysis. Please try a clearer image.") from exc
    if result["status"] != "recognized":
        return {"ok": False, "status": result["status"], "analysis": result,
                "message": result["reason"] or "The image could not be confidently identified as benzene."}
    confidence = result["confidence"]
    if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
        raise RuntimeError("The AI returned an invalid confidence value.")
    if confidence < MIN_CONFIDENCE:
        return {"ok": False, "status": "needs_confirmation", "analysis": result,
                "message": f"Recognition confidence is below the prototype threshold ({MIN_CONFIDENCE:.0%}). Please upload a clearer image."}
    # Only permit the one structure supported by this pilot. Never pass raw model graph to hardware.
    validation = _validate_with_rdkit(result["smiles"], result["formula"])
    structure = resolve_structure(molecule_id="benzene")
    return {
        "ok": True,
        "status": "recognized",
        "analysis": result,
        "validation": {**validation, "validated_by": "RDKit", "pilot_scope_match": True},
        "structure": structure,
        "tactile_sequence": tactile_sequence(structure),
        "notice": "AI image interpretation was checked against the supported benzene graph. Confirm the source image if any label or bond is unclear."
    }
