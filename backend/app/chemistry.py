"""Deterministic, deliberately narrow chemistry model for the SparshAI pilot.

The first supported molecule is benzene. This module does not claim to infer
molecular structures from photographs; it turns a verified structure identifier
or supported SMILES into a stable atom/bond graph for tactile exploration.
"""
from __future__ import annotations

from dataclasses import dataclass


BENZENE_SMILES = "c1ccccc1"
BENZENE_ALTERNATE_SMILES = "C1=CC=CC=C1"


@dataclass(frozen=True)
class Atom:
    id: str
    index: int
    element: str
    atomic_number: int
    neighbours: tuple[int, ...]
    implicit_hydrogens: int


def benzene_structure() -> dict:
    atoms = []
    for index in range(1, 7):
        previous_index = 6 if index == 1 else index - 1
        next_index = 1 if index == 6 else index + 1
        atoms.append({
            "id": f"C{index}",
            "index": index,
            "element": "C",
            "atomic_number": 6,
            "neighbours": [previous_index, next_index],
            "implicit_hydrogens": 1,
        })
    bonds = []
    for index in range(1, 7):
        target = 1 if index == 6 else index + 1
        # Aromatic bonds are represented explicitly as aromatic, not as a
        # misleading fixed alternating single/double assignment.
        bonds.append({"source": index, "target": target, "order": "aromatic"})
    return {
        "id": "benzene",
        "name": "Benzene",
        "formula": "C6H6",
        "canonical_smiles": BENZENE_SMILES,
        "input_smiles": BENZENE_SMILES,
        "atom_count": 6,
        "bond_count": 6,
        "atoms": atoms,
        "bonds": bonds,
        "structure_verified": True,
        "scope_notice": "Pilot support is limited to benzene (C6H6). No photo-to-structure inference is performed.",
    }


def resolve_structure(smiles: str | None = None, molecule_id: str | None = None) -> dict:
    normalized = (smiles or "").strip()
    if (molecule_id or "").lower() == "benzene" or normalized in {BENZENE_SMILES, BENZENE_ALTERNATE_SMILES}:
        structure = benzene_structure()
        structure["input_smiles"] = normalized or BENZENE_SMILES
        return structure
    raise ValueError("This pilot currently supports benzene only. Use molecule_id='benzene' or SMILES 'c1ccccc1'.")


def atom_detail(structure: dict, atom_index: int) -> dict:
    if atom_index < 1 or atom_index > structure["atom_count"]:
        raise ValueError("atom_index must be between 1 and 6 for the benzene pilot.")
    atom = structure["atoms"][atom_index - 1]
    neighbours = [structure["atoms"][n - 1] for n in atom["neighbours"]]
    return {"atom": atom, "neighbours": neighbours, "explanation": (
        f"Carbon {atom_index} is part of the benzene ring. It is bonded to "
        f"carbon {atom['neighbours'][0]} and carbon {atom['neighbours'][1]}. "
        "It also has one hydrogen attached."
    )}


def tactile_sequence(structure: dict) -> list[dict]:
    """Create a short, deterministic spoken/Braille-label sequence for atoms."""
    return [
        {"step": atom["index"], "atom_id": atom["id"], "label": f"Carbon {atom['index']}",
         "element": atom["element"], "neighbours": atom["neighbours"],
         "spoken_text": f"Carbon {atom['index']}. Connected to carbon {atom['neighbours'][0]} and carbon {atom['neighbours'][1]}."}
        for atom in structure["atoms"]
    ]
