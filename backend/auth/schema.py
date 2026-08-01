from typing import Optional
from datetime import datetime

from pydantic import BaseModel


class RecruiterRegisterRequest(BaseModel):
    email: str
    password: str


class IntervieweeRegisterRequest(BaseModel):
    examinee_number: str
    name: str


class IntervieweeApprovalRegisterRequest(BaseModel):
    email: str
    password: str
    name: str
    department: Optional[str] = None
    position: Optional[str] = None


class RecruiterLoginRequest(BaseModel):
    email: str
    password: str


class AuthLoginRequest(BaseModel):
    email: str
    password: str


class IntervieweeLoginRequest(BaseModel):
    examinee_number: str
    name: str


class UserResponse(BaseModel):
    user_id: int
    role: str
    email: Optional[str] = None
    examinee_number: Optional[str] = None
    name: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    role: str


class MessageResponse(BaseModel):
    message: str


class PendingUserResponse(BaseModel):
    id: int
    email: str
    name: str
    department: Optional[str] = None
    position: Optional[str] = None
    created_at: Optional[datetime] = None
