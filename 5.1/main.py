from fastapi import FastAPI, Response, Cookie, HTTPException
from typing import Optional
import uuid

app = FastAPI()

# "База данных" пользователей (для демо)
VALID_CREDENTIALS = {
    "user123": "password123"
}

@app.post("/login")
async def login(
    response: Response,
    username: str,
    password: str
):
    """
    Принимает username и password
    Если верные - устанавливает cookie session_token.
    """
    # Проверяем учётные данные
    if username in VALID_CREDENTIALS and VALID_CREDENTIALS[username] == password:
        # Генерируем уникальный токен сессии
        session_token = str(uuid.uuid4())
        
        # Устанавливаем безопасную cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,      # недоступно из JavaScript 
            max_age=300,        # время жизни 5 минут 
            secure=False,       # в продакшене True (только HTTPS)
            samesite="lax"      # защита от CSRF
        )
        return {"message": "Login successful"}
    
    # Если данные неверные
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/user")
async def get_user(session_token: Optional[str] = Cookie(None)):
    """
    Защищённый маршрут. Требует валидную cookie session_token.
    """
    # Проверяем наличие cookie
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    #просто возвращаем профиль
    
    return {
        "username": "user123",
        "email": "user@example.com",
        "message": "This is protected profile data"
    }

