#!/usr/bin/env python3
"""
Script para inicializar o banco de dados com dados de exemplo
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app import models
from app.auth import get_password_hash

def create_tables():
    """Cria todas as tabelas no banco de dados"""
    Base.metadata.create_all(bind=engine)
    print("Tabelas criadas com sucesso!")

def create_admin_user():
    """Cria usuário administrador padrão"""
    db = SessionLocal()
    try:
        # Verificar se já existe um admin
        existing_admin = db.query(models.User).filter(models.User.email == "admin@vetclinic.com").first()
        if existing_admin:
            print("AVISO: Usuario admin ja existe!")
            return
        
        # Criar usuário admin
        admin_user = models.User(
            name="Dr. Administrador",
            email="admin@vetclinic.com",
            hashed_password=get_password_hash("admin123"),
            role="admin",
            active=True
        )
        
        db.add(admin_user)
        db.commit()
        print("Usuario administrador criado!")
        print("   Email: admin@vetclinic.com")
        print("   Senha: admin123")
        
    except Exception as e:
        print(f"ERRO ao criar usuario admin: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_users():
    """Cria usuários de exemplo"""
    db = SessionLocal()
    try:
        sample_users = [
            {
                "name": "Dr. Maria Silva",
                "email": "maria@vetclinic.com",
                "password": "maria123",
                "role": "veterinarian"
            },
            {
                "name": "João Recepção",
                "email": "joao@vetclinic.com",
                "password": "joao123",
                "role": "receptionist"
            }
        ]
        
        for user_data in sample_users:
            # Verificar se usuário já existe
            existing_user = db.query(models.User).filter(models.User.email == user_data["email"]).first()
            if existing_user:
                print(f"AVISO: Usuario {user_data['email']} ja existe!")
                continue
            
            # Criar usuário
            user = models.User(
                name=user_data["name"],
                email=user_data["email"],
                hashed_password=get_password_hash(user_data["password"]),
                role=user_data["role"],
                active=True
            )
            
            db.add(user)
            print(f"Usuario {user_data['email']} criado!")
        
        db.commit()
        
    except Exception as e:
        print(f"ERRO ao criar usuarios de exemplo: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """Função principal"""
    print("Inicializando banco de dados...")
    
    # Criar tabelas
    create_tables()
    
    # Criar usuário admin
    create_admin_user()
    
    # Criar usuários de exemplo
    create_sample_users()
    
    print("\nInicializacao concluida!")
    print("\nUsuarios criados:")
    print("   admin@vetclinic.com (admin) - senha: admin123")
    print("   maria@vetclinic.com (veterinarian) - senha: maria123")
    print("   joao@vetclinic.com (receptionist) - senha: joao123")
    print("\nAcesse a API em: http://localhost:8000")
    print("Documentacao: http://localhost:8000/docs")

if __name__ == "__main__":
    main()



