"""
Quantix — Layer 1: Cost Optimization Agent
Builds quadratic objective functions for the quantum engine.
"""
from __future__ import annotations
from typing import Dict, List

from models.schemas import CostInput, CostOptimizationOutput
from utils.helpers import get_logger, timed, log_agent_output

logger = get_logger("CostAgent")


class CostOptimizationAgent:
    """Calculates baseline costs and defines the optimization objective."""

    @timed("CostAgent")
    async def run(self, input_data: CostInput) -> CostOptimizationOutput:
        logger.info("Computing baseline logistics costs")

        total_dist = sum(input_data.route_distances.values())
        fuel_cost = total_dist * input_data.fuel_cost_per_km
        warehouse_cost = input_data.warehouse_cost_per_day * input_data.total_warehousing_days

        baseline = fuel_cost + warehouse_cost + (input_data.num_trucks * 500)

        # Build edge coefficients for QUBO
        coeffs = {}
        for edge_key, dist in input_data.route_distances.items():
            coeffs[edge_key] = round(dist * input_data.fuel_cost_per_km / 10.0, 4)

        output = CostOptimizationOutput(
            total_baseline_cost=round(baseline, 2),
            cost_breakdown={
                "fuel": round(fuel_cost, 2),
                "warehousing": round(warehouse_cost, 2),
                "fleet_overhead": input_data.num_trucks * 500
            },
            optimization_objective={
                "edge_cost_coefficients": coeffs,
                "objective_type": "min_cost_flow"
            },
            potential_savings_pct=15.0,
            analysis_summary=f"Baseline cost: ${baseline:,.2f}. Optimization targeting ~15% reduction."
        )

        log_agent_output("CostAgent", output)
        return output
