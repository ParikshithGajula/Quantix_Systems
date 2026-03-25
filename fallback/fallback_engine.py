"""
Quantix v3 — Real-World Fallback Engine
Central decision engine that processes events from the bus and
triggers appropriate fallback strategies with cascading responses.

Fallback Scenarios Handled:
  1. Heavy Rain → mud route detection → prefer paved alternatives
  2. Mud Route → vehicle stuck risk → switch to lighter vehicle
  3. Vehicle Stuck → route blocked → full reroute cascade
  4. Flood Zone → bridge closure → maximum detour
  5. Snowstorm → visibility zero → ground stop + warehouse hold
  6. Congestion Spike → demand on alternate → load balance
  7. Truck Breakdown → fleet rebalance → demand reallocation
  8. Supplier Failure → alt supplier + stockout mitigation
  9. Driver Unavailable → automated re-slot
 10. Accident + Rain → compounded risk → quantum re-solve
"""
from __future__ import annotations
import logging
from typing import Any, Dict, List, Optional, Tuple

from events.event_bus import AgentEventBus
from events.event_types import EventType, EventSeverity, QuantixEvent

logger = logging.getLogger("quantix.FallbackEngine")


# ── Fallback Strategy Definitions ────────────────────────────

FALLBACK_STRATEGIES = {
    "alternate_route": {
        "description": "Reroute via next-best path avoiding blocked segments",
        "cost_penalty_pct": 12.0,
        "time_penalty_pct": 18.0,
        "triggers": [EventType.ROUTE_BLOCKED, EventType.VEHICLE_STUCK, EventType.ROAD_CLOSED],
    },
    "lighter_vehicle": {
        "description": "Swap heavy truck with smaller van on mud/unstable surfaces",
        "cost_penalty_pct": 8.0,
        "time_penalty_pct": 10.0,
        "triggers": [EventType.MUD_ROUTE_DETECTED, EventType.HEAVY_RAIN_DETECTED],
    },
    "split_load": {
        "description": "Divide overloaded truck payload across two smaller vehicles",
        "cost_penalty_pct": 15.0,
        "time_penalty_pct": 5.0,
        "triggers": [EventType.TRUCK_OVERLOADED, EventType.MUD_ROUTE_DETECTED],
    },
    "warehouse_hold": {
        "description": "Stage cargo at nearest safe warehouse until conditions clear",
        "cost_penalty_pct": 20.0,
        "time_penalty_pct": 40.0,
        "triggers": [EventType.SNOWSTORM_DETECTED, EventType.FLOOD_ZONE_DETECTED],
    },
    "alternate_supplier": {
        "description": "Switch to backup supplier from approved vendor list",
        "cost_penalty_pct": 10.0,
        "time_penalty_pct": 15.0,
        "triggers": [EventType.SUPPLIER_FAILURE, EventType.STOCK_SHORTAGE],
    },
    "fleet_rebalance": {
        "description": "Redistribute deliveries from broken/stuck truck to active fleet",
        "cost_penalty_pct": 5.0,
        "time_penalty_pct": 12.0,
        "triggers": [EventType.TRUCK_BREAKDOWN, EventType.DRIVER_UNAVAILABLE],
    },
    "night_window": {
        "description": "Delay delivery to off-peak night window to avoid traffic/weather",
        "cost_penalty_pct": 3.0,
        "time_penalty_pct": 25.0,
        "triggers": [EventType.CONGESTION_SPIKE, EventType.ACCIDENT_REPORTED],
    },
    "quantum_reoptimize": {
        "description": "Trigger full QUBO re-solve with updated blocked constraints",
        "cost_penalty_pct": 0.0,
        "time_penalty_pct": 2.0,    # small overhead for re-solve
        "triggers": [EventType.FALLBACK_ACTIVATED],
    },
}

# Real-world scenario chains: one event triggers the next check
SCENARIO_CHAINS: List[Tuple[EventType, EventType, float, str]] = [
    # (trigger_event, consequence_event, probability, message)
    (EventType.HEAVY_RAIN_DETECTED,  EventType.MUD_ROUTE_DETECTED,   0.72, "Heavy rain softens unpaved road surfaces → mud risk elevated"),
    (EventType.MUD_ROUTE_DETECTED,   EventType.VEHICLE_STUCK,         0.35, "Mud accumulation on road creates vehicle-stuck scenario"),
    (EventType.VEHICLE_STUCK,        EventType.ROUTE_BLOCKED,         0.90, "Stuck heavy vehicle blocks single-lane road — full closure"),
    (EventType.ROUTE_BLOCKED,        EventType.CONGESTION_SPIKE,      0.85, "Blocked primary route → traffic diverts → congestion spike"),
    (EventType.FLOOD_ZONE_DETECTED,  EventType.ROAD_CLOSED,           0.95, "Flood zone crossing forces bridge/road closure"),
    (EventType.SNOWSTORM_DETECTED,   EventType.VEHICLE_STUCK,         0.40, "Snow/ice causes heavy vehicle to lose traction and stop"),
    (EventType.HIGH_WIND_DETECTED,   EventType.TRUCK_OVERLOADED,      0.30, "High wind creates instability risk for tall/overloaded trucks"),
    (EventType.ACCIDENT_REPORTED,    EventType.CONGESTION_SPIKE,      0.88, "Traffic accident causes cascading congestion on alternate routes"),
    (EventType.CONGESTION_SPIKE,     EventType.DEMAND_SURGE,          0.40, "Congestion delays → urgent re-order demands spike at destination"),
    (EventType.SUPPLIER_FAILURE,     EventType.STOCK_SHORTAGE,        0.75, "Supplier failure propagates to stockout at dependent warehouses"),
    (EventType.TRUCK_BREAKDOWN,      EventType.DRIVER_UNAVAILABLE,    0.60, "Breakdown forces driver to wait for recovery — unavailable for slot"),
]


class FallbackEngine:
    """
    Processes bus events, runs scenario chain simulation, and
    returns a structured fallback plan for the optimizer.
    """

    def __init__(self, bus: AgentEventBus):
        self.bus = bus
        self._applied: List[str] = []
        self._penalties: Dict[str, float] = {}   # node/edge → cost multiplier
        self._blocked_for_qubo: set = set()       # edges to hard-block in QUBO

    async def process_and_cascade(
        self,
        initial_events: List[QuantixEvent],
    ) -> "FallbackPlan":
        """
        1. Ingest initial real-world events
        2. Run scenario chain simulation (cascading consequences)
        3. Select appropriate fallback strategies
        4. Return structured FallbackPlan
        """
        logger.info(f"FallbackEngine: processing {len(initial_events)} seed event(s)")

        # Step 1: publish initial events
        for ev in initial_events:
            await self.bus.publish(ev)

        # Step 2: simulate cascading consequences
        cascade_events = await self._run_scenario_chains()
        for ev in cascade_events:
            await self.bus.publish(ev)

        # Step 3: select strategies
        strategies = self._select_strategies()

        # Step 4: build penalty map
        penalty_map = self._build_penalty_map()

        # Step 5: compose plan
        all_events = self.bus.get_all_events()
        plan = FallbackPlan(
            applied_strategies=strategies,
            blocked_edges=list(self.bus.get_blocked_edges()),
            blocked_nodes=list(self.bus.get_blocked_nodes()),
            penalty_map=penalty_map,
            event_log=[str(e) for e in all_events],
            total_cost_penalty_pct=sum(
                FALLBACK_STRATEGIES.get(s, {}).get("cost_penalty_pct", 0)
                for s in strategies
            ),
            total_time_penalty_pct=sum(
                FALLBACK_STRATEGIES.get(s, {}).get("time_penalty_pct", 0)
                for s in strategies
            ),
            requires_quantum_reoptimize=len(self.bus.get_blocked_edges()) > 0,
            summary=self._build_summary(strategies, all_events),
        )

        logger.info(f"FallbackEngine: plan complete — {len(strategies)} strategies, "
                    f"{len(plan.blocked_edges)} blocked edges")
        return plan

    async def _run_scenario_chains(self) -> List[QuantixEvent]:
        """Check each known event for downstream consequences."""
        import random
        cascaded = []
        seen_types = {e.event_type for e in self.bus.get_all_events()}

        for trigger, consequence, prob, msg in SCENARIO_CHAINS:
            if trigger in seen_types and consequence not in seen_types:
                # Deterministic based on event count (reproducible)
                seed = len(self.bus.get_all_events()) + hash(trigger.value)
                rng = random.Random(seed)
                if rng.random() < prob:
                    source_events = self.bus.get_events_by_type(trigger)
                    affected_edges = []
                    affected_nodes = []
                    for ev in source_events:
                        affected_edges.extend(ev.affected_edges)
                        affected_nodes.extend(ev.affected_nodes)

                    severity = (
                        EventSeverity.CRITICAL if prob > 0.8
                        else EventSeverity.WARNING
                    )
                    cascade_ev = QuantixEvent(
                        event_type=consequence,
                        source_agent="FallbackEngine:Cascade",
                        severity=severity,
                        payload={"probability": prob, "chain_from": trigger.value},
                        affected_edges=affected_edges[:3],
                        affected_nodes=affected_nodes[:3],
                        requires_fallback=severity == EventSeverity.CRITICAL,
                        fallback_strategy=self._strategy_for(consequence),
                        message=msg,
                    )
                    cascaded.append(cascade_ev)
                    seen_types.add(consequence)
                    logger.info(f"  ⛓  CASCADE: {trigger.value} → {consequence.value} "
                                f"(p={prob:.0%}): {msg}")

        return cascaded

    def _strategy_for(self, event_type: EventType) -> Optional[str]:
        for name, cfg in FALLBACK_STRATEGIES.items():
            if event_type in cfg["triggers"]:
                return name
        return None

    def _select_strategies(self) -> List[str]:
        seen_strategies: set = set()
        result: List[str] = []
        for event in self.bus.get_all_events():
            strategy = self._strategy_for(event.event_type)
            if strategy and strategy not in seen_strategies:
                seen_strategies.add(strategy)
                result.append(strategy)
                self._applied.append(strategy)
        if self.bus.has_critical_events() and "quantum_reoptimize" not in seen_strategies:
            result.append("quantum_reoptimize")
        return result

    def _build_penalty_map(self) -> Dict[str, float]:
        penalties: Dict[str, float] = {}
        for edge in self.bus.get_blocked_edges():
            penalties[edge] = 9999.0   # effectively hard-blocks in QUBO
        for ev in self.bus.get_events_by_severity(EventSeverity.WARNING):
            for edge in ev.affected_edges:
                penalties[edge] = max(penalties.get(edge, 1.0), 2.5)
        for ev in self.bus.get_events_by_severity(EventSeverity.CRITICAL):
            for edge in ev.affected_edges:
                penalties[edge] = max(penalties.get(edge, 1.0), 5.0)
        return penalties

    def _build_summary(self, strategies: List[str], events: List[QuantixEvent]) -> str:
        critical = sum(1 for e in events if e.severity == EventSeverity.CRITICAL)
        warnings = sum(1 for e in events if e.severity == EventSeverity.WARNING)
        return (
            f"Processed {len(events)} events ({critical} critical, {warnings} warnings). "
            f"Applied {len(strategies)} fallback strategies: {', '.join(strategies) or 'none'}. "
            f"Blocked {len(self.bus.get_blocked_edges())} edges, "
            f"{len(self.bus.get_blocked_nodes())} nodes."
        )


class FallbackPlan:
    """Structured output from the FallbackEngine, injected into QuantixState."""

    def __init__(
        self,
        applied_strategies: List[str],
        blocked_edges: List[str],
        blocked_nodes: List[str],
        penalty_map: Dict[str, float],
        event_log: List[str],
        total_cost_penalty_pct: float,
        total_time_penalty_pct: float,
        requires_quantum_reoptimize: bool,
        summary: str,
    ):
        self.applied_strategies = applied_strategies
        self.blocked_edges = blocked_edges
        self.blocked_nodes = blocked_nodes
        self.penalty_map = penalty_map
        self.event_log = event_log
        self.total_cost_penalty_pct = total_cost_penalty_pct
        self.total_time_penalty_pct = total_time_penalty_pct
        self.requires_quantum_reoptimize = requires_quantum_reoptimize
        self.summary = summary

    def to_dict(self) -> Dict[str, Any]:
        return {
            "applied_strategies": self.applied_strategies,
            "blocked_edges": self.blocked_edges,
            "blocked_nodes": self.blocked_nodes,
            "penalty_map": self.penalty_map,
            "event_log": self.event_log,
            "total_cost_penalty_pct": self.total_cost_penalty_pct,
            "total_time_penalty_pct": self.total_time_penalty_pct,
            "requires_quantum_reoptimize": self.requires_quantum_reoptimize,
            "summary": self.summary,
        }
