import pytest
from fastapi import status

def test_create_tutor(client, auth_token):
    """Testa criação de tutor"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    response = client.post("/tutors/", json=tutor_data, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == tutor_data["name"]
    assert data["cpf"] == tutor_data["cpf"]
    assert "id" in data

def test_create_tutor_duplicate_cpf(client, auth_token):
    """Testa criação de tutor com CPF duplicado"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    # Criar primeiro tutor
    client.post("/tutors/", json=tutor_data, headers=headers)
    # Tentar criar segundo tutor com mesmo CPF
    response = client.post("/tutors/", json=tutor_data, headers=headers)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_get_tutors(client, auth_token):
    """Testa listagem de tutores"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar alguns tutores
    for i in range(3):
        tutor_data = {
            "name": f"Tutor {i}",
            "cpf": f"123.456.789-0{i}",
            "phone": f"(11) 99999-999{i}",
            "email": f"tutor{i}@example.com",
            "address": f"Rua Teste, {i}"
        }
        client.post("/tutors/", json=tutor_data, headers=headers)
    
    # Listar tutores
    response = client.get("/tutors/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 3

def test_get_tutor_by_id(client, auth_token):
    """Testa busca de tutor por ID"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    create_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = create_response.json()["id"]
    
    # Buscar tutor
    response = client.get(f"/tutors/{tutor_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == tutor_id
    assert data["name"] == tutor_data["name"]

def test_get_tutor_not_found(client, auth_token):
    """Testa busca de tutor inexistente"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.get("/tutors/999", headers=headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_update_tutor(client, auth_token):
    """Testa atualização de tutor"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    create_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = create_response.json()["id"]
    
    # Atualizar tutor
    update_data = {"name": "João Silva Atualizado", "phone": "(11) 88888-8888"}
    response = client.put(f"/tutors/{tutor_id}", json=update_data, headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["phone"] == update_data["phone"]

def test_delete_tutor(client, auth_token):
    """Testa deleção de tutor"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    tutor_data = {
        "name": "João Silva",
        "cpf": "123.456.789-00",
        "phone": "(11) 99999-9999",
        "email": "joao@example.com",
        "address": "Rua Teste, 123"
    }
    create_response = client.post("/tutors/", json=tutor_data, headers=headers)
    tutor_id = create_response.json()["id"]
    
    # Deletar tutor
    response = client.delete(f"/tutors/{tutor_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verificar que foi deletado
    get_response = client.get(f"/tutors/{tutor_id}", headers=headers)
    assert get_response.status_code == status.HTTP_404_NOT_FOUND

def test_search_tutors(client, auth_token):
    """Testa busca de tutores por termo"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Criar tutores
    tutors = [
        {"name": "João Silva", "cpf": "111.111.111-11", "phone": "(11) 11111-1111", "email": "joao@example.com", "address": "Rua 1"},
        {"name": "Maria Santos", "cpf": "222.222.222-22", "phone": "(11) 22222-2222", "email": "maria@example.com", "address": "Rua 2"},
    ]
    for tutor in tutors:
        client.post("/tutors/", json=tutor, headers=headers)
    
    # Buscar por nome
    response = client.get("/tutors/?search=João", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert "João" in data[0]["name"]

