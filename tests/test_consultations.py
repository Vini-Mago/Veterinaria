import pytest
from fastapi import status
from datetime import datetime, timedelta

def test_create_consultation(client, auth_token):
    """Testa criação de consulta"""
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
    
    user_response = client.get("/auth/me", headers=headers)
    veterinarian_id = user_response.json()["id"]
    
    # Criar consulta
    today = datetime.now().strftime("%Y-%m-%d")
    consultation_data = {
        "patient_id": patient_id,
        "veterinarian_id": veterinarian_id,
        "date": today,
        "diagnosis": "Exame de rotina",
        "treatment": "Nenhum tratamento necessário",
        "observations": "Paciente saudável"
    }
    response = client.post("/consultations/", json=consultation_data, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["patient_id"] == patient_id
    assert data["diagnosis"] == consultation_data["diagnosis"]
    assert "id" in data

def test_create_consultation_with_appointment(client, auth_token):
    """Testa criação de consulta vinculada a agendamento"""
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
    appointment_response = client.post("/appointments/", json=appointment_data, headers=headers)
    appointment_id = appointment_response.json()["id"]
    
    # Criar consulta vinculada ao agendamento
    consultation_data = {
        "appointment_id": appointment_id,
        "patient_id": patient_id,
        "veterinarian_id": veterinarian_id,
        "date": tomorrow,
        "diagnosis": "Exame de rotina",
        "treatment": "Nenhum tratamento necessário"
    }
    response = client.post("/consultations/", json=consultation_data, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["appointment_id"] == appointment_id
    
    # Verificar que o agendamento foi marcado como completed
    appointment_check = client.get(f"/appointments/{appointment_id}", headers=headers)
    assert appointment_check.json()["status"] == "completed"

def test_get_consultations(client, auth_token):
    """Testa listagem de consultas"""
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
    
    # Criar consultas
    today = datetime.now().strftime("%Y-%m-%d")
    for i in range(2):
        consultation_data = {
            "patient_id": patient_id,
            "veterinarian_id": veterinarian_id,
            "date": today,
            "diagnosis": f"Diagnóstico {i}",
            "treatment": f"Tratamento {i}"
        }
        client.post("/consultations/", json=consultation_data, headers=headers)
    
    # Listar consultas
    response = client.get("/consultations/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2

def test_get_consultations_by_patient(client, auth_token):
    """Testa listagem de consultas por paciente (histórico médico)"""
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
    
    # Criar consultas para o paciente
    today = datetime.now().strftime("%Y-%m-%d")
    for i in range(2):
        consultation_data = {
            "patient_id": patient_id,
            "veterinarian_id": veterinarian_id,
            "date": today,
            "diagnosis": f"Diagnóstico {i}",
            "treatment": f"Tratamento {i}"
        }
        client.post("/consultations/", json=consultation_data, headers=headers)
    
    # Buscar histórico do paciente
    response = client.get(f"/consultations/patient/{patient_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    assert all(c["patient_id"] == patient_id for c in data)

def test_update_consultation(client, auth_token):
    """Testa atualização de consulta"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutor, paciente e consulta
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
    
    today = datetime.now().strftime("%Y-%m-%d")
    consultation_data = {
        "patient_id": patient_id,
        "veterinarian_id": veterinarian_id,
        "date": today,
        "diagnosis": "Diagnóstico inicial",
        "treatment": "Tratamento inicial"
    }
    create_response = client.post("/consultations/", json=consultation_data, headers=headers)
    consultation_id = create_response.json()["id"]
    
    # Atualizar consulta
    update_data = {
        "diagnosis": "Diagnóstico atualizado",
        "treatment": "Tratamento atualizado",
        "medications": "Medicação prescrita"
    }
    response = client.put(f"/consultations/{consultation_id}", json=update_data, headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["diagnosis"] == update_data["diagnosis"]
    assert data["treatment"] == update_data["treatment"]
    assert data["medications"] == update_data["medications"]

