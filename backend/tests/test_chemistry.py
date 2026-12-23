from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_benzene_structure_is_six_carbon_six_aromatic_bonds():
    response = client.get('/v1/chemistry/benzene')
    assert response.status_code == 200
    data = response.json()
    assert data['formula'] == 'C6H6'
    assert data['atom_count'] == 6
    assert data['bond_count'] == 6
    assert all(atom['element'] == 'C' and len(atom['neighbours']) == 2 for atom in data['atoms'])
    assert all(bond['order'] == 'aromatic' for bond in data['bonds'])


def test_supported_benzene_smiles_resolves():
    response = client.post('/v1/chemistry/structure', json={'smiles': 'C1=CC=CC=C1'})
    assert response.status_code == 200
    assert response.json()['id'] == 'benzene'


def test_unsupported_smiles_is_rejected_instead_of_guessed():
    response = client.post('/v1/chemistry/structure', json={'smiles': 'CCO'})
    assert response.status_code == 422


def test_atom_lookup_returns_two_neighbours():
    response = client.post('/v1/chemistry/atom', json={'atom_index': 1})
    assert response.status_code == 200
    data = response.json()
    assert data['atom']['id'] == 'C1'
    assert [atom['index'] for atom in data['neighbours']] == [6, 2]


def test_atom_lookup_rejects_out_of_range_index():
    response = client.post('/v1/chemistry/atom', json={'atom_index': 7})
    assert response.status_code == 422


def test_ai_image_endpoint_requires_image_file():
    response = client.post('/v1/chemistry/analyze-image', files={'file': ('notes.txt', b'not an image', 'text/plain')})
    assert response.status_code == 422
    assert 'JPG' in response.json()['detail']


def test_rdkit_accepts_benzene_and_rejects_ethanol():
    from app.ai_chemistry import _validate_with_rdkit
    assert _validate_with_rdkit('c1ccccc1', 'C6H6')['atom_count'] == 6
    try:
        _validate_with_rdkit('CCO', 'C2H6O')
    except ValueError as exc:
        assert 'does not validate' in str(exc)
    else:
        raise AssertionError('Non-benzene structure should be rejected')


def test_image_validation_checks_real_image_bytes():
    from io import BytesIO
    from PIL import Image
    from app.ai_chemistry import _validate_image_bytes

    buffer = BytesIO()
    Image.new("RGB", (200, 200), "white").save(buffer, format="PNG")
    _validate_image_bytes(buffer.getvalue(), "image/png")

    try:
        _validate_image_bytes(b"not really a png", "image/png")
    except ValueError as exc:
        assert "valid" in str(exc)
    else:
        raise AssertionError("Invalid image bytes must be rejected")


def test_image_validation_rejects_tiny_images():
    from io import BytesIO
    from PIL import Image
    from app.ai_chemistry import _validate_image_bytes

    buffer = BytesIO()
    Image.new("RGB", (40, 40), "white").save(buffer, format="PNG")
    try:
        _validate_image_bytes(buffer.getvalue(), "image/png")
    except ValueError as exc:
        assert "too small" in str(exc)
    else:
        raise AssertionError("Tiny images must be rejected")
