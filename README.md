# Quantix Systems 🚀

> **Quantum-Classical Hybrid AI Platform for Intelligent Logistics Optimization**

Quantix Systems is a production-grade, multi-agent AI platform that combines quantum computing, large language models, and classical operations research to solve real-world logistics and supply chain optimization problems at scale. It formulates Vehicle Routing Problems (VRP) as QUBO matrices and dispatches them to the most appropriate solver — D-Wave Leap quantum annealer, QAOA via Qiskit, or classical MILP — based on problem complexity, all orchestrated through a LangGraph multi-agent pipeline.

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
  - [Pipeline Layers](#pipeline-layers)
  - [Agent Directory](#agent-directory)
  - [Quantum Engine](#quantum-engine)
  - [Event Bus](#event-bus)
  - [Fallback Engine](#fallback-engine)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Running the API Server](#running-the-api-server)
- [API Reference](#api-reference)
  - [POST /optimize](#post-optimize)
  - [GET /history](#get-history)
  - [GET /run/{run_id}](#get-runrun_id)
  - [GET /health](#get-health)
- [Data Models](#data-models)
  - [Inputs](#inputs)
  - [Outputs](#outputs)
- [Adaptive Solver Selection](#adaptive-solver-selection)
- [Configuration Reference](#configuration-reference)
- [Demo Scripts](#demo-scripts)
- [Contributing](#contributing)

---

## Overview

Modern logistics networks face exponentially complex optimization challenges — thousands of delivery nodes, dynamic traffic and weather conditions, fluctuating supply chains, and tight cost constraints. Classical solvers struggle at scale. Quantix bridges this gap by:

1. **Analysing risk, traffic, weather, supply chain, and costs in parallel** via specialized LLM-powered agents.
2. **Formulating the problem as a QUBO** (Quadratic Unconstrained Binary Optimization) matrix encoding the Vehicle Routing Problem with capacity and time-window constraints.
3. **Dispatching to the optimal solver** — quantum annealing on D-Wave hardware for large problems, QAOA on Qiskit simulators for medium problems, or exact MILP for small problems.
4. **Generating actionable business intelligence** — logistics strategy, ROI analysis, scenario simulations, and an executive report — via a second tier of LLM agents.

Every optimization run is persisted to PostgreSQL and is fully retrievable via the REST API.

---

## Key Features

| Feature | Description |
|---|---|
| 🤖 **Multi-Agent Orchestration** | 15+ specialized AI agents organized in a 4-layer LangGraph DAG |
| ⚛️ **Adaptive Quantum Solver** | Auto-selects D-Wave Leap, QAOA (Qiskit), Classical MILP, or Simulated Annealing |
| 🗺️ **QUBO-based VRP Formulation** | Full Vehicle Routing Problem formulation with capacity and visit constraints |
| 📡 **Inter-Agent Event Bus** | Publish/subscribe event system for real-time agent communication |
| 🌦️ **Weather & Traffic Intelligence** | Dynamic road-condition-aware routing with vehicle type restrictions |
| 🏭 **Supply Chain Risk Analysis** | Supplier reliability scoring, stockout risk, and disruption detection |
| 💹 **ROI & Scenario Simulation** | 5-year NPV, payback period, and multi-scenario sensitivity analysis |
| ♻️ **Sustainability Scoring** | Per-route carbon footprint, EV compatibility, and emissions reduction tracking |
| 🛡️ **Trust & Compliance Layer** | Driver/supplier trust scoring, audit trail, and blacklist management |
| 🗄️ **Async PostgreSQL Persistence** | Full run history with SQLAlchemy async + asyncpg |
| 🔌 **FastAPI REST Interface** | OpenAPI-documented async REST API with Pydantic v2 validation |
| ⚙️ **Configurable via Environment** | All solver thresholds, weights, and API settings are environment-driven |

---

## Architecture

### Pipeline Layers

Quantix processes each optimization request through a sequential 4-layer pipeline, with Layer 1 running 9 agents in parallel:

```
┌─────────────────────────────────────────────────────────────────────┐
│                        QUANTIX PIPELINE                             │
│                                                                     │
│  ┌─────────────┐                                                    │
│  │   Layer 0   │  Planner Agent   → strategic objectives & weights  │
│  │  (Planning) │  Router Agent    → candidate route generation      │
│  └──────┬──────┘                                                    │
│         │                                                           │
│  ┌──────▼──────────────────────────────────────────────────────┐   │
│  │   Layer 1 — Parallel Intelligence (9 agents)                │   │
│  │                                                             │   │
│  │  Route Risk    Traffic         Weather Impact               │   │
│  │  Supply Chain  Cost Optimizer  Demand Intelligence          │   │
│  │  Sustainability  Trust         Constraint Builder           │   │
│  └──────┬──────────────────────────────────────────────────────┘   │
│         │                                                           │
│  ┌──────▼──────┐                                                    │
│  │   Layer 2   │  QUBO Builder → Adaptive Solver Dispatch          │
│  │  (Quantum)  │  D-Wave Leap | QAOA | MILP | Simulated Annealing  │
│  └──────┬──────┘                                                    │
│         │                                                           │
│  ┌──────▼──────┐                                                    │
│  │   Layer 3   │  Strategy Agent  → logistics strategy             │
│  │  (Business) │  ROI Agent       → financial analysis             │
│  │             │  Scenario Agent  → sensitivity simulation         │
│  │             │  Executive Agent → C-suite report                 │
│  └─────────────┘                                                    │
└─────────────────────────────────────────────────────────────────────┘
```

### Agent Directory

| Layer | Agent | Responsibility |
|---|---|---|
| **Layer 0** | `PlannerAgent` | Interprets objectives, sets optimization weights (cost/time/risk) |
| **Layer 0** | `RouterAgent` | Builds the graph, generates candidate routes using NetworkX |
| **Layer 1** | `RouteRiskAgent` | Scores route segments for risk; identifies high-risk, mud-prone, and flood-risk edges |
| **Layer 1** | `TrafficIntelligenceAgent` | Estimates congestion scores, peak-hour penalties, and blocked edges |
| **Layer 1** | `WeatherImpactAgent` | Maps weather conditions to road states; enforces vehicle-type restrictions |
| **Layer 1** | `SupplyChainRiskAgent` | Scores supplier reliability, forecasts stockouts, detects disruptions |
| **Layer 1** | `CostOptimizationAgent` | Computes baseline costs, builds QUBO cost coefficients |
| **Layer 1** | `DemandIntelligenceAgent` | Forecasts demand variability, identifies surge nodes and priority deliveries |
| **Layer 1** | `SustainabilityAgent` | Calculates per-route carbon footprint, identifies EV-compatible segments |
| **Layer 1** | `TrustAgent` | Scores driver and supplier trustworthiness, manages compliance flags |
| **Layer 1** | `ConstraintBuilderAgent` | Aggregates hard/soft constraints and penalty weights for the QUBO |
| **Layer 2** | `QuantumOptimizationEngine` | Formulates QUBO, invokes `AdaptiveSolverDispatch`, extracts routes |
| **Layer 2** | `GNNRoutePredictor` | Graph Neural Network for node embeddings and bottleneck detection |
| **Layer 2** | `DelayPredictionAgent` | ML-based delay forecasting per segment |
| **Layer 2** | `RLRoutingAgent` | Reinforcement-learning-based policy for dynamic rerouting |
| **Layer 2** | `FleetAllocationAgent` | Assigns vehicles by type and load; detects overflow risk |
| **Layer 3** | `StrategyAgent` | Produces warehouse strategy and supply-chain restructuring actions |
| **Layer 3** | `ROIAgent` | Calculates cost savings, 5-year NPV, payback period, and ROI % |
| **Layer 3** | `ScenarioSimulationAgent` | Runs best/worst/base-case scenario analysis with sensitivity |
| **Layer 3** | `ExecutiveAgent` | Synthesises everything into a structured C-suite executive report |

### Quantum Engine

The `QuantumOptimizationEngine` (`quantum/quantum_engine.py`) is the core of Layer 2:

1. **QUBO Builder** — Constructs the binary optimization matrix encoding:
   - **Objective**: weighted sum of edge cost, risk, and time penalties
   - **Constraint 1**: each delivery node is visited exactly once (penalty `PENALTY_VISIT_ONCE`)
   - **Constraint 2**: each truck's load does not exceed capacity (penalty `PENALTY_CAPACITY`)

2. **Adaptive Solver Dispatch** — Selects solver based on number of QUBO variables:
   - `> SOLVER_HIGH_THRESHOLD` (default 100): **D-Wave Leap** quantum annealer
   - `> SOLVER_MEDIUM_THRESHOLD` (default 20): **QAOA** via Qiskit
   - `≤ SOLVER_MEDIUM_THRESHOLD`: **Classical MILP** via PuLP/CBC
   - If preferred solver is unavailable: **Simulated Annealing** fallback

3. **Route Extractor** — Decodes the binary sample from the solver back into ordered delivery routes using NetworkX DFS, with a greedy nearest-neighbour fallback.

### Event Bus

`events/event_bus.py` implements a lightweight publish/subscribe event bus (`AgentEventBus`) that allows Layer 1 agents to broadcast real-world events (e.g., road closures, supplier delays) to other agents during parallel execution. Supported event types are defined in `events/event_types.py`.

### Fallback Engine

`fallback/fallback_engine.py` provides contingency plans when the primary optimization pipeline cannot produce a viable solution — for example, due to solver unavailability, infeasible constraints, or network connectivity issues.

---

## Tech Stack

| Category | Technology |
|---|---|
| **API Framework** | FastAPI + Uvicorn (async) |
| **Agent Orchestration** | LangGraph (StateGraph DAG) |
| **LLM Provider** | Groq (via `langchain-groq`) / OpenAI |
| **Quantum — Hardware** | D-Wave Ocean SDK (`dwave-ocean-sdk`) |
| **Quantum — Gate-based** | Qiskit + `qiskit-optimization` |
| **Classical Solver** | PuLP with CBC/GLPK/Gurobi backend |
| **Graph Processing** | NetworkX |
| **Numerical Computing** | NumPy, SciPy |
| **Data Validation** | Pydantic v2 |
| **Database** | PostgreSQL (via SQLAlchemy async + asyncpg) |
| **Configuration** | python-dotenv + pydantic-settings |
| **Auth / Security** | python-jose (JWT), cryptography |
| **Runtime** | Python 3.11+ |

---

## Project Structure

```
Quantix_Systems/
│
├── app.py                          # FastAPI application entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
│
├── config/
│   └── settings.py                 # All configuration loaded from environment
│
├── models/
│   └── schemas.py                  # Pydantic models for the full pipeline state
│
├── orchestrator/
│   ├── langgraph_orchestrator.py   # LangGraph StateGraph wiring & node execution
│   └── pipeline.py                 # Pipeline utilities
│
├── agents/
│   ├── layer0/
│   │   ├── planner_agent.py        # Strategic planner
│   │   └── router_agent.py         # Route candidate generator
│   │
│   ├── layer1/
│   │   ├── route_risk_agent.py     # Route risk scoring
│   │   ├── traffic_intelligence_agent.py
│   │   ├── weather_impact_agent.py
│   │   ├── supply_chain_risk_agent.py
│   │   ├── cost_optimization_agent.py
│   │   ├── demand_intelligence_agent.py
│   │   ├── sustainability_agent.py
│   │   ├── trust_agent.py
│   │   └── constraint_builder_agent.py
│   │
│   ├── layer2/
│   │   ├── gnn_route_predictor.py  # Graph Neural Network predictor
│   │   ├── delay_prediction_agent.py
│   │   ├── rl_routing_agent.py     # Reinforcement learning router
│   │   └── fleet_allocation_agent.py
│   │
│   ├── layer3/
│   │   ├── business_insight_agents.py
│   │   ├── logistics_strategy_agent.py
│   │   ├── roi_analysis_agent.py
│   │   ├── scenario_simulation_agent.py
│   │   └── executive_report_agent.py
│   │
│   └── complexity/                 # Problem complexity classifier
│
├── quantum/
│   ├── quantum_engine.py           # QUBO builder, route extractor, main engine
│   ├── adaptive_solver.py          # Solver selection & dispatch logic
│   └── qubo_builder.py             # Standalone QUBO construction utilities
│
├── db/
│   ├── database.py                 # Async SQLAlchemy engine & session factory
│   └── repository.py               # CRUD operations for optimization runs
│
├── events/
│   ├── event_bus.py                # Publish/subscribe agent event bus
│   └── event_types.py              # Enumerated event type definitions
│
├── fallback/
│   └── fallback_engine.py          # Contingency planning when optimization fails
│
└── utils/
    └── helpers.py                  # Logging, timing decorators, utility functions
```

---

## Getting Started

### Prerequisites

- **Python 3.11+**
- **PostgreSQL 14+** running locally or accessible via URL
- **D-Wave Leap account** (optional — for quantum hardware; falls back to SA automatically)
- **Groq or OpenAI API key** (for LLM-powered agents)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/ParikshithGajula/Quantix_Systems.git
cd Quantix_Systems

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env with your credentials (see Environment Variables section)

# 5. Create the PostgreSQL database
createdb quantix

# 6. Start the API server
python app.py
```

The API will be available at `http://localhost:8000`. Interactive API docs are at `http://localhost:8000/docs`.

### Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```env
# LLM Provider
GROQ_API_KEY=your_groq_api_key_here
LLM_MODEL=openai/gpt-oss-120b          # or gpt-4o, llama3-70b-8192, etc.

# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/quantix

# D-Wave Leap (optional — for quantum hardware)
DWAVE_API_TOKEN=your_dwave_api_token_here
DWAVE_SOLVER_NAME=Advantage_system6.4

# MILP Solver backend
MILP_SOLVER=PULP_CBC_CMD               # CBC | GLPK | GUROBI

# Annealing parameters
ANNEALING_READS=100
ANNEALING_NUM_SWEEPS=500

# API
API_HOST=0.0.0.0
API_PORT=8000

# Security
SECRET_KEY=generate_a_secure_random_secret_here
```

Full list of configurable settings is in [Configuration Reference](#configuration-reference).

### Running the API Server

```bash
# Development (auto-reload)
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# Production
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## API Reference

### POST /optimize

Run a full logistics optimization pipeline.

**Request Body:**

```json
{
  "route_in": {
    "nodes": ["depot", "A", "B", "C", "D"],
    "edges": [
      ["depot", "A", 10.5],
      ["depot", "B", 15.0],
      ["A", "C", 8.0],
      ["B", "D", 12.0],
      ["C", "D", 5.0]
    ],
    "traffic_scores": { "A": 0.3, "B": 0.7 },
    "weather_scores": { "C": 0.5 },
    "historical_delays": {},
    "delivery_deadlines": { "D": 4.0 },
    "depot": "depot",
    "current_weather": "CLEAR"
  },
  "sc_in": {
    "suppliers": ["S1", "S2"],
    "supplier_reliability": { "S1": 0.9, "S2": 0.75 },
    "warehouse_stock": { "S1": 500.0, "S2": 300.0 },
    "demand_forecasts": { "A": 100.0, "B": 150.0 }
  },
  "cost_in": {
    "fuel_cost_per_km": 0.12,
    "driver_cost_per_hour": 18.0,
    "warehouse_cost_per_day": 250.0,
    "num_trucks": 2,
    "truck_capacity": 400.0,
    "delivery_loads": { "A": 100.0, "B": 150.0, "C": 80.0, "D": 120.0 },
    "route_distances": { "depot→A": 10.5, "depot→B": 15.0 }
  }
}
```

**Response:**

```json
{
  "run_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "status": "completed",
  "executive_report": {
    "executive_summary": "...",
    "key_findings": ["..."],
    "strategic_recommendations": ["..."],
    "optimization_highlights": {
      "cost_reduction_pct": 18.4,
      "solver_used": "classical_milp"
    },
    "roi_summary": {
      "annual_cost_savings_usd": 42000,
      "roi_pct": 312.5,
      "payback_period_months": 3.8
    }
  }
}
```

---

### GET /history

Retrieve a list of past optimization runs.

**Query Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | integer | 10 | Maximum number of runs to return |

**Response:**

```json
[
  {
    "id": "3fa85f64-...",
    "status": "completed",
    "created_at": "2025-01-15T10:30:00.000Z",
    "cost_reduction": 18.4,
    "roi": 312.5
  }
]
```

---

### GET /run/{run_id}

Retrieve full details for a specific optimization run.

**Response:**

```json
{
  "id": "3fa85f64-...",
  "status": "completed",
  "executive_report": { "..." },
  "quantum_solution": {
    "optimized_routes": [["depot", "A", "C", "depot"], ["depot", "B", "D", "depot"]],
    "total_optimized_cost": 1840.50,
    "total_baseline_cost": 2250.00,
    "cost_reduction_pct": 18.2,
    "solver_used": "classical_milp",
    "solver_tier": "low"
  },
  "agent_logs": [ "..." ]
}
```

---

### GET /health

Health check endpoint.

```json
{ "status": "ok" }
```

---

## Data Models

### Inputs

#### `RouteInput`
| Field | Type | Description |
|---|---|---|
| `nodes` | `List[str]` | All nodes (depot + delivery points) |
| `edges` | `List[Tuple[str, str, float]]` | Graph edges with distance weights |
| `traffic_scores` | `Dict[str, float]` | Congestion score per node (0–1) |
| `weather_scores` | `Dict[str, float]` | Weather risk per node (0–1) |
| `delivery_deadlines` | `Dict[str, float]` | Time-window deadlines per node (hours) |
| `depot` | `str` | Starting depot node ID |
| `current_weather` | `WeatherCondition` | `CLEAR`, `RAIN`, `STORM`, `SNOW`, `FOG`, `HIGH_WIND` |
| `node_metadata` | `Dict[str, NodeMetadata]` | Road condition, elevation, bridge flags, weight limits |

#### `SupplyChainInput`
| Field | Type | Description |
|---|---|---|
| `suppliers` | `List[str]` | Supplier identifiers |
| `supplier_reliability` | `Dict[str, float]` | Reliability score per supplier (0–1) |
| `warehouse_stock` | `Dict[str, float]` | Current stock levels |
| `demand_forecasts` | `Dict[str, float]` | Forecast demand per delivery node |
| `lead_times` | `Dict[str, float]` | Lead time per supplier (days) |

#### `CostInput`
| Field | Type | Description |
|---|---|---|
| `fuel_cost_per_km` | `float` | Fuel cost in $ per km |
| `driver_cost_per_hour` | `float` | Driver labour rate in $/hour |
| `warehouse_cost_per_day` | `float` | Daily warehouse holding cost |
| `num_trucks` | `int` | Fleet size |
| `truck_capacity` | `float` | Maximum load per truck (kg or units) |
| `delivery_loads` | `Dict[str, float]` | Load required per delivery node |
| `vehicle_types` | `Dict[int, VehicleType]` | Vehicle type per truck index |

### Outputs

#### `QuantumSolution`
| Field | Description |
|---|---|
| `optimized_routes` | List of routes (one per truck), each an ordered list of node IDs |
| `route_costs` | Cost per route |
| `total_optimized_cost` | Total cost after optimization |
| `cost_reduction_pct` | % savings vs. baseline |
| `solver_used` | `dwave_leap`, `qaoa`, `classical_milp`, or `simulated_annealing` |
| `solver_tier` | `high`, `medium`, or `low` |
| `solution_energy` | QUBO energy of the best sample |
| `fallback_applied` | Whether a fallback solver was used |

#### `ROIAnalysis`
| Field | Description |
|---|---|
| `annual_cost_savings_usd` | Projected annual savings |
| `cost_reduction_pct` | Percentage cost reduction |
| `delivery_time_reduction_pct` | Percentage improvement in delivery time |
| `payback_period_months` | Months to recoup investment |
| `five_year_npv_usd` | 5-year Net Present Value |
| `roi_pct` | Return on Investment percentage |

---

## Adaptive Solver Selection

The solver is chosen automatically based on the number of QUBO variables (`num_trucks × num_edges`):

```
QUBO Variables        Solver                    Rationale
─────────────────     ─────────────────────     ─────────────────────────────────────
> 100 (default)       D-Wave Leap               Quantum annealing for large NP-hard problems
21 – 100              QAOA (Qiskit)             Gate-based quantum for medium problems
≤ 20                  Classical MILP (PuLP)     Exact integer programming for small problems
Any (fallback)        Simulated Annealing       Used if preferred solver is unavailable
```

The thresholds are fully configurable via `SOLVER_HIGH_THRESHOLD` and `SOLVER_MEDIUM_THRESHOLD` environment variables.

---

## Configuration Reference

All settings are loaded from environment variables (with defaults):

| Variable | Default | Description |
|---|---|---|
| `LLM_MODEL` | `gpt-4o` | LLM model identifier |
| `GROQ_API_KEY` | — | Groq API key (if using Groq) |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `DATABASE_URL` | `postgresql+asyncpg://...` | Async PostgreSQL connection URL |
| `DATABASE_POOL_SIZE` | `10` | SQLAlchemy connection pool size |
| `SOLVER_HIGH_THRESHOLD` | `100` | Min QUBO vars to use D-Wave |
| `SOLVER_MEDIUM_THRESHOLD` | `20` | Min QUBO vars to use QAOA |
| `DWAVE_API_TOKEN` | — | D-Wave Leap API token |
| `DWAVE_SOLVER_NAME` | `Advantage_system6.4` | D-Wave solver name |
| `ANNEALING_READS` | `1000` | Number of annealing reads |
| `ANNEALING_NUM_SWEEPS` | `2000` | Sweeps per SA run |
| `QAOA_REPS` | `3` | QAOA circuit repetitions (p) |
| `QAOA_MAX_ITER` | `300` | QAOA classical optimizer iterations |
| `QAOA_SHOTS` | `1024` | QAOA measurement shots |
| `MILP_SOLVER` | `CBC` | MILP backend: `CBC`, `GLPK`, or `GUROBI` |
| `MILP_TIME_LIMIT_SEC` | `60` | MILP solver time limit |
| `WEIGHT_COST` | `0.4` | Objective weight for cost |
| `WEIGHT_TIME` | `0.3` | Objective weight for time |
| `WEIGHT_RISK` | `0.3` | Objective weight for risk |
| `PENALTY_VISIT_ONCE` | `100.0` | QUBO penalty for revisiting a node |
| `PENALTY_CAPACITY` | `50.0` | QUBO penalty for capacity violation |
| `PENALTY_TIME_WINDOW` | `30.0` | QUBO penalty for deadline violation |
| `API_HOST` | `0.0.0.0` | API bind address |
| `API_PORT` | `8000` | API port |
| `LOG_LEVEL` | `INFO` | Logging level |
| `LOG_FORMAT` | `json` | Log format: `json` or `text` |
| `SECRET_KEY` | — | JWT secret key (change in production) |

---

## Demo Scripts

The repository includes standalone demo scripts for quick experimentation without requiring a running database:

```bash
# Basic end-to-end demo
python demo.py

# Advanced v3 demo with full pipeline
python demo_v3.py
```

---

## Contributing

1. Fork the repository and create a feature branch: `git checkout -b feature/my-feature`
2. Make your changes and add tests where applicable
3. Ensure code style is consistent with existing files
4. Open a pull request with a clear description of your changes

For significant changes, please open an issue first to discuss the approach.

---

*Built with ❤️ using quantum computing, LangGraph, and FastAPI.*
