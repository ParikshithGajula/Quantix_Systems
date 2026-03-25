"""
Quantix — Layer 1: Supply Chain Risk Agent
Analyzes supplier reliability and inventory disruptions.
"""
from __future__ import annotations
from typing import Dict, List

from models.schemas import SupplyChainInput, SupplyChainRiskOutput, RiskLevel
from utils.helpers import get_logger, timed, log_agent_output, score_to_risk_level

logger = get_logger("SupplyChainAgent")


class SupplyChainRiskAgent:
    """Assesses supplier reliability and stockout risks."""

    @timed("SupplyChainAgent")
    async def run(self, input_data: SupplyChainInput) -> SupplyChainRiskOutput:
        logger.info(f"Analyzing supply chain risk for {len(input_data.suppliers)} suppliers")

        vulnerable = []
        stockout_risk = {}

        for supplier in input_data.suppliers:
            reliability = input_data.supplier_reliability.get(supplier, 0.9)
            if reliability < 0.7:
                vulnerable.append(supplier)

        score = 0.0
        if input_data.suppliers:
            avg_rel = sum(input_data.supplier_reliability.values()) / len(input_data.suppliers)
            score = 1.0 - avg_rel

        output = SupplyChainRiskOutput(
            supply_chain_risk_score=round(score, 3),
            risk_level=RiskLevel[score_to_risk_level(score)],
            vulnerable_suppliers=vulnerable,
            stockout_risk=stockout_risk,
            optimization_constraints={
                "preferred_suppliers": [s for s in input_data.suppliers if s not in vulnerable]
            },
            analysis_summary=f"Supply chain risk score: {score:.2f}. Vulnerable suppliers: {len(vulnerable)}."
        )

        log_agent_output("SupplyChainAgent", output)
        return output
