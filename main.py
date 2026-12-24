from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
import table
from table import Todos, Users
from database import engine, SessionLocal
from typing import Annotated, Optional
from fastapi.responses import JSONResponse
from router import auth, admin
from router.auth import get_current_user


app = FastAPI()


# pydantic class also validate korar jonno
class Todo(BaseModel):
    id : int 
    title : str 
    description : str = Field(max_length = 100)
    priority : int = Field(gt = 0, lt = 6)
    completed : bool 


class TodoUpdate(BaseModel): # ey class ta na nile single kono key er value change kor aposible hobe na
    title : Optional[str] = Field(default = None)
    description : Optional[str] = Field(default = None, max_length = 100)
    priority : Optional[int]  = Field(default = None, gt = 0, lt = 6)
    completed : Optional[bool] = Field(default = None)


####
# Create database table
table.Base.metadata.create_all(bind = engine) # er maddhome database ey file er sathe connect hoise
app.include_router(auth.router) # auth connected with main successfully
app.include_router(admin.router)



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



db_dependency = Annotated[Session, Depends(get_db)]

user_dependency = Annotated[dict, Depends(get_current_user)] # depends oi function k call kore user ke niye asbe. r shei user dictionary formate a ashbe






# All read method
@app.get('/')
def read_todos(user: user_dependency, db : db_dependency):
    # return db.query(Todos).all()
    if user is None:
        raise HTTPException(status_code = 401, detail = "Failed Authentication")

    return db.query(Todos).filter(Todos.owner_id == user.get('id')).all()





# Specifically read
@app.get('/todo/{todo_id}')
def read_specific_todos(user: user_dependency, db : db_dependency , todo_id : int):
    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")
    
    specific_todo = db.query(Todos).filter(Todos.owner_id == user.get('id')).filter(Todos.id == todo_id).first() # ekhane database er opor query kortasi todos table er opor...|  fist er filter jey user login ache tar opor chole oi user er shokol todos ber kore anbe r 2nd filter shey shokol todos theke specific id onojaie todos ber korbe

    if specific_todo is not None:
        return specific_todo
    else:
        raise HTTPException(status_code = 404, detail = "To do not found")
    




# post or crate Method
@app.post('/create/')
def create_todos(user: user_dependency, db : db_dependency, new_todo : Todo): # user dependency toiri korate moloto create browser e ekta lock er toiri hobe 

    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")

    todo_model = Todos(**new_todo.model_dump(), owner_id = user.get('id')) # double star(**) diye dict ke unpacked kora hoy 'key value pair' akare
    db.add(todo_model)
    db.commit()

    return JSONResponse(status_code = 201, content = {'massage' : 'To do created successfully'})





# Update Method
@app.put('/edit/{todo_id}')
def update_todos(user: user_dependency, db:db_dependency, todo_id : int, update_todo: TodoUpdate):
                 # login thakar jonno user_dependency add kora hoy

    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication") # user jdi login na thake then error ashbe
    

    # todo = db.query(Todos).filter(Todos.id == todo_id).first()
    todo = db.query(Todos).filter(Todos.owner_id == user.get('id')).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code = 404, detail = "To do not found")
    update_data = update_todo.model_dump(exclude_unset = True)

    for key, value in update_data.items():
        setattr(todo, key, value)
    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'To do updated successfully'})





# Delete Method
@app.delete('/delete/{todo_id}')
def delete_todos(user: user_dependency, db : db_dependency, todo_id : int):
    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")
    
    todo = db.query(Todos).filter(Todos.owner_id == user.get('id')).filter(Todos.id == todo_id).first()

    if todo is None:
        raise HTTPException(status_code = 404, detail = "To do not found")
    
    db.query(Todos).filter(Todos.owner_id == user.get('id')).filter(Todos.id == todo_id).delete()

    db.commit() # database e save kora
    return JSONResponse(status_code = 200, content = {'massage' : 'To do deleted successfully'})



# view profile
@app.get('/user')
def get_user( user: user_dependency, db: db_dependency): # jey user login ache shey user k dekhate user_dependency use kora hoy
    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")
    user_info = db.query(Users).filter(Users.id == user.get('id')).first()
    return user_info

## Users holo table er name r --> user.get('id') eta jey user login ache shey user er information
## fist() eta likhle 1st e jey value ta pade shetai dekhabe r filter korbe na but all() dile value pawar porew filter korte thake