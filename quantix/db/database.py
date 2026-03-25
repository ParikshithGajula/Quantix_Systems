"""
Quantix — Database Layer (v2)
Async SQLAlchemy with PostgreSQL. Stores all optimization runs and results.
"""
from __future__ import annotations
import json
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import (
    Column, String, Float, Integer, JSON, DateTime,
    Enum as SAEnum, Text, Boolean, ForeignKey, Index
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from config.settings import DATABASE_URL, DATABASE_POOL_SIZE, DATABASE_MAX_OVERFLOW


# ─────────────────────────────────────────────
# Engine
# ─────────────────────────────────────────────

engine = create_async_engine(
    DATABASE_URL,
    pool_size=DATABASE_POOL_SIZE,
    max_overflow=DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
    echo=False,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


# ─────────────────────────────────────────────
# Base
# ─────────────────────────────────────────────

class Base(DeclarativeBase):
    pass


# ─────────────────────────────────────────────
# ORM Models
# ─────────────────────────────────────────────

class OptimizationRun(Base):
    """Top-level record for each optimization pipeline execution."""
    __tablename__ = "optimization_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    current_step = Column(String(50), default="start")
    errors = Column(JSON, default=list)

    # Network summary
    num_nodes = Column(Integer, nullable=True)
    num_edges = Column(Integer, nullable=True)
    num_suppliers = Column(Integer, nullable=True)
    num_trucks = Column(Integer, nullable=True)

    # Layer 1 summaries
    route_risk_level = Column(String(20), nullable=True)
    supply_chain_risk_level = Column(String(20), nullable=True)
    baseline_cost = Column(Float, nullable=True)

    # Layer 2 — solver metadata
    solver_used = Column(String(30), nullable=True)
    solver_tier = Column(String(10), nullable=True)
    qubo_variables = Column(Integer, nullable=True)
    solution_energy = Column(Float, nullable=True)

    # Layer 2 — results
    optimized_cost = Column(Float, nullable=True)
    cost_reduction_pct = Column(Float, nullable=True)

    # Layer 3 — ROI
    annual_savings = Column(Float, nullable=True)
    payback_months = Column(Float, nullable=True)
    five_year_npv = Column(Float, nullable=True)
    roi_pct = Column(Float, nullable=True)

    # Full JSON outputs (for replay/audit)
    route_risk_output = Column(JSON, nullable=True)
    supply_chain_risk_output = Column(JSON, nullable=True)
    cost_optimization_output = Column(JSON, nullable=True)
    quantum_solution = Column(JSON, nullable=True)
    logistics_strategy = Column(JSON, nullable=True)
    roi_analysis = Column(JSON, nullable=True)
    executive_report = Column(JSON, nullable=True)

    # Agent logs
    agent_logs = Column(JSON, default=list)

    __table_args__ = (
        Index("ix_runs_created_at", "created_at"),
        Index("ix_runs_status", "status"),
        Index("ix_runs_solver", "solver_used"),
    )


class AgentLog(Base):
    """Fine-grained per-agent execution log."""
    __tablename__ = "agent_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("optimization_runs.id"), nullable=False)
    agent_name = Column(String(60), nullable=False)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    status = Column(String(20), nullable=False)
    error_message = Column(Text, nullable=True)
    output_summary = Column(JSON, nullable=True)

    __table_args__ = (
        Index("ix_agent_logs_run_id", "run_id"),
        Index("ix_agent_logs_agent_name", "agent_name"),
    )


class SolverAudit(Base):
    """Audit trail for adaptive solver decisions."""
    __tablename__ = "solver_audits"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("optimization_runs.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    num_variables = Column(Integer, nullable=False)
    tier_selected = Column(String(10), nullable=False)
    solver_selected = Column(String(30), nullable=False)
    reason = Column(Text, nullable=True)
    dwave_available = Column(Boolean, default=False)
    qaoa_available = Column(Boolean, default=False)
    actual_solve_time_ms = Column(Integer, nullable=True)


# ─────────────────────────────────────────────
# Session Dependency
# ─────────────────────────────────────────────

async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    """Create all tables (run on startup)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
