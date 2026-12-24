from fastapi import FastAPI, APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from table import Users
from fastapi.responses import JSONResponse
from database import SessionLocal
from typing import Annotated
from router.auth import get_current_user
from table import Todos


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)] 



# All read method
@router.get('/admin/todo') # je kono todo dekhte parbe  proiojon hole
def read_all(user: user_dependency, db : db_dependency):

    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code = 401, detail = "Failed Authentication")
    
    return db.query(Todos).all() # admin shob dekhte pabe




# Delete Method
@router.delete('/admin/delete/{todo_id}') # je kono todo delete korte parbe  proiojon hole
def delete_todos_by_admin(user: user_dependency, db : db_dependency, todo_id : int):

    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code = 401, detail = "Failed Authentication")
    
    todo = db.query(Todos).filter(Todos.id == todo_id).first() # admin je karo todo delete korte parbe

    if todo is None or user.get('role') != 'admin':
        raise HTTPException(status_code = 401, detail = "To do not found")
    
    db.query(Todos).filter(Todos.id == todo_id).delete() # owner id proiojon nei 

    db.commit() # database e save kora
    return JSONResponse(status_code = 200, content = {'massage' : 'To do deleted successfully'})