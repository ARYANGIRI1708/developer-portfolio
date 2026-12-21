from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    subject: str = Field(..., min_length=3, max_length=160)
    message: str = Field(..., min_length=10, max_length=4000)


class ContactResponse(BaseModel):
    ok: bool
    message: str
    stored: bool = False
    emailed: bool = False


class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    email: str


class HealthResponse(BaseModel):
    status: str
    environment: str
    services: Dict[str, bool]


class PortfolioResponse(BaseModel):
    profile: Dict[str, Any]
    about: Dict[str, Any]
    education: List[Dict[str, Any]]
    skills: List[Dict[str, Any]]
    currentlyLearning: List[str]
    credentials: List[Dict[str, Any]]
    source: Optional[str] = "fallback"
