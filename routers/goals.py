from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
import models
import schemas

router = APIRouter(prefix="/goals", tags=["Goals"])


@router.post("/", response_model=schemas.GoalOut, status_code=201)
def create_goal(data: schemas.GoalCreate, db: Session = Depends(get_db)):
    match = db.query(models.Match).filter(models.Match.id == data.match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Partido no encontrado")
    goal = models.Goal(**data.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


@router.get("/", response_model=List[schemas.GoalOut])
def list_goals(
    match_id: Optional[int] = None,
    tournament_id: Optional[int] = None,
    is_my_goal: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.Goal)
    if match_id:
        query = query.filter(models.Goal.match_id == match_id)
    if tournament_id:
        query = (
            query.join(models.Match)
            .filter(models.Match.tournament_id == tournament_id)
        )
    if is_my_goal is not None:
        query = query.filter(models.Goal.is_my_goal == is_my_goal)
    return query.order_by(models.Goal.match_id, models.Goal.minute).all()


@router.get("/{goal_id}", response_model=schemas.GoalOut)
def get_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(models.Goal).filter(models.Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Gol no encontrado")
    return goal


@router.patch("/{goal_id}", response_model=schemas.GoalOut)
def update_goal(goal_id: int, data: schemas.GoalUpdate, db: Session = Depends(get_db)):
    goal = db.query(models.Goal).filter(models.Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Gol no encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(goal, field, value)
    db.commit()
    db.refresh(goal)
    return goal


@router.delete("/{goal_id}", status_code=204)
def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(models.Goal).filter(models.Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Gol no encontrado")
    db.delete(goal)
    db.commit()
