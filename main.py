from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_db_and_tables
from routers.comentarios import router as comentarios_router
from routers.denuncias import router as denuncias_router
from routers.usuarios import router as usuarios_router
from routers.usuarios_rh import router as usuarios_rh_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    create_db_and_tables()
    yield


app = FastAPI(
    title="Reclamações Anônimas",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(usuarios_router)
app.include_router(usuarios_rh_router)
app.include_router(denuncias_router)
app.include_router(comentarios_router)
