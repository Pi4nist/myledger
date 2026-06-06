from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    nickname: str | None = None


class UserResponse(BaseModel):
    id: int
    username: str
    nickname: str | None = None
    avatar_url: str | None = None
    monthly_budget: float

    class Config:
        from_attributes = True


class UserUpdateRequest(BaseModel):
    nickname: str | None = None
    avatar_url: str | None = None
    monthly_budget: float | None = None


class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str
