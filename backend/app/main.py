from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app import models, schemas, crud, auth, websocket
from app.database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API", version="1.0.0")
security = HTTPBearer()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket manager
manager = websocket.ConnectionManager()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    return auth.get_current_user(credentials.credentials, db)

# Authentication routes
@app.post("/auth/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.post("/auth/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = auth.authenticate_user(db, user.email, user.password)
    if not db_user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    access_token = auth.create_access_token(data={"sub": db_user.email})
    return {"access_token": access_token, "token_type": "bearer", "user": db_user}

# Project routes
@app.get("/projects/", response_model=List[schemas.ProjectResponse])
def read_projects(skip: int = 0, limit: int = 100, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    projects = crud.get_user_projects(db, user_id=current_user.id, skip=skip, limit=limit)
    return projects

@app.post("/projects/", response_model=schemas.ProjectResponse)
def create_project(project: schemas.ProjectCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_project(db=db, project=project, user_id=current_user.id)

@app.get("/projects/{project_id}", response_model=schemas.ProjectResponse)
def read_project(project_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id=project_id, user_id=current_user.id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

# Task routes
@app.get("/projects/{project_id}/tasks", response_model=List[schemas.TaskResponse])
def read_project_tasks(project_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id=project_id, user_id=current_user.id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return crud.get_project_tasks(db, project_id=project_id)

@app.post("/projects/{project_id}/tasks", response_model=schemas.TaskResponse)
async def create_task(project_id: int, task: schemas.TaskCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id=project_id, user_id=current_user.id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    
    new_task = crud.create_task(db=db, task=task, project_id=project_id)
    
    # Broadcast task creation to all connected clients
    await manager.broadcast({
        "type": "task_created",
        "project_id": project_id,
        "task": {
            "id": new_task.id,
            "title": new_task.title,
            "description": new_task.description,
            "status": new_task.status,
            "priority": new_task.priority,
            "assigned_to": new_task.assigned_to,
            "project_id": new_task.project_id
        }
    })
    
    return new_task

@app.put("/tasks/{task_id}", response_model=schemas.TaskResponse)
async def update_task(task_id: int, task_update: schemas.TaskUpdate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id=task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Check if user owns the project
    project = crud.get_project(db, project_id=task.project_id, user_id=current_user.id)
    if project is None:
        raise HTTPException(status_code=403, detail="Not authorized to update this task")
    
    updated_task = crud.update_task(db=db, task_id=task_id, task_update=task_update)
    
    # Broadcast task update to all connected clients
    await manager.broadcast({
        "type": "task_updated",
        "project_id": task.project_id,
        "task": {
            "id": updated_task.id,
            "title": updated_task.title,
            "description": updated_task.description,
            "status": updated_task.status,
            "priority": updated_task.priority,
            "assigned_to": updated_task.assigned_to,
            "project_id": updated_task.project_id
        }
    })
    
    return updated_task

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id=task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Check if user owns the project
    project = crud.get_project(db, project_id=task.project_id, user_id=current_user.id)
    if project is None:
        raise HTTPException(status_code=403, detail="Not authorized to delete this task")
    
    crud.delete_task(db=db, task_id=task_id)
    
    # Broadcast task deletion to all connected clients
    await manager.broadcast({
        "type": "task_deleted",
        "project_id": task.project_id,
        "task_id": task_id
    })
    
    return {"message": "Task deleted successfully"}

# WebSocket endpoint
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            # Echo message back to all connected clients
            await manager.broadcast(message)
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

@app.get("/")
def read_root():
    return {"message": "TaskFlow API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)