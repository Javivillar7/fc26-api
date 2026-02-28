from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from database import engine
import models
from routers import tournaments, matches, goals, attack_plays, analysis

# Crear tablas en la base de datos al arrancar
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FC26 Esports Analysis API",
    description=(
        "Herramienta para analizar patrones constantes en jugadas de gol y ataque "
        "en torneos de FC26. Permite registrar partidos, goles y jugadas, "
        "y obtener análisis tácticos accionables para preparar los próximos partidos."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tournaments.router)
app.include_router(matches.router)
app.include_router(goals.router)
app.include_router(attack_plays.router)
app.include_router(analysis.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/ui", tags=["UI"])
def ui():
    return FileResponse("static/index.html")


@app.get("/", tags=["Root"])
def root():
    return {
        "app": "FC26 Esports Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "tournaments": "/tournaments",
            "matches": "/matches",
            "goals": "/goals",
            "attack_plays": "/attack-plays",
            "analysis": {
                "goal_patterns": "/analysis/goals/patterns",
                "goal_timing": "/analysis/goals/timing",
                "zone_effectiveness": "/analysis/goals/zone-effectiveness",
                "attack_efficiency": "/analysis/attacks/efficiency",
                "attack_zones": "/analysis/attacks/zones",
                "tactical_summary": "/analysis/summary",
                "compare_tournaments": "/analysis/compare",
            },
        },
    }
