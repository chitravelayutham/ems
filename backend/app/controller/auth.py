from fastapi import status, HTTPException, Depends, Request
from app.models.users import ActivityLogEntry,LoginRequest, LoginResponse, UserCreate, UserResponse, UserInDB
from app.repository.users import UserRepository
from app.auth.utils import hash_password, verify_password, create_access_token
from datetime import datetime, timezone
from jose import JWTError, jwt


class AuthController:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register_user(self, payload: UserCreate) -> UserResponse:
        existing_user = await self.user_repo.get_user_by_email(payload.email)
        if existing_user:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists")
        
        hashed_password = hash_password(payload.password)
       
        user = UserInDB(email=payload.email, hashed_password=hashed_password,
                                 role="user", 
                                 activity_log=[ActivityLogEntry(action="register", timestamp=datetime.now(timezone.utc))])
        user_id = await self.user_repo.create_user(user)
        
        if not user_id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists")
        
        return UserResponse(id=user_id, email=user.email, role=user.role)    
    



    async def login_user(self, payload: LoginRequest) -> LoginResponse:
        user = await self.user_repo.get_user_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
            
        await self.user_repo.append_activity_log(user.email, ActivityLogEntry(action="login", timestamp=datetime.now(timezone.utc)))
        token = create_access_token(email=user.email, role=user.role)
        return LoginResponse(access_token=token, token_type="bearer") 


    async def me(self, current_user: UserInDB) -> UserResponse:
        await self.user_repo.append_activity_log(current_user.email, ActivityLogEntry(action="me", timestamp=datetime.now(timezone.utc)))
        return UserResponse(id=current_user.id, email=current_user.email, role=current_user.role)

 