from fastapi import FastAPI, Response, Cookie, HTTPException
from typing import Optional
import uuid
from itsdangerous import Signer
import re

app = FastAPI()

# Секретный ключ 
SECRET_KEY = "my-super-secret-key-12345-change-in-production"
signer = Signer(SECRET_KEY)

# База данных пользователей (для демо)
VALID_CREDENTIALS = {
    "user123": "password123"
}

# База данных профилей (по user_id)
USER_PROFILES = {
    "user123": {  # Используем логин как user_id 
        "username": "user123",
        "email": "user@example.com",
        "full_name": "Test User",
        "age": 30
    }
}

def validate_user_id(user_id: str) -> bool:
    """
    Проверяет, соответствует ли user_id требованиям:
    - UUID, ИЛИ
    - минимум 8 символов, только латинские буквы и цифры
    """
    # Проверка на UUID
    try:
        uuid_obj = uuid.UUID(user_id)
        return True
    except ValueError:
        pass
    
    # Проверка на латинские буквы и цифры, минимум 8 символов
    if re.match(r'^[a-zA-Z0-9]{8,}$', user_id):
        return True
    
    return False

@app.post("/login")
async def login(
    response: Response,
    username: str,
    password: str
):
    """
    Аутентификация и установка подписанной cookie в формате user_id.signature
    """
    # Проверяем учётные данные
    if username in VALID_CREDENTIALS and VALID_CREDENTIALS[username] == password:
        
        user_id = username
        if not validate_user_id(user_id):
            user_id = username.ljust(8, '0')  

        signed_token = signer.sign(user_id).decode()
        
        # Устанавливаем cookie
        response.set_cookie(
            key="session_token",
            value=signed_token,
            httponly=True,
            max_age=300,  # 5 минут
            secure=False,
            samesite="lax"
        )
        
        return {
            "message": "Login successful",
            "user_id": user_id,
            "token_format": "user_id.signature"
        }
    
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/profile")
async def get_profile(session_token: Optional[str] = Cookie(None)):
    """
    Защищённый маршрут. Проверяет подпись в формате user_id.signature
    """
    if not session_token:
        raise HTTPException(status_code=401, detail="No session token")
    
    try:
        # Проверяем подпись и извлекаем user_id
    
        user_id = signer.unsign(session_token).decode()
        
        # Проверяем, что user_id валидный 
        if not validate_user_id(user_id):
            raise HTTPException(status_code=401, detail="Invalid user ID format")
        
        # Ищем профиль
        if user_id in USER_PROFILES:
            return USER_PROFILES[user_id]
        else:
            # Если профиля нет 
            return {
                "user_id": user_id,
                "message": "User authenticated but profile not found"
            }
            
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid session signature")

@app.get("/debug/token")
async def debug_token(session_token: Optional[str] = Cookie(None)):
    """Вспомогательный маршрут для отладки """
    if not session_token:
        return {"error": "No token"}
    
    try:
        parts = session_token.split('.')
        return {
            "full_token": session_token,
            "parts": parts,
            "user_id": parts[0] if len(parts) > 0 else None,
            "signature": parts[1] if len(parts) > 1 else None,
            "valid": True
        }
    except:
        return {"full_token": session_token, "valid": False}
