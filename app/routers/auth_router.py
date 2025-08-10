from fastapi import APIRouter, HTTPException, Depends
from ..database import SessionLocal, engine, get_db
from ..schemas import SignUpSchema, LoginSchema
from ..models import User
from ..utils import hash, verify
from fastapi_jwt_auth import AuthJWT
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session


auth_router = APIRouter(
    prefix="/auth",
    tags=["auth"]
    )


@auth_router.get("/", summary="Get authentication status")
async def login():
    """
        ## Just an authentication route
    """
    return {"message": "Login endpoint"}
 

@auth_router.post("/register",
                summary="Register a new user",
                response_model=SignUpSchema,
                status_code=201
                )
async def register(user: SignUpSchema, db: Session = Depends(get_db)):
    """
        ## Register
        User inputs username, email, password(it hashes)
        For superuser there is a value
    """

    db_email=db.query(User).filter(User.email == user.email).first()

    if db_email:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    db_username=db.query(User).filter(User.username == user.username).first()
    
    if db_username:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    new_user = User(
        username=user.username,
        email=user.email,
        password=hash(user.password),
        is_active=user.is_active,
        is_superuser=user.is_superuser
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


#login route

@auth_router.post('/login',summary="User login", status_code=200)
async def login(user: LoginSchema, Authorize: AuthJWT=Depends(), db: Session = Depends(get_db)):
    """
        ## Logging in
        Using a JWT
    """

    db_user = db.query(User).filter(User.username==user.username).first()

    if not db_user or not verify(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    access_token = Authorize.create_access_token(subject=db_user.username)
    refresh_token = Authorize.create_refresh_token(subject=db_user.username)
    #Authorize.set_access_cookies(access_token)

    response={
        "access_token": access_token,
        "refresh_token": refresh_token,
    }

    return jsonable_encoder(response)
    
#logout route

@auth_router.post('/logout', summary="User logout")
async def logout(Authorize: AuthJWT=Depends()): 
    """
        ## Logging out
        Your token expires
    """
    try:
        Authorize.jwt_required()
        Authorize.unset_jwt_cookies()
        return {"message": "Successfully logged out"}
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")
    
#refresh token route

@auth_router.post('/refresh', summary="Refresh access token")
async def refresh(Authorize: AuthJWT=Depends()):
    """
        ## Refreshing token
        You can be logged in for much longer time 
    """
    try:
        Authorize.jwt_refresh_token_required()
        current_user = Authorize.get_jwt_subject()
        access_token = Authorize.create_access_token(subject=current_user)
        return jsonable_encoder({"access_token": access_token})
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    