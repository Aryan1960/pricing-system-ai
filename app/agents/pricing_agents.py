"""
Multi-Agent Pricing Engine: Textile & Paper Industry Agents
Implements Financial Cost Agent, Market Agent, and Mediator Agent with explicit reasoning.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Tuple
import json
from datetime import datetime
from app.core.math_engine import (
    TextileParams, PaperParams, CostCalculator, 
    DemandCalculator, RewardCalculator, IndustryType
)

@dataclass
class AgentPosition:
    """Represents an agent's recommendation with reasoning."""
    agent_name: str
    recommended_price: float
    reasoning: str
    confidence_score: float  # 0.0-1.0
    key_metrics: Dict[str, float]

class FinancialCostAgent:
    """The Pragmatist: Ensures cost recovery and minimum margins."""
    
    def __init__(self, industry_type: IndustryType):
        self.industry_type = industry_type
        self.name = "Financial Cost Agent (The Pragmatist)"
    
    def evaluate(self, base_price: float, cost_per_unit: float, 
                min_margin_pct: float, current_price: float = None) -> AgentPosition:
        """
        Evaluates price from pure cost-recovery perspective.
        Rejects any price below safety margin.
        """
        min_acceptable_price = cost_per_unit * (1 + min_margin_pct / 100)
        
        # If current price is viable, maintain it; else jump to minimum
        if current_price and current_price >= min_acceptable_price:
            recommended = current_price
            margin_status = f"Current price (INR {current_price:.2f}) exceeds safety threshold"
        else:
            recommended = min_acceptable_price
            margin_status = f"Current price below safety margin; recommend INR {recommended:.2f}"
        
        actual_margin = ((recommended - cost_per_unit) / cost_per_unit) * 100
        
        reasoning = (
            f"Cost per unit: INR {cost_per_unit:.2f} | "
            f"Minimum margin target: {min_margin_pct}% | "
            f"{margin_status} | "
            f"Actual margin at recommendation: {actual_margin:.1f}%"
        )
        
        metrics = {
            "cost_per_unit": cost_per_unit,
            "min_acceptable_price": min_acceptable_price,
            "margin_percentage": actual_margin,
            "survival_guardrail_active": 1.0 if recommended == min_acceptable_price else 0.0
        }
        
        return AgentPosition(
            agent_name=self.name,
            recommended_price=recommended,
            reasoning=reasoning,
            confidence_score=0.95,  # High confidence in cost recovery
            key_metrics=metrics
        )

class MarketAndSeasonalityAgent:
    """The Opportunist: Maximizes revenue via elasticity and seasonality."""
    
    def __init__(self, industry_type: IndustryType):
        self.industry_type = industry_type
        self.name = "Market & Seasonality Agent (The Opportunist)"
    
    def evaluate(self, base_price: float, base_demand: float, 
                price_elasticity: float, cost_per_unit: float,
                seasonal_multiplier: float = 1.0,
                competitor_price: float = None, inventory_pressure: float = 1.0) -> AgentPosition:
        """
        Evaluates price via demand elasticity and seasonal peaks.
        Pushes for higher margins during peak, aggressive discounts during gluts.
        
        Args:
            cost_per_unit: Cost per unit (INR) — needed so this agent optimizes
                PROFIT, not raw revenue. (Previously missing: for elastic demand
                i.e. |price_elasticity| > 1, price*demand has no interior maximum
                and is monotonically decreasing, so a revenue-only search always
                collapses to the grid's lower bound regardless of cost.)
            seasonal_multiplier: Demand boost during festivals/peaks (1.0 = baseline)
            competitor_price: Competitor's current price (if known)
            inventory_pressure: Pressure to clear stock (1.0 = normal, <1.0 = urgency)
        """
        demand_calc = DemandCalculator(base_demand, price_elasticity, seasonal_multiplier)
        
        # Compute profit-optimizing price via grid search
        best_price = base_price
        best_profit = float("-inf")
        
        for test_price in np.arange(base_price * 0.7, base_price * 1.5, base_price * 0.02):
            test_demand = demand_calc.compute_demand(test_price, base_price)
            test_profit = (test_price - cost_per_unit) * test_demand
            if test_profit > best_profit:
                best_profit = test_profit
                best_price = test_price
        
        # Adjust for inventory pressure
        if inventory_pressure < 0.8:
            best_price *= 0.95  # Aggressive discount if overstocked
        
        # Competitive signaling: undercut slightly if competitor lower
        if competitor_price and competitor_price < best_price:
            best_price = competitor_price * 0.98
        
        # During peak season, push margins higher
        if seasonal_multiplier > 1.3:
            best_price *= 1.1
        
        test_demand = demand_calc.compute_demand(best_price, base_price)
        revenue_at_recommended = best_price * test_demand
        profit_at_recommended = (best_price - cost_per_unit) * test_demand
        
        reasoning = (
            f"Base price: INR {base_price:.2f} | Elasticity: {price_elasticity:.2f} | "
            f"Seasonal multiplier: {seasonal_multiplier:.2f}x | "
            f"Inventory pressure: {inventory_pressure:.2f} | "
            f"Profit-optimized price: INR {best_price:.2f} | "
            f"Expected revenue: INR {revenue_at_recommended:.2f} | "
            f"Expected profit: INR {profit_at_recommended:.2f} | "
            f"Expected demand: {test_demand:.1f} units"
        )
        
        metrics = {
            "optimized_price": best_price,
            "expected_revenue": revenue_at_recommended,
            "expected_profit": profit_at_recommended,
            "expected_demand": test_demand,
            "seasonal_multiplier": seasonal_multiplier,
            "elasticity_coefficient": price_elasticity
        }
        
        return AgentPosition(
            agent_name=self.name,
            recommended_price=best_price,
            reasoning=reasoning,
            confidence_score=0.80 if seasonal_multiplier > 1.2 else 0.75,
            key_metrics=metrics
        )

class AuditorCriticAgent:
    """The Mediator: Reconciles agent positions, ensures fairness and stability."""
    
    def __init__(self):
        self.name = "Auditor/Critic Agent (The Mediator)"
    
    def mediate(self, financial_position: AgentPosition, 
               market_position: AgentPosition,
               customer_retention_index: float = 1.0,
               price_volatility_penalty: float = 0.0) -> Tuple[AgentPosition, str]:
        """
        Synthesizes financial and market positions into consensus recommendation.
        
        Args:
            financial_position: Cost agent's stance
            market_position: Market agent's stance
            customer_retention_index: Customer loyalty indicator (0.5-1.2)
            price_volatility_penalty: Penalty for excessive price changes (0.0-0.1)
        
        Returns:
            (Final AgentPosition, Transparent transcript of debate)
        """
        # Weighted average: prioritize cost agent during trough, market agent during peak
        cost_weight = 0.6
        market_weight = 0.4
        
        consensus_price = (
            financial_position.recommended_price * cost_weight +
            market_position.recommended_price * market_weight
        )
        
        # Smooth volatility: avoid extreme swings
        volatility_dampening = 1.0 - price_volatility_penalty
        consensus_price *= volatility_dampening
        
        # Apply retention index: lower prices slightly if retention at risk
        if customer_retention_index < 0.9:
            consensus_price *= 0.97
        
        # Build transparent debate transcript
        transcript = self._build_debate_transcript(
            financial_position, market_position, 
            consensus_price, customer_retention_index
        )
        
        final_metrics = {
            "consensus_price": consensus_price,
            "cost_agent_recommendation": financial_position.recommended_price,
            "market_agent_recommendation": market_position.recommended_price,
            "retention_index": customer_retention_index,
            "volatility_penalty": price_volatility_penalty
        }
        
        final_position = AgentPosition(
            agent_name=self.name,
            recommended_price=consensus_price,
            reasoning=f"Consensus reached: {transcript}",
            confidence_score=0.88,
            key_metrics=final_metrics
        )
        
        return final_position, transcript
    
    def _build_debate_transcript(self, financial: AgentPosition, 
                                market: AgentPosition, 
                                consensus: float, cri: float) -> str:
        """Generates human-readable debate narrative."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        transcript = f"""
[{timestamp}] AGENT DEBATE TRANSCRIPT
================================

[FINANCIAL COST AGENT]: 
  Recommendation: INR {financial.recommended_price:.2f}
  Reasoning: {financial.reasoning}
  Confidence: {financial.confidence_score:.0%}

[MARKET & SEASONALITY AGENT]:
  Recommendation: INR {market.recommended_price:.2f}
  Reasoning: {market.reasoning}
  Confidence: {market.confidence_score:.0%}

[AUDITOR/CRITIC AGENT ANALYSIS]:
  Financial agent prioritizes survival with {financial.recommended_price:.2f} INR floor.
  Market agent targets revenue optimization at {market.recommended_price:.2f} INR.
  
  Synthesis: Weighted consensus (60% cost, 40% market) yields INR {consensus:.2f}.
  Customer retention index at {cri:.2f} suggests {"price stability" if cri > 0.95 else "strategic discount opportunity"}.
  
  CONSENSUS PRICE: INR {consensus:.2f}
  Rationale: Balances immediate profitability with long-term customer lifetime value.
================================
"""
        return transcript

import numpy as np

class MultiAgentPricingEngine:
    """Orchestrates three-agent debate for final pricing decision."""
    
    def __init__(self, industry_type: IndustryType):
        self.industry_type = industry_type
        self.financial_agent = FinancialCostAgent(industry_type)
        self.market_agent = MarketAndSeasonalityAgent(industry_type)
        self.critic_agent = AuditorCriticAgent()
        self.decision_history = []
    
    def compute_price(self, base_price: float, cost_per_unit: float,
                     base_demand: float, price_elasticity: float,
                     min_margin_pct: float, seasonal_multiplier: float = 1.0,
                     competitor_price: float = None, 
                     inventory_pressure: float = 1.0,
                     customer_retention_index: float = 1.0) -> Dict:
        """
        Execute full multi-agent pricing debate.
        
        Returns dict with consensus price, agent positions, and full transcript.
        """
        # Stage 1: Individual agent evaluations
        financial_pos = self.financial_agent.evaluate(
            base_price, cost_per_unit, min_margin_pct
        )
        
        market_pos = self.market_agent.evaluate(
            base_price, base_demand, price_elasticity, cost_per_unit,
            seasonal_multiplier, competitor_price, inventory_pressure
        )
        
        # Stage 2: Mediator reconciliation
        critic_pos, debate_transcript = self.critic_agent.mediate(
            financial_pos, market_pos, customer_retention_index
        )
        
        result = {
            "consensus_price": critic_pos.recommended_price,
            "financial_position": financial_pos,
            "market_position": market_pos,
            "critic_position": critic_pos,
            "debate_transcript": debate_transcript,
            "timestamp": datetime.now().isoformat()
        }
        
        self.decision_history.append(result)
        return result
