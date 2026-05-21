from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
from prisma import Prisma
from prisma.errors import UniqueViolationError
import os

# -------- Environment variables --------
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

router = APIRouter()
db = Prisma()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------- Models --------
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str | None = None
    role: str | None = "user"

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: int | None = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    name: str | None = None
    role: str = "user"
    isActive: bool | None = True
    createdAt: datetime | None = None

# -------- Helpers --------
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# -------- Dependencies --------
async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserOut:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = await db.user.find_unique(where={"id": int(user_id)})
    if not user or not user.isActive:
        raise credentials_exception

    return UserOut(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        isActive=user.isActive,
        createdAt=user.createdAt
    )

# -------- Admin-only dependency --------
async def admin_only(current_user: UserOut = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# -------- Routes --------
@router.post("/register", response_model=UserOut)
async def register(payload: UserRegister):
    hashed = get_password_hash(payload.password)
    try:
        created = await db.user.create(
            data={
                "email": payload.email,
                "name": payload.name,
                "hashedPassword": hashed,
                "role": payload.role or "user"
            }
        )
    except UniqueViolationError:
        raise HTTPException(status_code=400, detail="Email already registered")

    return UserOut(
        id=created.id,
        email=created.email,
        name=created.name,
        role=created.role,
        isActive=created.isActive,
        createdAt=created.createdAt
    )

@router.post("/login", response_model=Token)
async def login(payload: LoginRequest):
    user = await db.user.find_unique(where={"email": payload.email})
    if not user or not user.hashedPassword:
        raise HTTPException(status_code=401, detail="Incorrect credentials")

    if not verify_password(payload.password, user.hashedPassword):
        raise HTTPException(status_code=401, detail="Incorrect credentials")

    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(access_token=access_token)

@router.get("/me", response_model=UserOut)
async def me(current_user: UserOut = Depends(get_current_user)):
    return current_user

@router.put("/update", response_model=UserOut)
async def update_user(
    name: str = Body(None),
    email: EmailStr = Body(None),
    role: str = Body(None),
    current_user: UserOut = Depends(get_current_user)
):
    updated = await db.user.update(
        where={"id": current_user.id},
        data={
            "name": name or current_user.name,
            "email": email or current_user.email,
            "role": role or current_user.role
        }
    )
    return UserOut(
        id=updated.id,
        email=updated.email,
        name=updated.name,
        role=updated.role,
        isActive=updated.isActive,
        createdAt=updated.createdAt
    )

@router.delete("/delete")
async def delete_user(current_user: UserOut = Depends(get_current_user)):
    await db.user.update(where={"id": current_user.id}, data={"isActive": False})
    return {"detail": "User deactivated successfully"}
