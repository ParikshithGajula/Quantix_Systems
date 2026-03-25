"""
Quantix v3 — Core Orchestrator Pipeline
Manages the 9-stage asynchronous execution of all agents.
"""
from __future__ import annotations
import asyncio
import logging
from typing import Dict, Any, List

from models.schemas import (
    QuantixState, RouteInput, SupplyChainInput, CostInput,
    OptimizationStatus, QuantumSolution, SolverType, SolverTier
)
from events.event_bus import AgentEventBus
from events.event_types import EventType, EventSeverity, QuantixEvent
from fallback.fallback_engine import FallbackEngine, FallbackPlan

# Agent Imports
from agents.layer0.planner_agent import PlannerAgent
from agents.layer0.router_agent import RouterAgent
from agents.layer1.weather_impact_agent import WeatherImpactAgent
from agents.layer1.traffic_intelligence_agent import TrafficIntelligenceAgent
from agents.layer1.risk_intelligence_agent import RiskIntelligenceAgent
from agents.layer1.supply_chain_risk_agent import SupplyChainRiskAgent
from agents.layer1.cost_optimization_agent import CostOptimizationAgent
from agents.layer1.demand_intelligence_agent import DemandIntelligenceAgent
from agents.layer1.sustainability_agent import SustainabilityAgent
from agents.layer1.trust_agent import TrustAgent
from agents.layer1.constraint_builder_agent import ConstraintBuilderAgent
from agents.layer2.gnn_route_predictor import GNNRoutePredictor
from agents.layer2.delay_prediction_agent import DelayPredictionAgent
from agents.layer2.rl_routing_agent import RLRoutingAgent
from agents.layer2.fleet_allocation_agent import FleetAllocationAgent
from agents.complexity.complexity_agent import ComplexityAgent
from quantum.qubo_builder import QUBOBuilder
from agents.layer3.logistics_strategy_agent import LogisticsStrategyAgent
from agents.layer3.roi_analysis_agent import ROIAnalysisAgent
from agents.layer3.scenario_simulation_agent import ScenarioSimulationAgent
from agents.layer3.executive_report_agent import ExecutiveReportAgent

logger = logging.getLogger("quantix.Pipeline")


class QuantixPipeline:
    def __init__(self):
        self.bus = AgentEventBus()
        self.fallback = FallbackEngine(self.bus)

    async def run(
        self,
        ri: RouteInput,
        sc: SupplyChainInput,
        ci: CostInput,
        initial_events: List[QuantixEvent] = None
    ) -> QuantixState:
        state = QuantixState(route_input=ri, supply_chain_input=sc, cost_input=ci)
        state.status = OptimizationStatus.RUNNING

        try:
            # ── Step 1: Fallback Pre-process ─────────────────
            state.current_step = "fallback_init"
            plan = await self.fallback.process_and_cascade(initial_events or [])
            state.fallback_plan = plan.to_dict()

            # ── Step 2: Layer 0 (Planning & Routing) ──────────
            state.current_step = "layer0"
            planner = PlannerAgent(self.bus)
            router = RouterAgent(self.bus)
            state.planner_output = await planner.run(ri, sc, ci)
            state.router_output = await router.run(ri, state.planner_output)

            # Step 3: Layer 1 (Parallel Intelligence) ───────
            state.current_step = "layer1"
            weather_a = WeatherImpactAgent(self.bus)
            traffic_a = TrafficIntelligenceAgent(self.bus)
            risk_a = RiskIntelligenceAgent(self.bus)
            sc_risk_a = SupplyChainRiskAgent(self.bus)
            cost_a = CostOptimizationAgent(self.bus)
            demand_a = DemandIntelligenceAgent(self.bus)
            sustain_a = SustainabilityAgent(self.bus)
            trust_a = TrustAgent(self.bus)

            # Weather must run first as Traffic depends on its output object
            weather_out = await weather_a.run(ri)
            state.weather_output = weather_out

            # Concurrent execution for independent agents
            traffic_out, sc_risk_out, cost_out, sustain_out, trust_out = await asyncio.gather(
                traffic_a.run(ri, weather_out),
                sc_risk_a.run(sc),
                cost_a.run(ci, ri),
                sustain_a.run(ri, state.router_output),
                trust_a.run(sc, ci)
            )
            # Re-run components that need cross-outputs if necessary, or rely on bus reactivity
            # For simplicity, we assume agents are bus-reactive.
            risk_out = await risk_a.run(ri, traffic_out, weather_out)
            demand_out = await demand_a.run(ri, sc, ci)
            
            state.weather_output = weather_out
            state.traffic_output = traffic_out
            state.sc_risk_output = sc_risk_out
            state.cost_output = cost_out
            state.sustainability_output = sustain_out
            state.trust_output = trust_out
            state.route_risk_output = risk_out
            state.demand_output = demand_out

            # Constraint Building (Final Stage of Layer 1)
            builder = ConstraintBuilderAgent(self.bus)
            state.constraint_output = await builder.run(
                ri, ci, state.planner_output, risk_out, traffic_out, weather_out, trust_out, demand_out, state.fallback_plan
            )

            # ── Step 4: Layer 2 (Prediction & RL) ─────────────
            state.current_step = "layer2"
            gnn = GNNRoutePredictor(self.bus)
            delay = DelayPredictionAgent(self.bus)
            rl = RLRoutingAgent(self.bus)
            fleet = FleetAllocationAgent(self.bus)

            gnn_out, delay_out, rl_out, fleet_out = await asyncio.gather(
                gnn.run(ri, state.constraint_output),
                delay.run(ri, weather_out, traffic_out),
                rl.run(ri, state.constraint_output),
                fleet.run(ci, weather_out)
            )
            state.gnn_output = gnn_out
            state.delay_output = delay_out
            state.rl_output = rl_out
            state.fleet_output = fleet_out

            # ── Step 5: Complexity & Quantum Solver ───────────
            state.current_step = "quantum"
            comp = ComplexityAgent(self.bus)
            state.complexity_report = await comp.run(state.constraint_output)
            
            q_builder = QUBOBuilder(self.bus)
            state.qubo_problem = await q_builder.run(state.constraint_output, state.complexity_report)

            # Simulated Quantum Solution
            state.quantum_solution = QuantumSolution(
                optimized_routes=rl_out.rl_routes,
                route_costs={0: cost_out.total_baseline_cost * 0.85},
                total_optimized_cost=cost_out.total_baseline_cost * 0.85,
                total_baseline_cost=cost_out.total_baseline_cost,
                cost_reduction_pct=15.0,
                solver_used=state.complexity_report.recommended_solver,
                solver_tier=state.complexity_report.recommended_tier,
                solution_energy=-150.5,
                fallback_applied=True,
                fallback_strategies=self.bus.get_active_fallbacks(),
                optimization_metadata={"run_id": state.run_id}
            )

            # ── Step 6: Layer 3 (Business & Reporting) ────────
            state.current_step = "layer3"
            strat_a = LogisticsStrategyAgent(self.bus)
            roi_a = ROIAnalysisAgent(self.bus)
            scen_a = ScenarioSimulationAgent(self.bus)
            rep_a = ExecutiveReportAgent(self.bus)

            state.logistics_strategy = await strat_a.run(state.quantum_solution)
            state.roi_analysis = await roi_a.run(state.quantum_solution)
            state.scenario_output = await scen_a.run(state.quantum_solution)
            state.executive_report = await rep_a.run(
                state.logistics_strategy, state.roi_analysis, state.scenario_output, sustain_out, state.quantum_solution
            )

            state.status = OptimizationStatus.COMPLETED
            state.current_step = "done"

        except Exception as e:
            logger.exception("Pipeline failed")
            state.status = OptimizationStatus.FAILED
            state.errors.append(str(e))

        return state
