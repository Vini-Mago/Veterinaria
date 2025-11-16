import pytest
from fastapi import status
from datetime import datetime, timedelta

def test_create_appointment(client, auth_token):
    """Testa criação de agendamento"""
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
    patient_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = patient_response.json()["id"]
    
    # Criar veterinário (já existe do auth_token, mas vamos usar)
    # O usuário criado no auth_token já é admin/veterinarian
    user_response = client.get("/auth/me", headers=headers)
    veterinarian_id = user_response.json()["id"]
    
    # Criar agendamento
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    appointment_data = {
        "patient_id": patient_id,
        "veterinarian_id": veterinarian_id,
        "date": tomorrow,
        "time": "14:00",
        "notes": "Consulta de rotina"
    }
    response = client.post("/appointments/", json=appointment_data, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["patient_id"] == patient_id
    assert data["veterinarian_id"] == veterinarian_id
    assert data["status"] == "scheduled"
    assert "id" in data

def test_get_appointments(client, auth_token):
    """Testa listagem de agendamentos"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor e paciente
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    patient_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = patient_response.json()["id"]
    
    user_response = client.get("/auth/me", headers=headers)
    veterinarian_id = user_response.json()["id"]
    
    # Criar agendamentos
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    for i in range(2):
        appointment_data = {
            "patient_id": patient_id,
            "veterinarian_id": veterinarian_id,
            "date": tomorrow,
            "time": f"1{i}:00",
            "notes": f"Consulta {i}"
        }
        client.post("/appointments/", json=appointment_data, headers=headers)
    
    # Listar agendamentos
    response = client.get("/appointments/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2

def test_update_appointment_status(client, auth_token):
    """Testa atualização de status do agendamento"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor, paciente e agendamento
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    patient_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = patient_response.json()["id"]
    
    user_response = client.get("/auth/me", headers=headers)
    veterinarian_id = user_response.json()["id"]
    
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    appointment_data = {
        "patient_id": patient_id,
        "veterinarian_id": veterinarian_id,
        "date": tomorrow,
        "time": "14:00",
        "notes": "Consulta de rotina"
    }
    create_response = client.post("/appointments/", json=appointment_data, headers=headers)
    appointment_id = create_response.json()["id"]
    
    # Atualizar status
    update_data = {"status": "completed"}
    response = client.put(f"/appointments/{appointment_id}", json=update_data, headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "completed"

def test_get_appointments_by_date(client, auth_token):
    """Testa listagem de agendamentos por data"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor e paciente
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    tutor_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = tutor_response.json()["id"]
    
    patient_data = {
        "name": "Rex",
        "species": "Cão",
        "breed": "Golden Retriever",
        "age": 3.5,
        "weight": 25.0,
        "tutor_id": tutor_id
    }
    patient_response = client.post("/patients/", json=patient_data, headers=headers)
    patient_id = patient_response.json()["id"]
    
    user_response = client.get("/auth/me", headers=headers)
    veterinarian_id = user_response.json()["id"]
    
    # Criar agendamento para amanhã
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    appointment_data = {
        "patient_id": patient_id,
        "veterinarian_id": veterinarian_id,
        "date": tomorrow,
        "time": "14:00",
        "notes": "Consulta"
    }
    client.post("/appointments/", json=appointment_data, headers=headers)
    
    # Buscar agendamentos por data
    response = client.get(f"/appointments/date/{tomorrow}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["date"] == tomorrow

