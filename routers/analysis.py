from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from services import analysis as svc

router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.get("/goals/patterns")
def goal_patterns(
    tournament_id: Optional[int] = Query(None, description="Filtrar por torneo"),
    is_my_goal: Optional[bool] = Query(None, description="True=mis goles, False=goles del rival"),
    db: Session = Depends(get_db),
):
    """
    Distribución de patrones en los goles: tipo de jugada, zona,
    tipo de asistencia, parte del cuerpo y patrón de construcción.
    """
    return svc.analyze_goal_patterns(db, tournament_id, is_my_goal)


@router.get("/goals/timing")
def goal_timing(
    tournament_id: Optional[int] = Query(None),
    is_my_goal: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Distribución temporal de los goles por tramos de 15 minutos.
    Identifica los periodos más peligrosos del partido.
    """
    return svc.analyze_goal_timing(db, tournament_id, is_my_goal)


@router.get("/goals/zone-effectiveness")
def zone_effectiveness(
    tournament_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Combinaciones zona + tipo de asistencia más efectivas para marcar.
    """
    return svc.analyze_zone_effectiveness(db, tournament_id)


@router.get("/attacks/efficiency")
def attack_efficiency(
    tournament_id: Optional[int] = Query(None),
    is_my_attack: Optional[bool] = Query(True, description="True=ataques míos, False=ataques del rival"),
    db: Session = Depends(get_db),
):
    """
    Tasa de conversión (ataque → gol) desglosada por patrón de construcción.
    Muestra qué patrones son más letales.
    """
    return svc.analyze_attack_efficiency(db, tournament_id, is_my_attack)


@router.get("/attacks/zones")
def attack_zones(
    tournament_id: Optional[int] = Query(None),
    is_my_attack: Optional[bool] = Query(True),
    db: Session = Depends(get_db),
):
    """
    Análisis de zonas de inicio y fin de los ataques,
    acciones clave y distribución de resultados.
    """
    return svc.analyze_attack_zones(db, tournament_id, is_my_attack)


@router.get("/summary")
def tactical_summary(
    tournament_id: Optional[int] = Query(None, description="Dejar vacío para todos los torneos"),
    db: Session = Depends(get_db),
):
    """
    Resumen táctico completo con patrones ofensivos propios,
    patrones del rival a defender, y recomendaciones accionables
    para preparar el próximo partido.
    """
    return svc.generate_tactical_summary(db, tournament_id)


@router.get("/compare")
def compare_tournaments(
    tournament_ids: List[int] = Query(..., description="IDs de torneos a comparar"),
    db: Session = Depends(get_db),
):
    """
    Compara estadísticas clave entre varios torneos para
    detectar evolución y tendencias tácticas.
    """
    return svc.compare_tournaments(db, tournament_ids)
