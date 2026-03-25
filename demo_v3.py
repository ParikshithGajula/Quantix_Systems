"""
Quantix v3 — Verification Demo
Runs the full 9-stage pipeline with simulated fallback events.
"""
from __future__ import annotations
import asyncio
import logging
import json
from datetime import datetime

from orchestrator.pipeline import QuantixPipeline
from models.schemas import (
    RouteInput, SupplyChainInput, CostInput, NodeMetadata,
    RoadCondition, WeatherCondition, VehicleType
)
from events.event_types import EventType, EventSeverity, QuantixEvent

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("QuantixDemo")

async def run_demo():
    logger.info("🚀 Starting Quantix v3 Verification Demo")
    
    # 1. Define Dummy Inputs
    nodes = ["Depot", "A", "B", "C", "D"]
    edges = [
        ("Depot", "A", 120.0), ("A", "B", 85.0), ("B", "C", 210.0), 
        ("C", "D", 45.0), ("D", "Depot", 180.0), ("A", "C", 300.0)
    ]
    
    ri = RouteInput(
        nodes=nodes,
        edges=edges,
        traffic_scores={"A": 0.2, "B": 0.6, "C": 0.4, "D": 0.7},
        weather_scores={"A": 0.1, "B": 0.8, "C": 0.3, "D": 0.5},
        depot="Depot",
        current_weather=WeatherCondition.HEAVY_RAIN,
        node_metadata={
            "B": NodeMetadata(node_id="B", road_condition=RoadCondition.GRAVEL, urban=False),
            "D": NodeMetadata(node_id="D", is_bridge=True)
        },
        delivery_deadlines={"C": 12.0}
    )
    
    sc = SupplyChainInput(
        suppliers=["Vendor_X", "Vendor_Y"],
        supplier_reliability={"Vendor_X": 0.9, "Vendor_Y": 0.5},
        warehouse_stock={"Vendor_X": 500, "Vendor_Y": 50},
        demand_forecasts={"A": 100, "B": 100, "C": 100, "D": 100}
    )
    
    ci = CostInput(
        fuel_cost_per_km=1.2,
        driver_cost_per_hour=45.0,
        warehouse_cost_per_day=200.0,
        num_trucks=3,
        truck_capacity=250.0,
        delivery_loads={"A": 50, "B": 50, "C": 50, "D": 50},
        route_distances={f"{u}→{v}": d for u,v,d in edges}
    )

    # 2. Define Initial Real-World Events (Simulated Incident)
    initial_events = [
        QuantixEvent(
            event_type=EventType.HEAVY_RAIN_DETECTED,
            source_agent="ExternalSensor",
            severity=EventSeverity.WARNING,
            payload={"intensity": "heavy"},
            affected_nodes=["B"],
            affected_edges=["A→B"],
            message="Heavy rain reported over gravel segment B"
        )
    ]

    # 3. Execute Pipeline
    pipeline = QuantixPipeline()
    state = await pipeline.run(ri, sc, ci, initial_events)

    # 4. Results Summary
    if state.status == "completed":
        logger.info("✅ Pipeline Completed Successfully!")
        report = state.executive_report
        print("\n" + "="*50)
        print("          EXECUTIVE SUMMARY")
        print("="*50)
        print(f"Summary: {report.executive_summary}")
        print("\nKey Findings:")
        for f in report.key_findings:
            print(f"  - {f}")
        print("\nStrategic Actions:")
        for a in report.strategic_recommendations:
            print(f"  - {a}")
        print("\nROI Highlights:")
        print(f"  - Cost Reduction: {report.optimization_highlights['reduction']}%")
        print(f"  - Annual Savings: ${report.optimization_highlights['savings']:,.2f}")
        print("="*50)
    else:
        logger.error(f"❌ Pipeline Failed: {state.errors}")

if __name__ == "__main__":
    asyncio.run(run_demo())
