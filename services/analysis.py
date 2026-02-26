"""
Servicio de análisis de patrones de gol y ataque para FC26.
Proporciona estadísticas accionables para la preparación táctica.
"""
from collections import Counter, defaultdict
from typing import List, Optional
from sqlalchemy.orm import Session

import models


# ─────────────────────────────────────────────────────────────────────────────
# Utilidades internas
# ─────────────────────────────────────────────────────────────────────────────

def _freq_table(items: list, top_n: int = 10) -> List[dict]:
    """Convierte una lista de valores en una tabla de frecuencias ordenada."""
    counter = Counter(item for item in items if item is not None)
    total = sum(counter.values()) or 1
    return [
        {
            "value": val,
            "count": count,
            "percentage": round(count / total * 100, 1),
        }
        for val, count in counter.most_common(top_n)
    ]


def _goal_query(db: Session, tournament_id: Optional[int], is_my_goal: Optional[bool]):
    query = db.query(models.Goal)
    if tournament_id:
        query = query.join(models.Match).filter(models.Match.tournament_id == tournament_id)
    if is_my_goal is not None:
        query = query.filter(models.Goal.is_my_goal == is_my_goal)
    return query.all()


def _attack_query(db: Session, tournament_id: Optional[int], is_my_attack: Optional[bool]):
    query = db.query(models.AttackPlay)
    if tournament_id:
        query = query.join(models.Match).filter(models.Match.tournament_id == tournament_id)
    if is_my_attack is not None:
        query = query.filter(models.AttackPlay.is_my_attack == is_my_attack)
    return query.all()


def _time_bucket(minute: int) -> str:
    if minute <= 15:
        return "0-15 min"
    elif minute <= 30:
        return "16-30 min"
    elif minute <= 45:
        return "31-45 min"
    elif minute <= 60:
        return "46-60 min"
    elif minute <= 75:
        return "61-75 min"
    elif minute <= 90:
        return "76-90 min"
    else:
        return "Prórroga"


# ─────────────────────────────────────────────────────────────────────────────
# Análisis de goles
# ─────────────────────────────────────────────────────────────────────────────

def analyze_goal_patterns(
    db: Session,
    tournament_id: Optional[int] = None,
    is_my_goal: Optional[bool] = None,
) -> dict:
    """
    Analiza los patrones más frecuentes en los goles registrados.
    Devuelve distribución por tipo de jugada, zona, asistencia, parte del cuerpo
    y patrón de construcción.
    """
    goals = _goal_query(db, tournament_id, is_my_goal)
    total = len(goals)

    if total == 0:
        return {"total_goals": 0, "message": "No hay goles registrados con los filtros indicados."}

    return {
        "total_goals": total,
        "by_play_type": _freq_table([g.play_type for g in goals]),
        "by_zone": _freq_table([g.zone for g in goals]),
        "by_assist_type": _freq_table([g.assist_type for g in goals]),
        "by_body_part": _freq_table([g.body_part for g in goals]),
        "by_build_up_pattern": _freq_table([g.build_up_pattern for g in goals]),
    }


def analyze_goal_timing(
    db: Session,
    tournament_id: Optional[int] = None,
    is_my_goal: Optional[bool] = None,
) -> dict:
    """
    Analiza en qué tramos del partido se marcan más goles.
    Útil para detectar periodos de vulnerabilidad o fortaleza.
    """
    goals = _goal_query(db, tournament_id, is_my_goal)
    total = len(goals)

    if total == 0:
        return {"total_goals": 0, "message": "No hay goles registrados."}

    buckets = Counter(_time_bucket(g.minute) for g in goals)
    total_b = sum(buckets.values()) or 1

    timing_data = [
        {
            "period": period,
            "count": buckets.get(period, 0),
            "percentage": round(buckets.get(period, 0) / total_b * 100, 1),
        }
        for period in ["0-15 min", "16-30 min", "31-45 min", "46-60 min", "61-75 min", "76-90 min", "Prórroga"]
    ]

    peak_period = max(timing_data, key=lambda x: x["count"])

    return {
        "total_goals": total,
        "timing_distribution": timing_data,
        "peak_period": peak_period,
    }


def analyze_zone_effectiveness(
    db: Session,
    tournament_id: Optional[int] = None,
) -> dict:
    """
    Cruza zonas de finalización con el tipo de asistencia para encontrar
    las combinaciones zona + asistencia más letales.
    """
    goals = _goal_query(db, tournament_id, True)   # solo mis goles

    if not goals:
        return {"message": "Sin datos de goles propios suficientes."}

    combo_counter: Counter = Counter()
    for g in goals:
        key = f"{g.zone} + {g.assist_type or 'sin asistencia'}"
        combo_counter[key] += 1

    total = len(goals)
    combos = [
        {"combination": k, "count": v, "percentage": round(v / total * 100, 1)}
        for k, v in combo_counter.most_common(10)
    ]

    return {
        "total_goals_analyzed": total,
        "most_effective_combinations": combos,
        "insight": (
            f"Tu combinación más efectiva es '{combos[0]['combination']}' "
            f"con {combos[0]['count']} goles ({combos[0]['percentage']}%)."
            if combos else "Insuficientes datos."
        ),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Análisis de jugadas de ataque
# ─────────────────────────────────────────────────────────────────────────────

def analyze_attack_efficiency(
    db: Session,
    tournament_id: Optional[int] = None,
    is_my_attack: Optional[bool] = True,
) -> dict:
    """
    Calcula la tasa de conversión de ataques a goles por patrón de construcción.
    Identifica qué patrones son más efectivos.
    """
    attacks = _attack_query(db, tournament_id, is_my_attack)
    total_attacks = len(attacks)

    if total_attacks == 0:
        return {"total_attacks": 0, "message": "No hay jugadas de ataque registradas."}

    # Agrupa ataques por patrón → resultados
    pattern_results: dict = defaultdict(lambda: defaultdict(int))
    for a in attacks:
        pattern_results[a.build_up_pattern][a.result] += 1

    efficiency_table = []
    for pattern, results in pattern_results.items():
        total_p = sum(results.values())
        goals = results.get("goal", 0)
        shots_on = results.get("shot_on_target", 0)
        conversion_rate = round(goals / total_p * 100, 1) if total_p else 0
        danger_rate = round((goals + shots_on) / total_p * 100, 1) if total_p else 0

        efficiency_table.append({
            "pattern": pattern,
            "total_plays": total_p,
            "goals": goals,
            "shots_on_target": shots_on,
            "conversion_rate_pct": conversion_rate,
            "danger_rate_pct": danger_rate,
        })

    efficiency_table.sort(key=lambda x: x["conversion_rate_pct"], reverse=True)

    best = efficiency_table[0] if efficiency_table else None

    return {
        "total_attacks": total_attacks,
        "by_pattern": efficiency_table,
        "best_pattern": best,
        "insight": (
            f"El patrón '{best['pattern']}' es el más efectivo con "
            f"{best['conversion_rate_pct']}% de conversión a gol."
            if best else "Insuficientes datos."
        ),
    }


def analyze_attack_zones(
    db: Session,
    tournament_id: Optional[int] = None,
    is_my_attack: Optional[bool] = True,
) -> dict:
    """
    Analiza desde qué zonas se inician y terminan los ataques,
    y cuáles terminan en gol o disparo.
    """
    attacks = _attack_query(db, tournament_id, is_my_attack)

    if not attacks:
        return {"message": "Sin datos de jugadas de ataque."}

    dangerous_attacks = [a for a in attacks if a.result in ("goal", "shot_on_target")]

    return {
        "total_attacks": len(attacks),
        "total_dangerous": len(dangerous_attacks),
        "starting_zone_distribution": _freq_table([a.starting_zone for a in attacks]),
        "ending_zone_distribution": _freq_table([a.ending_zone for a in attacks]),
        "key_action_distribution": _freq_table([a.key_action for a in attacks]),
        "result_distribution": _freq_table([a.result for a in attacks]),
        "dangerous_attacks_by_starting_zone": _freq_table([a.starting_zone for a in dangerous_attacks]),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Resumen completo y recomendaciones
# ─────────────────────────────────────────────────────────────────────────────

def generate_tactical_summary(
    db: Session,
    tournament_id: Optional[int] = None,
) -> dict:
    """
    Genera un resumen táctico completo con los patrones más importantes
    y recomendaciones para preparar el próximo partido.
    """
    my_goals = _goal_query(db, tournament_id, True)
    rival_goals = _goal_query(db, tournament_id, False)
    my_attacks = _attack_query(db, tournament_id, True)

    total_my_goals = len(my_goals)
    total_rival_goals = len(rival_goals)
    total_my_attacks = len(my_attacks)

    # --- Mis patrones ofensivos más frecuentes ---
    top_play_type = _freq_table([g.play_type for g in my_goals], top_n=3)
    top_zone = _freq_table([g.zone for g in my_goals], top_n=3)
    top_assist = _freq_table([g.assist_type for g in my_goals], top_n=3)
    top_body_part = _freq_table([g.body_part for g in my_goals], top_n=3)
    top_build_up = _freq_table([g.build_up_pattern for g in my_goals], top_n=3)

    # --- Patrones del rival ---
    rival_play_type = _freq_table([g.play_type for g in rival_goals], top_n=3)
    rival_zone = _freq_table([g.zone for g in rival_goals], top_n=3)
    rival_build_up = _freq_table([g.build_up_pattern for g in rival_goals], top_n=3)

    # --- Eficiencia de ataque ---
    attack_results = Counter(a.result for a in my_attacks)
    total_a = sum(attack_results.values()) or 1
    conversion = round(attack_results.get("goal", 0) / total_a * 100, 1)

    # --- Tiempos peligrosos ---
    my_peak = Counter(_time_bucket(g.minute) for g in my_goals).most_common(1)
    rival_peak = Counter(_time_bucket(g.minute) for g in rival_goals).most_common(1)

    # --- Generar recomendaciones automáticas ---
    recommendations = []

    if top_play_type:
        recommendations.append(
            f"OFENSIVO: Potencia '{top_play_type[0]['value']}' — es el origen del "
            f"{top_play_type[0]['percentage']}% de tus goles."
        )
    if top_zone:
        recommendations.append(
            f"OFENSIVO: Busca posiciones en '{top_zone[0]['value']}' — "
            f"es tu zona de finalización más efectiva."
        )
    if top_assist:
        recommendations.append(
            f"OFENSIVO: Prioriza '{top_assist[0]['value']}' como tipo de asistencia "
            f"({top_assist[0]['percentage']}% de tus goles)."
        )
    if rival_zone:
        recommendations.append(
            f"DEFENSIVO: Refuerza la cobertura en '{rival_zone[0]['value']}' — "
            f"el rival marca el {rival_zone[0]['percentage']}% desde ahí."
        )
    if rival_play_type:
        recommendations.append(
            f"DEFENSIVO: Anticipa '{rival_play_type[0]['value']}' — "
            f"el rival la usa en el {rival_play_type[0]['percentage']}% de sus goles."
        )
    if rival_peak:
        recommendations.append(
            f"DEFENSIVO: Máxima concentración en '{rival_peak[0][0]}' — "
            f"franja donde el rival anota más."
        )
    if top_build_up:
        recommendations.append(
            f"TÁCTICA: Trabaja la construcción mediante '{top_build_up[0]['value']}' "
            f"en entrenamiento — es tu patrón más productivo."
        )

    return {
        "overview": {
            "my_goals": total_my_goals,
            "rival_goals": total_rival_goals,
            "my_total_attacks": total_my_attacks,
            "my_attack_conversion_pct": conversion,
        },
        "my_offensive_patterns": {
            "top_play_types": top_play_type,
            "top_zones": top_zone,
            "top_assist_types": top_assist,
            "top_body_parts": top_body_part,
            "top_build_up_patterns": top_build_up,
            "peak_scoring_period": my_peak[0][0] if my_peak else None,
        },
        "rival_patterns_to_defend": {
            "top_play_types": rival_play_type,
            "top_zones": rival_zone,
            "top_build_up_patterns": rival_build_up,
            "peak_scoring_period": rival_peak[0][0] if rival_peak else None,
        },
        "recommendations": recommendations,
    }


def compare_tournaments(db: Session, tournament_ids: List[int]) -> dict:
    """
    Compara estadísticas clave entre varios torneos para detectar evolución táctica.
    """
    results = {}
    for tid in tournament_ids:
        tournament = db.query(models.Tournament).filter(models.Tournament.id == tid).first()
        if not tournament:
            continue

        my_goals = _goal_query(db, tid, True)
        rival_goals = _goal_query(db, tid, False)
        my_attacks = _attack_query(db, tid, True)

        attack_results = Counter(a.result for a in my_attacks)
        total_a = sum(attack_results.values()) or 1

        results[tid] = {
            "tournament_name": tournament.name,
            "my_goals": len(my_goals),
            "rival_goals": len(rival_goals),
            "my_attacks": len(my_attacks),
            "conversion_pct": round(attack_results.get("goal", 0) / total_a * 100, 1),
            "top_play_type": (Counter(g.play_type for g in my_goals).most_common(1) or [(None, 0)])[0][0],
            "top_zone": (Counter(g.zone for g in my_goals).most_common(1) or [(None, 0)])[0][0],
        }

    return {"comparison": results}
