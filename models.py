from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Tournament(Base):
    __tablename__ = "tournaments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    type = Column(String(50), nullable=False)  # online, lan, league, cup
    start_date = Column(String(20))
    end_date = Column(String(20))
    platform = Column(String(50))  # PS5, Xbox, PC
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    matches = relationship("Match", back_populates="tournament", cascade="all, delete-orphan")


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"), nullable=False)
    opponent = Column(String(200), nullable=False)
    match_date = Column(String(20))
    my_goals_count = Column(Integer, default=0)
    opponent_goals_count = Column(Integer, default=0)
    my_formation = Column(String(20))          # e.g. "4-3-3", "4-4-2"
    opponent_formation = Column(String(20))
    match_type = Column(String(50))            # group, knockout, final, friendly
    result = Column(String(10))                # win, loss, draw
    possession_pct = Column(Float)             # mi posesion %
    shots_on_target = Column(Integer, default=0)
    shots_total = Column(Integer, default=0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    tournament = relationship("Tournament", back_populates="matches")
    goals = relationship("Goal", back_populates="match", cascade="all, delete-orphan")
    attack_plays = relationship("AttackPlay", back_populates="match", cascade="all, delete-orphan")


class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)

    # Tiempo
    minute = Column(Integer, nullable=False)       # 1-120
    extra_time = Column(Boolean, default=False)    # ¿gol en tiempo extra?

    # Quién marcó
    is_my_goal = Column(Boolean, nullable=False)   # True = yo marqué, False = rival marcó
    scorer_name = Column(String(100))              # nombre del jugador (si se quiere registrar)

    # Cómo se originó el ataque
    play_type = Column(String(50), nullable=False)
    # open_play | counter_attack | set_piece_corner | set_piece_free_kick | penalty | own_goal

    # Zona desde donde se marcó (representación del campo)
    zone = Column(String(50), nullable=False)
    # six_yard_box | penalty_spot | center_box | left_box | right_box | long_range | left_wing | right_wing

    # Cómo llegó el balón al goleador
    assist_type = Column(String(50))
    # cross | through_ball | ground_pass | header_pass | individual_skill | set_piece_delivery | rebound | none

    # Con qué parte del cuerpo
    body_part = Column(String(20))
    # right_foot | left_foot | header | other

    # Patrón de construcción de la jugada
    build_up_pattern = Column(String(50))
    # combination_play | direct_play | wing_play | central_play | long_ball | individual_skill | quick_transition

    # Número de pases antes del gol (aproximado)
    passes_before_goal = Column(Integer)

    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    match = relationship("Match", back_populates="goals")


class AttackPlay(Base):
    __tablename__ = "attack_plays"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)

    minute = Column(Integer, nullable=False)

    # Zona de inicio y fin del ataque
    starting_zone = Column(String(50))
    # own_half | midfield | final_third | left_channel | right_channel | center_channel

    ending_zone = Column(String(50))
    # six_yard_box | penalty_spot | center_box | left_box | right_box | long_range | outside_box

    # Patrón de construcción
    build_up_pattern = Column(String(50), nullable=False)
    # combination_play | direct_play | wing_play | central_play | long_ball | individual_skill | quick_transition | set_piece

    # Acción clave que generó el peligro
    key_action = Column(String(50))
    # dribble | through_pass | cross | shot | header | one_two | overlap | switch_of_play

    # Resultado del ataque
    result = Column(String(50), nullable=False)
    # goal | shot_on_target | shot_off_target | chance_created | blocked | lost_possession

    passes_in_sequence = Column(Integer)
    is_my_attack = Column(Boolean, default=True)  # True = ataque mío, False = ataque rival

    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    match = relationship("Match", back_populates="attack_plays")
