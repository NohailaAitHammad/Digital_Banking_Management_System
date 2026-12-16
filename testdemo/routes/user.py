from fastapi import FastAPI,APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
import testdemo.models as models
import testdemo.schemas as schemas
from testdemo.database import SessionLocal,engine, Base
router = APIRouter()



def get_db():
      db = SessionLocal()
      try:
            yield db
      except Exception:
            db.rollback()
      else:
            db.commit()
      finally:
            db.close()

@router.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db : Session = Depends(get_db)):

      db_user = models.User(**user.dict())
      db.add(db_user)
      db.commit()
      db.refresh(db_user)
      return db_user

@router.get("/users/", response_model=List[schemas.User])
def read_user(skip : int = 0, limit : int=100, db : Session = Depends(get_db)):

      return db.query(models.User).offset(skip).limit(limit=limit).all()

@router.get("/users/{user_id}", response_model=schemas.User)
def read_user(user_id : int, db : Session = Depends(get_db)):

      user = db.query(models.User).filter(models.User.id == user_id).first()

      if not user : 
            raise HTTPException(status_code=404, detail="User not found")
      return user

@router.put("/users/{user_id}", response_model=schemas.User)
def update_user(user_id : int, user : schemas.UserBase, db : Session = Depends(get_db)):

      db_user = db.query(models.User).filter(models.User.id == user_id).first()

      if not db_user:
            raise HTTPException(status_code=404, detail="User not found")

      for key, value in user.dict().items():
            setattr(db_user, key, value)
      db.commit()
      db.refresh(db_user)
      return db_user

@router.delete("/users/{user_id}", response_model=schemas.User)
def delete_user(user_id : int, db : Session = Depends(get_db)):
      user = db.query(models.User).filter(models.User.id == user_id).first()

      if not user : 
            raise HTTPException(status_code=404, detail="User not found")

      db.delete(user)
      db.commit()
      return user

