from fastapi import FastAPI, Header, HTTPException, Request
import re
from typing import Optional

app = FastAPI()

# Функция для проверки формата Accept-Language
def validate_accept_language(accept_language: str) -> bool:
    """
    Проверяет, соответствует ли заголовок Accept-Language формату.
    """
    if not accept_language:
        return False
    # проверяем, что не пусто и нет явно недопустимых символов
    allowed_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-;q=.,")
    return all(char in allowed_chars for char in accept_language)

@app.get("/headers")
async def get_headers(
    user_agent: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None)
):
    """
    Возвращает заголовки User-Agent и Accept-Language.
    Требует их обязательного наличия.
    """
    # Проверяем наличие обязательных заголовков
    if not user_agent:
        raise HTTPException(
            status_code=400,
            detail="Missing required header: User-Agent"
        )
    
    if not accept_language:
        raise HTTPException(
            status_code=400,
            detail="Missing required header: Accept-Language"
        )
    
    # проверяем формат Accept-Language
    if not validate_accept_language(accept_language):
        raise HTTPException(
            status_code=400,
            detail="Invalid Accept-Language format"
        )
    
    # Возвращаем заголовки
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }

# Альтернативный вариант с использованием Request (для демонстрации)
@app.get("/headers-request")
async def get_headers_request(request: Request):
    """
    Показывает альтернативный способ доступа к заголовкам.
    """
    user_agent = request.headers.get("user-agent")
    accept_language = request.headers.get("accept-language")
    
    if not user_agent:
        raise HTTPException(
            status_code=400,
            detail="Missing required header: User-Agent"
        )
    
    if not accept_language:
        raise HTTPException(
            status_code=400,
            detail="Missing required header: Accept-Language"
        )
    
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language,
        "method": "via Request object"
    }

# Тестовый маршрут для демонстрации всех заголовков
@app.get("/headers-all")
async def get_all_headers(request: Request):
    """
    Возвращает ВСЕ заголовки запроса (для отладки).
    """
    return {
        "all_headers": dict(request.headers)
    }

@app.get("/")
async def root():
    return {
        "message": "Headers API. Go to /docs",
        "endpoints": [
            "/headers - Get User-Agent and Accept-Language",
            "/headers-request - Same via Request object",
            "/headers-all - Get all headers (debug)"
        ]
    }