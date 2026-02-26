from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

# ─────────────────────────────────────────
# Tournament
# ─────────────────────────────────────────

TournamentType = Literal["online", "lan", "league", "cup", "friendly"]
Platform = Literal["PS5", "Xbox", "PC", "mobile"]


class TournamentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    type: TournamentType
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    platform: Optional[Platform] = None
    notes: Optional[str] = None


class TournamentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    type: Optional[TournamentType] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    platform: Optional[Platform] = None
    notes: Optional[str] = None


class TournamentOut(TournamentCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Match
# ─────────────────────────────────────────

Formation = Literal["4-3-3", "4-4-2", "4-2-3-1", "4-1-4-1", "3-5-2", "3-4-3", "5-3-2", "5-4-1", "4-5-1"]
MatchResult = Literal["win", "loss", "draw"]
MatchType = Literal["group", "knockout", "quarterfinal", "semifinal", "final", "friendly", "league"]


class MatchCreate(BaseModel):
    tournament_id: int
    opponent: str = Field(..., min_length=1, max_length=200)
    match_date: Optional[str] = None
    my_goals_count: int = Field(0, ge=0)
    opponent_goals_count: int = Field(0, ge=0)
    my_formation: Optional[Formation] = None
    opponent_formation: Optional[Formation] = None
    match_type: Optional[MatchType] = None
    result: Optional[MatchResult] = None
    possession_pct: Optional[float] = Field(None, ge=0, le=100)
    shots_on_target: int = Field(0, ge=0)
    shots_total: int = Field(0, ge=0)
    notes: Optional[str] = None


class MatchUpdate(BaseModel):
    opponent: Optional[str] = Field(None, min_length=1, max_length=200)
    match_date: Optional[str] = None
    my_goals_count: Optional[int] = Field(None, ge=0)
    opponent_goals_count: Optional[int] = Field(None, ge=0)
    my_formation: Optional[Formation] = None
    opponent_formation: Optional[Formation] = None
    match_type: Optional[MatchType] = None
    result: Optional[MatchResult] = None
    possession_pct: Optional[float] = Field(None, ge=0, le=100)
    shots_on_target: Optional[int] = Field(None, ge=0)
    shots_total: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = None


class MatchOut(MatchCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Goal
# ─────────────────────────────────────────

PlayType = Literal[
    "open_play", "counter_attack", "set_piece_corner",
    "set_piece_free_kick", "penalty", "own_goal"
]

GoalZone = Literal[
    "six_yard_box", "penalty_spot", "center_box",
    "left_box", "right_box", "long_range", "left_wing", "right_wing"
]

AssistType = Literal[
    "cross", "through_ball", "ground_pass", "header_pass",
    "individual_skill", "set_piece_delivery", "rebound", "none"
]

BodyPart = Literal["right_foot", "left_foot", "header", "other"]

BuildUpPattern = Literal[
    "combination_play", "direct_play", "wing_play", "central_play",
    "long_ball", "individual_skill", "quick_transition"
]


class GoalCreate(BaseModel):
    match_id: int
    minute: int = Field(..., ge=1, le=120)
    extra_time: bool = False
    is_my_goal: bool
    scorer_name: Optional[str] = Field(None, max_length=100)
    play_type: PlayType
    zone: GoalZone
    assist_type: Optional[AssistType] = None
    body_part: Optional[BodyPart] = None
    build_up_pattern: Optional[BuildUpPattern] = None
    passes_before_goal: Optional[int] = Field(None, ge=0)
    description: Optional[str] = None


class GoalUpdate(BaseModel):
    minute: Optional[int] = Field(None, ge=1, le=120)
    extra_time: Optional[bool] = None
    is_my_goal: Optional[bool] = None
    scorer_name: Optional[str] = Field(None, max_length=100)
    play_type: Optional[PlayType] = None
    zone: Optional[GoalZone] = None
    assist_type: Optional[AssistType] = None
    body_part: Optional[BodyPart] = None
    build_up_pattern: Optional[BuildUpPattern] = None
    passes_before_goal: Optional[int] = Field(None, ge=0)
    description: Optional[str] = None


class GoalOut(GoalCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# AttackPlay
# ─────────────────────────────────────────

StartingZone = Literal[
    "own_half", "midfield", "final_third",
    "left_channel", "right_channel", "center_channel"
]

EndingZone = Literal[
    "six_yard_box", "penalty_spot", "center_box",
    "left_box", "right_box", "long_range", "outside_box"
]

AttackBuildUpPattern = Literal[
    "combination_play", "direct_play", "wing_play", "central_play",
    "long_ball", "individual_skill", "quick_transition", "set_piece"
]

KeyAction = Literal[
    "dribble", "through_pass", "cross", "shot", "header",
    "one_two", "overlap", "switch_of_play"
]

AttackResult = Literal[
    "goal", "shot_on_target", "shot_off_target",
    "chance_created", "blocked", "lost_possession"
]


class AttackPlayCreate(BaseModel):
    match_id: int
    minute: int = Field(..., ge=1, le=120)
    starting_zone: Optional[StartingZone] = None
    ending_zone: Optional[EndingZone] = None
    build_up_pattern: AttackBuildUpPattern
    key_action: Optional[KeyAction] = None
    result: AttackResult
    passes_in_sequence: Optional[int] = Field(None, ge=0)
    is_my_attack: bool = True
    description: Optional[str] = None


class AttackPlayUpdate(BaseModel):
    minute: Optional[int] = Field(None, ge=1, le=120)
    starting_zone: Optional[StartingZone] = None
    ending_zone: Optional[EndingZone] = None
    build_up_pattern: Optional[AttackBuildUpPattern] = None
    key_action: Optional[KeyAction] = None
    result: Optional[AttackResult] = None
    passes_in_sequence: Optional[int] = Field(None, ge=0)
    is_my_attack: Optional[bool] = None
    description: Optional[str] = None


class AttackPlayOut(AttackPlayCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
