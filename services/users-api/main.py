from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(
    title="Users API",
    description="User management API with authentication and profile management capabilities",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique user identifier")
    email: EmailStr = Field(..., description="User email address", example="john.doe@example.com")
    username: str = Field(..., description="Username", example="johndoe")
    full_name: str = Field(..., description="Full name", example="John Doe")
    role: str = Field(default="user", description="User role", example="user")
    is_active: bool = Field(default=True, description="Account status")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Account creation timestamp")

class UserCreate(BaseModel):
    email: EmailStr = Field(..., example="john.doe@example.com")
    username: str = Field(..., min_length=3, max_length=50, example="johndoe")
    full_name: str = Field(..., min_length=1, max_length=200, example="John Doe")
    password: str = Field(..., min_length=8, max_length=100, example="securepassword123")
    role: Optional[str] = Field(default="user", example="user")

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=200)
    role: Optional[str] = None
    is_active: Optional[bool] = None

class UserLogin(BaseModel):
    username: str = Field(..., example="johndoe")
    password: str = Field(..., example="securepassword123")

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User

# In-memory database
users_db = {
    "1": User(
        id="1",
        email="alice@example.com",
        username="alice",
        full_name="Alice Johnson",
        role="admin",
        is_active=True
    ),
    "2": User(
        id="2",
        email="bob@example.com",
        username="bob",
        full_name="Bob Smith",
        role="user",
        is_active=True
    ),
    "3": User(
        id="3",
        email="charlie@example.com",
        username="charlie",
        full_name="Charlie Brown",
        role="user",
        is_active=True
    ),
}

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Users API",
        "version": "1.0.0",
        "description": "User management and authentication API",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "users-api"}

@app.get("/users", response_model=List[User], tags=["Users"])
async def list_users(
    role: Optional[str] = None,
    is_active: Optional[bool] = None
):
    """
    Get all users with optional filters
    
    - **role**: Filter by user role
    - **is_active**: Filter by active status
    """
    users = list(users_db.values())
    
    if role:
        users = [u for u in users if u.role == role]
    if is_active is not None:
        users = [u for u in users if u.is_active == is_active]
    
    return users

@app.get("/users/{user_id}", response_model=User, tags=["Users"])
async def get_user(user_id: str):
    """Get a specific user by ID"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]

@app.get("/users/username/{username}", response_model=User, tags=["Users"])
async def get_user_by_username(username: str):
    """Get a user by username"""
    for user in users_db.values():
        if user.username.lower() == username.lower():
            return user
    raise HTTPException(status_code=404, detail="User not found")

@app.post("/users", response_model=User, status_code=201, tags=["Users"])
async def create_user(user: UserCreate):
    """Create a new user account"""
    # Check if username or email already exists
    for existing_user in users_db.values():
        if existing_user.username == user.username:
            raise HTTPException(status_code=400, detail="Username already exists")
        if existing_user.email == user.email:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    user_dict = user.dict()
    user_dict.pop('password')  # Don't store password in plain text (demo purposes)
    new_user = User(**user_dict)
    users_db[new_user.id] = new_user
    return new_user

@app.put("/users/{user_id}", response_model=User, tags=["Users"])
async def update_user(user_id: str, user: UserUpdate):
    """Update an existing user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    existing_user = users_db[user_id]
    update_data = user.dict(exclude_unset=True)
    
    # Check for duplicate username or email
    if 'username' in update_data or 'email' in update_data:
        for uid, u in users_db.items():
            if uid != user_id:
                if 'username' in update_data and u.username == update_data['username']:
                    raise HTTPException(status_code=400, detail="Username already exists")
                if 'email' in update_data and u.email == update_data['email']:
                    raise HTTPException(status_code=400, detail="Email already exists")
    
    for field, value in update_data.items():
        setattr(existing_user, field, value)
    
    return existing_user

@app.delete("/users/{user_id}", status_code=204, tags=["Users"])
async def delete_user(user_id: str):
    """Delete a user account"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    del users_db[user_id]
    return None

@app.post("/auth/login", response_model=LoginResponse, tags=["Authentication"])
async def login(credentials: UserLogin):
    """
    Authenticate a user and return access token
    
    Note: This is a demo implementation. In production, use proper password hashing and JWT tokens.
    """
    for user in users_db.values():
        if user.username == credentials.username:
            # In a real app, verify password hash
            return LoginResponse(
                access_token=f"demo_token_{user.id}_{datetime.now().timestamp()}",
                user=user
            )
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/auth/logout", tags=["Authentication"])
async def logout():
    """Logout endpoint (demo)"""
    return {"message": "Successfully logged out"}

@app.get("/roles", response_model=List[str], tags=["Users"])
async def list_roles():
    """Get all unique user roles"""
    roles = set(u.role for u in users_db.values())
    return sorted(list(roles))

