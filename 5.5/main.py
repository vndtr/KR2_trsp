from fastapi import FastAPI, Response, HTTPException, Header, Request
from datetime import datetime
from models import CommonHeaders

app = FastAPI()

@app.get("/headers")
async def get_headers(headers: CommonHeaders = Header()):
    """
    Возвращает заголовки User-Agent и Accept-Language.
    Использует модель CommonHeaders для валидации.
    """
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

@app.get("/info")
async def get_info(
    response: Response,
    headers: CommonHeaders = Header()
):
    """
    Возвращает:
     приветственное сообщение
     заголовки
    дополнительный заголовок X-Server-Time с серверным временем
    """
    # Добавляем серверное время в заголовки ответа
    current_time = datetime.now().isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return {
        "message": " Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }

#обработчик ошибок валидации
@app.exception_handler(HTTPException)
async def validation_exception_handler(request, exc):
    """
    Кастомизация сообщений об ошибках 
    """
    if exc.status_code == 422:  
        return Response(
            content=exc.detail,
            status_code=400  
        )
    return exc

@app.get("/")
async def root():
    return {
        "message": "Headers API with Pydantic models",
        "endpoints": [
            "/headers - Get User-Agent and Accept-Language",
            "/info - Get headers with welcome message and X-Server-Time",
            "/docs - Interactive documentation"
        ]
    }

# Для демонстрации работы с заголовками
@app.get("/debug")
async def debug_headers(request: Request):
    """
    Отладочный маршрут, показывающий все заголовки
    """
    return {"all_headers": dict(request.headers)}