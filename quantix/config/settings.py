"""
Quantix — Configuration & Settings (v2)
Loads from environment variables with sensible defaults.
"""
from __future__ import annotations
import os
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────
# LLM
# ─────────────────────────────────────────────
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o")

# ─────────────────────────────────────────────
# Database
# ─────────────────────────────────────────────
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://quantix:quantix@localhost:5432/quantix_db"
)
DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "10"))
DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))

# ─────────────────────────────────────────────
# Adaptive Solver Thresholds
# ─────────────────────────────────────────────
# Variables > HIGH_THRESHOLD → D-Wave Leap
# Variables > MEDIUM_THRESHOLD → QAOA
# Variables ≤ MEDIUM_THRESHOLD → Classical MILP
SOLVER_HIGH_THRESHOLD: int = int(os.getenv("SOLVER_HIGH_THRESHOLD", "100"))
SOLVER_MEDIUM_THRESHOLD: int = int(os.getenv("SOLVER_MEDIUM_THRESHOLD", "20"))

# ─────────────────────────────────────────────
# D-Wave Leap (High Constraint)
# ─────────────────────────────────────────────
DWAVE_API_TOKEN: str = os.getenv("DWAVE_API_TOKEN", "")
DWAVE_SOLVER_NAME: str = os.getenv("DWAVE_SOLVER_NAME", "Advantage_system6.4")
ANNEALING_READS: int = int(os.getenv("ANNEALING_READS", "1000"))
ANNEALING_NUM_SWEEPS: int = int(os.getenv("ANNEALING_NUM_SWEEPS", "2000"))
ANNEALING_BETA_RANGE: tuple = (
    float(os.getenv("ANNEALING_BETA_START", "0.1")),
    float(os.getenv("ANNEALING_BETA_END", "4.0")),
)

# ─────────────────────────────────────────────
# QAOA (Medium Constraint)
# ─────────────────────────────────────────────
QAOA_REPS: int = int(os.getenv("QAOA_REPS", "3"))
QAOA_MAX_ITER: int = int(os.getenv("QAOA_MAX_ITER", "300"))
QAOA_OPTIMIZER: str = os.getenv("QAOA_OPTIMIZER", "COBYLA")
QAOA_SHOTS: int = int(os.getenv("QAOA_SHOTS", "1024"))
QAOA_BACKEND: str = os.getenv("QAOA_BACKEND", "statevector_simulator")

# ─────────────────────────────────────────────
# Classical MILP (Low Constraint)
# ─────────────────────────────────────────────
MILP_SOLVER: str = os.getenv("MILP_SOLVER", "CBC")  # CBC | GLPK | GUROBI
MILP_TIME_LIMIT_SEC: int = int(os.getenv("MILP_TIME_LIMIT_SEC", "60"))
MILP_GAP_TOLERANCE: float = float(os.getenv("MILP_GAP_TOLERANCE", "0.01"))

# ─────────────────────────────────────────────
# Optimization Weights
# ─────────────────────────────────────────────
WEIGHT_COST: float = float(os.getenv("WEIGHT_COST", "0.4"))
WEIGHT_TIME: float = float(os.getenv("WEIGHT_TIME", "0.3"))
WEIGHT_RISK: float = float(os.getenv("WEIGHT_RISK", "0.3"))

# QUBO Penalties
PENALTY_VISIT_ONCE: float = float(os.getenv("PENALTY_VISIT_ONCE", "100.0"))
PENALTY_CAPACITY: float = float(os.getenv("PENALTY_CAPACITY", "50.0"))
PENALTY_TIME_WINDOW: float = float(os.getenv("PENALTY_TIME_WINDOW", "30.0"))

# ─────────────────────────────────────────────
# API
# ─────────────────────────────────────────────
API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
API_PORT: int = int(os.getenv("API_PORT", "8000"))
API_WORKERS: int = int(os.getenv("API_WORKERS", "4"))
API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"

# ─────────────────────────────────────────────
# Auth
# ─────────────────────────────────────────────
SECRET_KEY: str = os.getenv("SECRET_KEY", "quantix-secret-change-in-production")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# ─────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT: str = os.getenv("LOG_FORMAT", "json")  # json | text
