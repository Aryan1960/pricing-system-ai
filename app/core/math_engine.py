"""
Math Engine: Demand modeling, cost calculations, and reward functions.
Handles textile and paper-specific domain parameters.
"""

import numpy as np
from dataclasses import dataclass
from enum import Enum
from typing import Tuple, Dict

class IndustryType(Enum):
    TEXTILE = "textile"
    PAPER = "paper"

@dataclass
class TextileParams:
    """Textile industry multi-factor parameters."""
    yarn_count: str  # e.g., "20s", "30s", "40s"
    blend_type: str  # "100% cotton", "cotton-poly", "pure synthetic"
    yarn_volatility_pct: float  # Daily spot market variance
    machine_utilization: float  # 0.0-1.0, loom efficiency
    power_tariff_per_kwh: float  # INR/kWh (open access vs state grid)
    dead_stock_age_days: int  # Fabric age for liquidation coeff
    regional_festival: str  # "diwali", "wedding", "none"
    base_material_cost_per_unit: float  # INR per meter/kg
    factory_overhead_per_unit: float  # INR per unit
    logistics_cost_per_unit: float  # INR per unit
    min_margin_pct: float  # Minimum acceptable net margin %

@dataclass
class PaperParams:
    """Paper industry multi-factor parameters."""
    gsm_grade: int  # Grams per square meter (80, 120, 200, etc.)
    pulp_blend: str  # "100% chemical", "70% recycled", etc.
    pulp_cost_volatility_pct: float  # Spot market variance
    chemical_surcharge_pct: float  # Caustic soda, chlorine dioxide
    volume_tier: str  # "ltl" (less-than-truckload), "ftl" (full truckload)
    b2b_contract_discount_pct: float  # Continuous volume discount
    back_to_back_volume_units: int  # Units in current contract window
    base_material_cost_per_unit: float  # INR per ream/kg
    factory_overhead_per_unit: float  # INR per unit
    logistics_cost_per_unit: float  # INR per unit
    min_margin_pct: float  # Minimum acceptable net margin %

class DemandCalculator:
    """Computes demand using log-linear regression with seasonal elasticity."""
    
    def __init__(self, base_demand: float, price_elasticity: float, 
                 seasonal_multiplier: float = 1.0):
        """
        Args:
            base_demand: Unit demand at base price (units/period)
            price_elasticity: Elasticity coefficient (typically -0.5 to -4.0)
            seasonal_multiplier: Demand boost factor during peak seasons
        """
        self.base_demand = base_demand
        self.price_elasticity = price_elasticity
        self.seasonal_multiplier = seasonal_multiplier
    
    def compute_demand(self, price: float, base_price: float) -> float:
        """
        Log-linear demand function:
        Demand = Base_Demand * seasonal_mult * (Price/Base_Price)^elasticity
        """
        if price <= 0 or base_price <= 0:
            return 0.0
        
        price_ratio = price / base_price
        demand = (self.base_demand * self.seasonal_multiplier * 
                 (price_ratio ** self.price_elasticity))
        return max(0.0, demand)

class CostCalculator:
    """Aggregates multi-factor costs for textile and paper industries."""
    
    @staticmethod
    def compute_textile_cost(params: TextileParams, units: float) -> Dict[str, float]:
        """
        Detailed textile cost breakdown including machine utilization and power.
        """
        # Raw material cost adjusted for volatility
        volatility_factor = 1.0 + (np.random.normal(0, params.yarn_volatility_pct / 100))
        material_cost = params.base_material_cost_per_unit * volatility_factor
        
        # Machine utilization penalty for underutilized looms
        utilization_penalty = (1.0 - params.machine_utilization) * 0.15
        utilization_cost = params.factory_overhead_per_unit * (1.0 + utilization_penalty)
        
        # Power tariff adjustment
        power_impact = params.power_tariff_per_unit if hasattr(params, 'power_tariff_per_unit') else 0.0
        
        # Dead stock liquidation coefficient (aggressive discount after 60 days)
        liquidation_coeff = 1.0
        if params.dead_stock_age_days > 60:
            liquidation_coeff = 0.85 - (params.dead_stock_age_days - 60) * 0.005
        
        total_per_unit = (material_cost + utilization_cost + 
                         params.logistics_cost_per_unit) * liquidation_coeff
        
        return {
            "material": material_cost * units,
            "overhead": utilization_cost * units,
            "logistics": params.logistics_cost_per_unit * units,
            "total": total_per_unit * units,
            "per_unit": total_per_unit
        }
    
    @staticmethod
    def compute_paper_cost(params: PaperParams, units: float) -> Dict[str, float]:
        """
        Detailed paper cost breakdown including pulp sourcing and volume tiers.
        """
        # Pulp cost adjusted for spot market volatility
        volatility_factor = 1.0 + (np.random.normal(0, params.pulp_cost_volatility_pct / 100))
        material_cost = params.base_material_cost_per_unit * volatility_factor
        
        # Chemical surcharge (caustic soda, chlorine dioxide)
        chemical_cost = material_cost * (params.chemical_surcharge_pct / 100)
        
        # Volume tier freight adjustment
        freight_multiplier = 1.0 if params.volume_tier == "ftl" else 1.15
        logistics_adjusted = params.logistics_cost_per_unit * freight_multiplier
        
        # Back-to-back volume discount application
        volume_discount_applied = params.b2b_contract_discount_pct / 100
        base_per_unit = (material_cost + chemical_cost + params.factory_overhead_per_unit + 
                        logistics_adjusted)
        total_per_unit = base_per_unit * (1.0 - volume_discount_applied)
        
        return {
            "material": material_cost * units,
            "chemical": chemical_cost * units,
            "overhead": params.factory_overhead_per_unit * units,
            "logistics": logistics_adjusted * units,
            "total": total_per_unit * units,
            "per_unit": total_per_unit
        }

class RewardCalculator:
    """Computes reinforcement learning reward signal."""
    
    @staticmethod
    def compute_reward(price: float, demand: float, cost_per_unit: float, 
                      customer_retention_index: float = 1.0) -> float:
        """
        Reward = (Price * Demand - Cost * Demand) * CRI
        
        Args:
            price: Price per unit (INR)
            demand: Computed demand (units)
            cost_per_unit: Cost per unit (INR)
            customer_retention_index: Retention multiplier (0.5-1.2)
        
        Returns:
            Total profit signal weighted by retention.
        """
        revenue = price * demand
        total_cost = cost_per_unit * demand
        profit = revenue - total_cost
        
        # Retention-weighted signal prevents race-to-bottom pricing
        return profit * customer_retention_index

class MarketSimulator:
    """Simulates market environment for RL agent interactions."""
    
    def __init__(self, industry_type: IndustryType, base_price: float, 
                 base_demand: float, price_elasticity: float):
        self.industry_type = industry_type
        self.base_price = base_price
        self.base_demand = base_demand
        self.price_elasticity = price_elasticity
        self.demand_calc = DemandCalculator(base_demand, price_elasticity)
    
    def step(self, price: float, cost_per_unit: float, 
             seasonal_mult: float = 1.0) -> Tuple[float, float, float]:
        """
        Execute one simulation step.
        
        Returns:
            (demand, revenue, profit)
        """
        self.demand_calc.seasonal_multiplier = seasonal_mult
        demand = self.demand_calc.compute_demand(price, self.base_price)
        revenue = price * demand
        total_cost = cost_per_unit * demand
        profit = revenue - total_cost
        
        return demand, revenue, profit
