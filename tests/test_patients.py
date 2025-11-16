import pytest
from fastapi import status

def test_create_patient(client, auth_token):
    """Testa criação de paciente"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Primeiro criar um tutor
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    # Criar paciente
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    response = client.post("/patients/", json=patient_data, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == patient_data["name"]
    assert data["species"] == patient_data["species"]
    assert "id" in data

def test_create_patient_invalid_tutor(client, auth_token):
    """Testa criação de paciente com tutor inexistente"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": 999
    }
    response = client.post("/patients/", json=patient_data, headers=headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_get_patients(client, auth_token):
    """Testa listagem de pacientes"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    # Criar pacientes
    for i in range(3):
        patient_data = {
            "name": f"Pet {i}",
            "species": "Cão",
            "breed": "Breed {i}",
            "age": float(i + 1),
            "weight": float(10 + i),
            "tutor_id": tutor_id
        }
        client.post("/patients/", json=patient_data, headers=headers)
    
    # Listar pacientes
    response = client.get("/patients/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 3

def test_get_patient_by_id(client, auth_token):
    """Testa busca de paciente por ID"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    # Criar paciente
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    create_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = create_response.json()["id"]
    
    # Buscar paciente
    response = client.get(f"/patients/{patient_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == patient_id
    assert data["name"] == patient_data["name"]

def test_update_patient(client, auth_token):
    """Testa atualização de paciente"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    # Criar paciente
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    create_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = create_response.json()["id"]
    
    # Atualizar paciente
    update_data = {"name": "Rex Atualizado", "weight": 30.0}
    response = client.put(f"/patients/{patient_id}", json=update_data, headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["weight"] == update_data["weight"]

def test_delete_patient(client, auth_token):
    """Testa deleção de paciente"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    # Criar paciente
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    create_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = create_response.json()["id"]
    
    # Deletar paciente
    response = client.delete(f"/patients/{patient_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verificar que foi deletado
    get_response = client.get(f"/patients/{patient_id}", headers=headers)
    assert get_response.status_code == status.HTTP_404_NOT_FOUND

def test_get_patients_by_tutor(client, auth_token):
    """Testa listagem de pacientes por tutor"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    # Criar pacientes para o tutor
    for i in range(2):
        patient_data = {
            "name": f"Pet {i}",
            "species": "Cão",
            "breed": "Breed",
            "age": float(i + 1),
            "weight": float(10 + i),
            "tutor_id": tutor_id
        }
        client.post("/patients/", json=patient_data, headers=headers)
    
    # Listar pacientes do tutor
    response = client.get(f"/patients/tutor/{tutor_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2

