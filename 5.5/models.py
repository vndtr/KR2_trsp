from pydantic import BaseModel, Field, field_validator
import re

class CommonHeaders(BaseModel):
    """
    Pydantic модель для общих заголовков HTTP.
    """
    user_agent: str = Field(alias="user-agent")
    accept_language: str = Field(alias="accept-language")
    
    @field_validator("accept_language")
    def validate_accept_language(cls, v):
        """
        Проверяет формат Accept-Language.
        """
        if not v:
            raise ValueError("Accept-Language header is required")

        # Должен содержать буквы, дефисы, точки с запятой
        allowed_pattern = r'^[a-zA-Z]{2}(-[A-Z]{2})?(,[a-zA-Z]{2}(-[A-Z]{2})?(;q=[0-1]?\.[0-9]+)?)*$'
        if not re.match(allowed_pattern, v):
            raise ValueError("Invalid Accept-Language format")
        
        return v
    
    class Config:
        # Позволяем использовать как оригинальные имена, так и имена полей
        populate_by_name = True
        # Для совместимости с FastAPI
        from_attributes = True