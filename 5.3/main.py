from fastapi import FastAPI, Response, Cookie, HTTPException
from typing import Optional, Tuple
import uuid
import time
import re
from itsdangerous import Signer

app = FastAPI()

# Секретный ключ
SECRET_KEY = "my-super-secret-key-12345-change-in-production"
signer = Signer(SECRET_KEY)

# База данных пользователей
VALID_CREDENTIALS = {
    "user123": "password123"
}

# База данных профилей
USER_PROFILES = {
    "user123": {
        "username": "user123",
        "email": "user@example.com",
        "full_name": "Test User"
    },
    "user1230": {
        "username": "user123",
        "email": "user@example.com",
        "full_name": "Test User (with padded ID)"
    }
}

def validate_user_id(user_id: str) -> bool:
    """Проверяет валидность user_id"""
    # Проверка на UUID
    try:
        uuid.UUID(user_id)
        return True
    except ValueError:
        pass
    
    # Проверка на латинские буквы и цифры
    if re.match(r'^[a-zA-Z0-9]{8,}$', user_id):
        return True
    
    return False

def create_session_token(user_id: str, timestamp: int = None) -> str:
    """
    Создаёт подписанный токен в формате: user_id.timestamp.signature
    """
    if timestamp is None:
        timestamp = int(time.time())
    
    # Данные для подписи 
    data_to_sign = f"{user_id}.{timestamp}"
    
    # Подписываем данные
    signed = signer.sign(data_to_sign).decode()
    
    return signed

def verify_session_token(token: str) -> Tuple[Optional[str], Optional[int], Optional[str]]:
    """
    Проверяет токен и возвращает (user_id, timestamp, error)
    """
    try:
        # Проверяем подпись и получаем данные
        data = signer.unsign(token).decode()
        
        # Разделяем на части 
        parts = data.split('.')
        if len(parts) != 2:
            return None, None, "Invalid token format"
        
        user_id, timestamp_str = parts
        
        # Проверяем user_id
        if not validate_user_id(user_id):
            return None, None, "Invalid user ID format"
        
        # Проверяем timestamp
        try:
            timestamp = int(timestamp_str)
        except ValueError:
            return None, None, "Invalid timestamp format"
        
        return user_id, timestamp, None
        
    except Exception as e:
        return None, None, "Invalid signature"

@app.post("/login")
async def login(
    response: Response,
    username: str,
    password: str
):
    """
    Аутентификация и установка cookie с временем
    """
    if username in VALID_CREDENTIALS and VALID_CREDENTIALS[username] == password:
        
        user_id = username
        if not validate_user_id(user_id):
            user_id = username.ljust(8, '0')
        
        # Создаём токен с текущим временем
        current_time = int(time.time())
        token = create_session_token(user_id, current_time)
        
        # Устанавливаем cookie
        response.set_cookie(
            key="session_token",
            value=token,
            httponly=True,
            max_age=300,  # 5 минут
            secure=False,
            samesite="lax"
        )
        
        return {
            "message": "Login successful",
            "user_id": user_id,
            "login_time": current_time,
            "session_duration": "5 minutes"
        }
    
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/profile")
async def get_profile(
    response: Response,
    session_token: Optional[str] = Cookie(None)
):
    """
    Защищённый маршрут с динамическим продлением сессии
    """
    if not session_token:
        raise HTTPException(status_code=401, detail="No session token")
    
    # Проверяем токен
    user_id, last_activity, error = verify_session_token(session_token)
    
    if error:
        raise HTTPException(status_code=401, detail=error)
    
    # Проверяем время
    current_time = int(time.time())
    time_passed = current_time - last_activity
    

    if time_passed >= 300:  # 5 минут
        raise HTTPException(status_code=401, detail="Session expired")
    
    should_refresh = time_passed >= 180 
    if should_refresh:
        # Создаём новый токен с обновлённым временем
        new_token = create_session_token(user_id, current_time)
        
        # Обновляем cookie
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            max_age=300,
            secure=False,
            samesite="lax"
        )
        
        # Ищем профиль
        profile = USER_PROFILES.get(user_id, {
            "user_id": user_id,
            "message": "Profile not found"
        })
        
        return {
            **profile,
            "session": {
                "refreshed": True,
                "last_activity": last_activity,
                "new_activity": current_time,
                "time_passed": time_passed,
                "next_refresh_threshold": current_time + 180
            }
        }
    else:
        # Не обновляем, просто возвращаем профиль
        profile = USER_PROFILES.get(user_id, {
            "user_id": user_id,
            "message": "Profile not found"
        })
        
        return {
            **profile,
            "session": {
                "refreshed": False,
                "last_activity": last_activity,
                "current_time": current_time,
                "time_passed": time_passed,
                "time_until_expiry": 300 - time_passed,
                "time_until_refresh": 180 - time_passed if time_passed < 180 else 0
            }
        }

# Отладочный маршрут для проверки токена
@app.get("/debug/token")
async def debug_token(session_token: Optional[str] = Cookie(None)):
    """Показывает структуру токена (только для отладки)"""
    if not session_token:
        return {"error": "No token"}
    
    try:
        # Проверяем подпись
        data = signer.unsign(session_token).decode()
        parts = data.split('.')
        
        user_id = parts[0] if len(parts) > 0 else None
        timestamp = parts[1] if len(parts) > 1 else None
        
        current_time = int(time.time())
        time_passed = current_time - int(timestamp) if timestamp else None
        
        return {
            "full_token": session_token,
            "unsigned_data": data,
            "parts": parts,
            "user_id": user_id,
            "timestamp": timestamp,
            "timestamp_readable": time.ctime(int(timestamp)) if timestamp else None,
            "current_time": current_time,
            "current_time_readable": time.ctime(current_time),
            "time_passed": time_passed,
            "time_passed_minutes": round(time_passed/60, 1) if time_passed else None,
            "should_refresh": time_passed >= 180 if time_passed else None,
            "is_expired": time_passed >= 300 if time_passed else None
        }
    except Exception as e:
        return {
            "full_token": session_token,
            "error": str(e),
            "valid": False
        }

# Маршрут для logout (очистка cookie)
@app.post("/logout")
async def logout(response: Response):
    """Очищает cookie сессии"""
    response.delete_cookie("session_token")
    return {"message": "Logged out"}

