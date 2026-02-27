from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="BaikalSphere Policy Engine API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import auth, policies, builder, simulation
from database import engine, Base

app.include_router(auth.router, prefix="/api/v1")
app.include_router(policies.router, prefix="/api/v1")
app.include_router(builder.router, prefix="/api/v1")
app.include_router(simulation.router, prefix="/api/v1")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "BaikalSphere Policy Engine API"}
