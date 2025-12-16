from pydantic import BaseModel, EmailStr


class UserSignUp(BaseModel):
    email: EmailStr
    password: str


class UserSignIn(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    partner_id: int | None = None


class UserResponse(BaseModel):
    id: int
    email: str
    partner_id: int | None
    is_active: bool

    class Config:
        from_attributes = True
