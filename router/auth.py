from fastapi import FastAPI, APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from table import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from database import SessionLocal
from typing import Annotated, Optional
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer # login er builtin form and token decoder er jonno Bearer
from jose import jwt, JWTError
from datetime import timedelta, datetime, timezone

# app = FastAPI()
router = APIRouter()

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated = 'auto')

OAuth2_bearer = OAuth2PasswordBearer(tokenUrl = 'login')

SECRET_KEY = 'b03e7c2b51f7ff619af33d6dc572dc6479e271ba9476c432b9e4671514db56ba' # python diye generate kora openssl er maddhome
ALGORITHM = 'HS256'  # ey secret_key  and  algorithm er maddhome user ke token dibo


class CreateUsers(BaseModel):  ## data validation er jonno eta kora hoise
    # int : str
    email : str
    username : str
    firstname : str
    lastname : str
    password : str
    # is_active : bool
    role : str
    phone_number : str

class UserUpdate(BaseModel): # ey class ta na nile single kono key er value change kora posible hobe na
    email : Optional[str] = Field(default = None) # opntional dewar fole shob golo bar bar update kora lagbe na
    username : Optional[str] = Field(default = None, max_length = 100)
    firstname : Optional[str]  = Field(default = None, gt = 0, lt = 100)
    lastname : Optional[str] = Field(default = None)
    phone_number : Optional[str] = Field(default = None)


class UpdatePassword(BaseModel):
    current_password : str
    new_password : str




def authenticate_user(username, password, db):
    user = db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False
    elif bcrypt_context.verify(password, user.hash_password):
        # return True
        return user
    return False



# ekhane get_db fun call kore database open kora hoy
def get_bd():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_bd)]



# @router.get('/auth')
# def authentication():
#     return {'user' : 'authenticated'}



@router.post('/createuser')
def create_user(db : db_dependency, new_user : CreateUsers):

    # user_model = Users(**new_user.model_dump()) ---> # ----->  new_user ke model_dump kore dictionary banalam. kinto ekhane dump kore rakha jabe na karon eta rivet property tai ekhane manual vhabe ekta ekta kore kora database e dewa lagbe. r password hashing kore then add kora lagbe

    user_model = Users(
        email = new_user.email,
        username = new_user.username,
        firstname = new_user.firstname,
        lastname = new_user.lastname,
        hash_password = bcrypt_context.hash(new_user.password), # evabe amra password hash kore nite pari ete kew r password dekhte pabe na plus kew ey hash_password ke d-hash o korte parbe na | eta onk jotil hash algorithm
        is_active = True,
        role = new_user.role,
        phone_number = new_user.phone_number
    )
    db.add(user_model) # ey 2 ta line er maddhome database e data add kora hoy
    db.commit()
    return JSONResponse(status_code = 201, content = {'massage' : 'User created successfully'})
    # return user_model



## create user token function
def create_access_token(username:str, user_id: int, role: str, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta

    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


### decode function
def get_current_user(token: Annotated[str, Depends(OAuth2_bearer)]):
    try: # try dewar karone code theke jabe na majh pothe jdi token na pay. try ashele try kore dekhbe pele vhalo na pele error raise kore dibe

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]) # decode built in function
        username: str = payload.get('sub') # username ber kore niye ashe sub theke
        user_id: int = payload.get('id')   # user_id ber kore niye ashe id theke
        role : str = payload.get('role')

        if username is None or user_id is None:
            raise HTTPException(status_code = 404, detail = "To do not found")
        return {'username' : username, 'id': user_id, 'role': role}
    except:
        raise HTTPException(status_code = 404, detail = "To do not found")



user_dependency = Annotated[dict, Depends(get_current_user)] 



## user login function
@router.post('/login')
def login_user(db:db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code = 401, detail = "Authentication Failed")
    
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=30))
    # return token
    return {'access_token':token, 'token_type': 'bearer'}



# edit profile
@router.put('/edituser')
def update_user(db:db_dependency, user: user_dependency, user_update : UserUpdate):
    if user is None:
        raise HTTPException(status_code = 401, detail = "Authentication Failed")
    
    user = db.query(Users).filter(Users.id == user.get('id')).first()

    update_data = user_update.model_dump(exclude_unset = True)

    for key, val in update_data.items():
        setattr(user, key, val)

    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'User updated successfully'})





# update password
@router.put('/passwordchange')
def update_password(db:db_dependency, user: user_dependency, password_update : UpdatePassword):
    if user is None:
        raise HTTPException(status_code = 401, detail = "Authentication Failed")
    
    user = db.query(Users).filter(Users.id == user.get('id')).first()

    if not bcrypt_context.verify(password_update.current_password, user.hash_password): # ey built in function milaiya dekhe je ages password er sathe mile kina
        raise HTTPException(status_code = 401, detail = "Wrong Password")

    user.hash_password = bcrypt_context.hash(password_update.new_password)

    db.add(user)
    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'Password updated successfully'})