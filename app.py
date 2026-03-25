"""
Quantix — FastAPI REST Interface (v2)
"""

from __future__ import annotations
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import API_HOST, API_PORT
from db.database import get_db, create_tables
from db.repository import OptimizationRepository
from models.schemas import QuantixState, RouteInput, SupplyChainInput, CostInput
from orchestrator.langgraph_orchestrator import QuantixOrchestrator

load_dotenv()

app = FastAPI(title="Quantix Logistics AI Platform", version="2.0.0")
orchestrator = QuantixOrchestrator()


@app.on_event("startup")
async def startup():
    await create_tables()


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "detail": "Route not found",
            "available_routes": ["/", "/health", "/docs", "/optimize", "/history", "/run/{run_id}"],
        },
    )


@app.get("/", response_model=dict)
async def root():
    return {
        "service": "Quantix Logistics AI Platform",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", response_model=dict)
async def health():
    return {"status": "ok"}


@app.post("/optimize", response_model=dict)
async def run_optimization(
    route_in: RouteInput,
    sc_in: SupplyChainInput,
    cost_in: CostInput,
    db: AsyncSession = Depends(get_db),
):
    state = QuantixState(
        route_input=route_in,
        supply_chain_input=sc_in,
        cost_input=cost_in,
    )

    final_state = await orchestrator.run(state, db)

    if str(final_state.status).lower() == "failed":
        raise HTTPException(status_code=500, detail="Optimization failed")

    return {
        "run_id": final_state.run_id,
        "status": final_state.status,
        "executive_report": final_state.executive_report,
    }


@app.get("/history", response_model=List[dict])
async def get_history(limit: int = 10, db: AsyncSession = Depends(get_db)):
    repo = OptimizationRepository(db)
    runs = await repo.list_runs(limit=limit)
    return [
        {
            "id": str(r.id),
            "status": r.status,
            "created_at": r.created_at.isoformat(),
            "cost_reduction": r.cost_reduction_pct,
            "roi": r.roi_pct,
        }
        for r in runs
    ]


@app.get("/run/{run_id}", response_model=dict)
async def get_run_details(run_id: str, db: AsyncSession = Depends(get_db)):
    repo = OptimizationRepository(db)
    run = await repo.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return {
        "id": str(run.id),
        "status": run.status,
        "executive_report": run.executive_report,
        "quantum_solution": run.quantum_solution,
        "agent_logs": run.agent_logs,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=API_HOST, port=API_PORT)