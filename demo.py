"""
Quantix — Pipeline Verification Demo (v2)
Runs a full end-to-end optimization and persists to DB.
"""
from __future__ import annotations
import asyncio

from models.schemas import RouteInput, SupplyChainInput, CostInput, QuantixState
from orchestrator.langgraph_orchestrator import QuantixOrchestrator
from db.database import AsyncSessionLocal, create_tables


async def main():
    print("Starting Quantix Logistics AI Demo...")

    await create_tables()

    route_in = RouteInput(
        nodes=["Depot_NY", "WH_Jersey", "Store_A", "Store_B", "Store_C"],
        edges=[
            ("Depot_NY", "WH_Jersey", 45.0),
            ("WH_Jersey", "Store_A", 120.0),
            ("WH_Jersey", "Store_B", 85.0),
            ("Store_A", "Store_C", 50.0),
            ("Store_B", "Store_C", 40.0),
            ("Store_C", "Depot_NY", 180.0),
        ],
        depot="Depot_NY",
        traffic_scores={"WH_Jersey": 0.3, "Store_A": 0.8, "Store_B": 0.2, "Store_C": 0.4},
        weather_scores={"Store_A": 0.6, "Store_C": 0.1},
    )

    sc_in = SupplyChainInput(
        suppliers=["GlobalLogistics_Inc", "CoastalTrucking_LLC"],
        supplier_reliability={"GlobalLogistics_Inc": 0.95, "CoastalTrucking_LLC": 0.65},
        warehouse_stock={"GlobalLogistics_Inc": 1000.0, "CoastalTrucking_LLC": 500.0},
        demand_forecasts={"GlobalLogistics_Inc": 700.0, "CoastalTrucking_LLC": 350.0},
    )

    cost_in = CostInput(
        fuel_cost_per_km=0.85,
        driver_cost_per_hour=35.0,
        warehouse_cost_per_day=500.0,
        num_trucks=2,
        truck_capacity=500.0,
        delivery_loads={"Store_A": 150.0, "Store_B": 120.0, "Store_C": 200.0},
        route_distances={f"{s}→{d}": w for s, d, w in route_in.edges},
    )

    orchestrator = QuantixOrchestrator()
    initial_state = QuantixState(
        route_input=route_in,
        supply_chain_input=sc_in,
        cost_input=cost_in,
    )

    print("Orchestrating multi-agent pipeline...")
    async with AsyncSessionLocal() as db:
        final_state = await orchestrator.run(initial_state, db)
        await db.commit()

    if str(final_state.status).lower() == "failed":
        print("Pipeline failed:", final_state.errors)
        return

    print("\n" + "=" * 50)
    print("OPTIMIZATION RESULTS")
    print("=" * 50)
    print(f"Status: {final_state.status}")
    print(f"Solver Used: {final_state.quantum_solution.solver_used} ({final_state.quantum_solution.solver_tier})")
    print(f"Baseline Cost: ${final_state.quantum_solution.total_baseline_cost:,.2f}")
    print(f"Optimized Cost: ${final_state.quantum_solution.total_optimized_cost:,.2f}")
    print(f"Cost Reduction: {final_state.quantum_solution.cost_reduction_pct}%")

    print("\nEXECUTIVE SUMMARY")
    print(final_state.executive_report.executive_summary)

    print("\nOPTIMIZED ROUTES")
    for i, route in enumerate(final_state.quantum_solution.optimized_routes):
        print(f" Truck {i + 1}: {' -> '.join(route)}")

    print("\nVerification Complete.")


if __name__ == "__main__":
    asyncio.run(main())