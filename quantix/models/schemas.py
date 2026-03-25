"""
Quantix — Shared Data Models (v2)
All inter-agent data contracts + adaptive solver selection schemas.
"""
from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field
from enum import Enum
import uuid


# ═══════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class SolverType(str, Enum):
    DWAVE_LEAP = "dwave_leap"           # D-Wave Leap — high constraint count (>100 vars)
    QAOA = "qaoa"                       # QAOA via Qiskit — medium constraints (20–100 vars)
    CLASSICAL_MILP = "classical_milp"   # PuLP/scipy MILP — low variable count (<20 vars)
    SIMULATED_ANNEALING = "simulated_annealing"  # SA fallback


class SolverTier(str, Enum):
    HIGH = "high"       # >100 QUBO variables → D-Wave Leap
    MEDIUM = "medium"   # 20–100 QUBO variables → QAOA
    LOW = "low"         # <20 QUBO variables → Classical MILP


class OptimizationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


# ═══════════════════════════════════════════════════════════════
# LAYER 1 — INPUT MODELS
# ═══════════════════════════════════════════════════════════════

class RouteInput(BaseModel):
    nodes: List[str] = Field(..., description="List of delivery node IDs")
    edges: List[Tuple[str, str, float]] = Field(
        ..., description="(from_node, to_node, distance_km)"
    )
    traffic_scores: Dict[str, float] = Field(default_factory=dict)
    weather_scores: Dict[str, float] = Field(default_factory=dict)
    historical_delays: Dict[str, float] = Field(default_factory=dict)
    delivery_deadlines: Dict[str, float] = Field(default_factory=dict)
    depot: str = Field(..., description="Starting depot node ID")


class SupplyChainInput(BaseModel):
    suppliers: List[str]
    supplier_reliability: Dict[str, float]
    shipment_delays: Dict[str, float] = Field(default_factory=dict)
    warehouse_stock: Dict[str, float]
    demand_forecasts: Dict[str, float]
    lead_times: Dict[str, float] = Field(default_factory=dict)


class CostInput(BaseModel):
    fuel_cost_per_km: float
    driver_cost_per_hour: float
    warehouse_cost_per_day: float
    num_trucks: int
    truck_capacity: float
    delivery_loads: Dict[str, float]
    route_distances: Dict[str, float]
    total_warehousing_days: int = 1


# ═══════════════════════════════════════════════════════════════
# LAYER 1 — OUTPUT MODELS
# ═══════════════════════════════════════════════════════════════

class RouteRiskOutput(BaseModel):
    route_risk_scores: Dict[str, float]
    overall_risk_level: RiskLevel
    alternate_routes: List[List[str]] = Field(default_factory=list)
    high_risk_edges: List[str] = Field(default_factory=list)
    optimization_constraints: Dict[str, Any] = Field(default_factory=dict)
    analysis_summary: str = ""


class SupplyChainRiskOutput(BaseModel):
    supply_chain_risk_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: RiskLevel
    vulnerable_suppliers: List[str] = Field(default_factory=list)
    potential_disruptions: List[str] = Field(default_factory=list)
    stockout_risk: Dict[str, float] = Field(default_factory=dict)
    optimization_constraints: Dict[str, Any] = Field(default_factory=dict)
    analysis_summary: str = ""


class CostOptimizationOutput(BaseModel):
    total_baseline_cost: float
    cost_breakdown: Dict[str, Any]
    optimization_objective: Dict[str, Any]
    potential_savings_pct: float
    analysis_summary: str = ""


# ═══════════════════════════════════════════════════════════════
# LAYER 2 — ADAPTIVE QUANTUM SOLVER
# ═══════════════════════════════════════════════════════════════

class SolverDecision(BaseModel):
    """Result of adaptive solver selection logic."""
    tier: SolverTier
    solver: SolverType
    num_variables: int
    reason: str
    estimated_solve_time_sec: float


class QUBOProblem(BaseModel):
    qubo_matrix: Dict[Tuple[int, int], float]
    variable_map: Dict[str, int]
    num_variables: int
    problem_type: str = "VRP"
    metadata: Dict[str, Any] = Field(default_factory=dict)


class QuantumSolution(BaseModel):
    optimized_routes: List[List[str]]
    route_costs: Dict[int, float]
    total_optimized_cost: float
    total_baseline_cost: float
    cost_reduction_pct: float
    solver_used: SolverType
    solver_tier: SolverTier
    solver_decision: Optional[SolverDecision] = None
    solution_energy: float
    supply_chain_allocation: Dict[str, str] = Field(default_factory=dict)
    num_annealing_reads: int = 0
    optimization_metadata: Dict[str, Any] = Field(default_factory=dict)


# ═══════════════════════════════════════════════════════════════
# LAYER 3 — BUSINESS INSIGHTS
# ═══════════════════════════════════════════════════════════════

class LogisticsStrategy(BaseModel):
    recommended_routes: List[Dict[str, Any]]
    warehouse_allocation_strategy: str
    supply_chain_restructuring: List[str]
    risk_mitigation_actions: List[str]
    implementation_timeline: str = ""


class ROIAnalysis(BaseModel):
    annual_cost_savings_usd: float
    cost_reduction_percentage: float
    delivery_time_reduction_pct: float
    efficiency_improvement_pct: float
    payback_period_months: float
    five_year_npv_usd: float
    roi_percentage: float
    key_drivers: List[str] = Field(default_factory=list)


class ExecutiveReport(BaseModel):
    executive_summary: str
    key_findings: List[str]
    strategic_recommendations: List[str]
    risk_overview: str
    optimization_highlights: Dict[str, Any]
    roi_summary: Dict[str, Any]
    charts_data: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str = ""


# ═══════════════════════════════════════════════════════════════
# ORCHESTRATOR STATE
# ═══════════════════════════════════════════════════════════════

class QuantixState(BaseModel):
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

    # Inputs
    route_input: Optional[RouteInput] = None
    supply_chain_input: Optional[SupplyChainInput] = None
    cost_input: Optional[CostInput] = None

    # Layer 1
    route_risk_output: Optional[RouteRiskOutput] = None
    supply_chain_risk_output: Optional[SupplyChainRiskOutput] = None
    cost_optimization_output: Optional[CostOptimizationOutput] = None

    # Layer 2
    qubo_problem: Optional[QUBOProblem] = None
    quantum_solution: Optional[QuantumSolution] = None

    # Layer 3
    logistics_strategy: Optional[LogisticsStrategy] = None
    roi_analysis: Optional[ROIAnalysis] = None
    executive_report: Optional[ExecutiveReport] = None

    # Metadata
    current_step: str = "start"
    status: OptimizationStatus = OptimizationStatus.PENDING
    errors: List[str] = Field(default_factory=list)
    agent_logs: List[Dict[str, Any]] = Field(default_factory=list)
    retry_count: int = 0
    max_retries: int = 3

    class Config:
        arbitrary_types_allowed = True
