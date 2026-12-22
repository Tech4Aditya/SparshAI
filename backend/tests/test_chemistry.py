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
