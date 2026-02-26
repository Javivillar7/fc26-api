from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
import models
import schemas

router = APIRouter(prefix="/attack-plays", tags=["Attack Plays"])


@router.post("/", response_model=schemas.AttackPlayOut, status_code=201)
def create_attack_play(data: schemas.AttackPlayCreate, db: Session = Depends(get_db)):
    match = db.query(models.Match).filter(models.Match.id == data.match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Partido no encontrado")
    play = models.AttackPlay(**data.model_dump())
    db.add(play)
    db.commit()
    db.refresh(play)
    return play


@router.get("/", response_model=List[schemas.AttackPlayOut])
def list_attack_plays(
    match_id: Optional[int] = None,
    tournament_id: Optional[int] = None,
    is_my_attack: Optional[bool] = None,
    result: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.AttackPlay)
    if match_id:
        query = query.filter(models.AttackPlay.match_id == match_id)
    if tournament_id:
        query = (
            query.join(models.Match)
            .filter(models.Match.tournament_id == tournament_id)
        )
    if is_my_attack is not None:
        query = query.filter(models.AttackPlay.is_my_attack == is_my_attack)
    if result:
        query = query.filter(models.AttackPlay.result == result)
    return query.order_by(models.AttackPlay.match_id, models.AttackPlay.minute).all()


@router.get("/{play_id}", response_model=schemas.AttackPlayOut)
def get_attack_play(play_id: int, db: Session = Depends(get_db)):
    play = db.query(models.AttackPlay).filter(models.AttackPlay.id == play_id).first()
    if not play:
        raise HTTPException(status_code=404, detail="Jugada no encontrada")
    return play


@router.patch("/{play_id}", response_model=schemas.AttackPlayOut)
def update_attack_play(play_id: int, data: schemas.AttackPlayUpdate, db: Session = Depends(get_db)):
    play = db.query(models.AttackPlay).filter(models.AttackPlay.id == play_id).first()
    if not play:
        raise HTTPException(status_code=404, detail="Jugada no encontrada")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(play, field, value)
    db.commit()
    db.refresh(play)
    return play


@router.delete("/{play_id}", status_code=204)
def delete_attack_play(play_id: int, db: Session = Depends(get_db)):
    play = db.query(models.AttackPlay).filter(models.AttackPlay.id == play_id).first()
    if not play:
        raise HTTPException(status_code=404, detail="Jugada no encontrada")
    db.delete(play)
    db.commit()
