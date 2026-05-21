# 🏭 Industrial Multi-Agent Dynamic Pricing System

**Production-Ready RL-Based Pricing Optimizer for Indian MSMEs (Textile & Paper)**

---

## 📋 Overview

This system implements a **transparent, multi-agent reinforcement learning framework** for dynamic pricing in small-scale manufacturing. It reconciles cost recovery (Financial Agent), revenue optimization (Market Agent), and fairness (Critic Agent) into a consensus pricing recommendation.

### Key Features

✅ **Three-Agent Debate Architecture**: Financial pragmatist vs. Market opportunist vs. Mediator  
✅ **Industry-Specific Parameters**: Textile yarn counts, paper GSM grades, power tariffs, pulp volatility  
✅ **Transparent Reasoning**: Full text-based agent debate transcript explaining every price decision  
✅ **Advanced Visualizations**: Revenue curves, convergence profiles, metric comparisons  
✅ **Production-Grade UI**: Dark-mode Streamlit dashboard with Vercel/Stripe aesthetics  

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip package manager

### Installation

```bash
# Clone/navigate to project directory
cd pricing_system

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app/ui/dashboard.py
```

The system will open at `http://localhost:8501`

---

## 📊 System Architecture

### Modules

```
pricing_system/
├── app/
│   ├── core/
│   │   └── math_engine.py          # Demand models, cost calculators, reward functions
│   ├── agents/
│   │   └── pricing_agents.py       # Multi-agent debate orchestration
│   └── ui/
│       └── dashboard.py             # Streamlit control center & visualizations
├── requirements.txt
└── README.md
```

### Agent Roles

| Agent | Function | Guardrail |
|-------|----------|-----------|
| **Financial Cost Agent** | Ensures cost recovery, minimum margins | Rejects prices below survival threshold |
| **Market & Seasonality Agent** | Maximizes revenue via elasticity, seasonal peaks | Aggressive discounting during gluts |
| **Auditor/Critic Agent** | Mediates conflict, ensures fairness, generates transcript | Prevents erratic price loops |

---

## 🎯 Textile Industry Parameters

Configure these domain-specific inputs:

- **Yarn Count**: 20s, 30s, 40s, 50s (combed cotton fineness)
- **Blend Type**: 100% Cotton, Cotton-Poly, Synthetic
- **Yarn Volatility**: Daily spot market variance (%)
- **Machine Utilization**: Loom efficiency (30-100%)
- **Power Tariff**: INR/kWh (open access vs state grid)
- **Dead Stock Age**: Days since production (forces aggressive discount >60 days)
- **Festival Season**: Diwali, Wedding, Eid (seasonal demand multipliers)

---

## 📄 Paper Products Parameters

Configure these domain-specific inputs:

- **GSM Grade**: 80, 100, 120, 150, 200 (grams per square meter)
- **Pulp Blend**: 100% Chemical, 70% Recycled, 50/50
- **Pulp Volatility**: Chemical commodity spot variance (%)
- **Volume Tier**: LTL (less-than-truckload) vs FTL (full truckload)
- **Chemical Surcharge**: Caustic soda, chlorine dioxide cost (%)
- **B2B Contract Discount**: Long-term volume discount (%)
- **Contract Volume**: Units in active procurement agreement

---

## 🧮 Mathematical Formulations

### Demand Model (Log-Linear)

```
Demand = Base_Demand × Seasonal_Mult × (Price / Base_Price)^Elasticity
```

- Captures non-linear demand behavior better than linear models
- Elasticity coefficient (-0.5 to -4.0) determines price sensitivity

### Cost Aggregation (Textile)

```
Cost_per_Unit = (Material + Overhead + Logistics) × Liquidation_Coeff
```

- Liquidation coefficient reduces cost pressure after 60 days dead stock
- Machine utilization penalty for underutilized looms

### Cost Aggregation (Paper)

```
Cost_per_Unit = (Material + Chemical + Overhead + Logistics) × (1 - Volume_Discount)
```

- Chemical cost = Material × Chemical_Surcharge%
- Freight multiplier based on consolidation tier

### Reward Function (RL Signal)

```
Reward = (Price × Demand - Cost × Demand) × CRI
```

- **CRI** (Customer Retention Index): Protects long-term CLV
- Prevents race-to-bottom pricing

---

## 📖 How It Works

### Step 1: Configure Industry & Parameters
Select sector (Textile/Paper) and input multi-factor parameters (costs, elasticity, seasonality).

### Step 2: Agent Debate
Three agents independently recommend prices:
- **Financial**: Cost-recovery floor price
- **Market**: Revenue-optimized price
- **Critic**: Synthesizes into consensus, generates transparent reasoning

### Step 3: View Debate Transcript
Read the full agent debate explaining why the price was chosen—not a "black box."

### Step 4: Analyze Visualizations
- **Revenue Curve**: Shows optimal equilibrium point
- **Performance Comparison**: Cost-Plus vs. Multi-Agent gains
- **Metric Grid**: Conversion rate, retention, profitability improvements

### Step 5: Understand the Math
Interactive math reference explains every formula, variable, and hyperparameter.

---

## 🎨 UI/UX Design

**Theme**: Dark-mode slate (#0B0F19) with emerald (#10B981) accents  
**Inspiration**: Vercel, Stripe, Linear design aesthetics  

### Pages

1. **Control Center**: Industrial dashboard for parameter input
2. **Agent Transparency Lounge**: Live debate transcript & reasoning
3. **Interactive Visualizations**: Revenue curves, metric grids, performance charts
4. **Math Help**: Interactive formulas & hyperparameter explanations

---

## 📈 Expected Performance Gains

Based on academic literature:

- **Revenue per Visitor**: +14–21% vs. traditional methods
- **Conversion Rate**: +2–4 percentage points
- **Customer Retention Index**: +5–8% improvement
- **Demand Forecasting Accuracy (MAPE)**: -5–8 percentage points

*Results vary by sector, seasonality, and baseline pricing strategy.*

---

## 🔧 Configuration

### Hyperparameters (in `pricing_agents.py`)

```python
# Agent weighting in critic mediation
cost_weight = 0.6        # Prioritize cost recovery
market_weight = 0.4      # Weight market optimization

# Volatility dampening
price_volatility_penalty = 0.0  # Prevent erratic swings (0.0-0.1)

# Customer retention protection
customer_retention_index = 1.0  # Lower if retention at risk (0.5-1.2)
```

### Q-Learning Parameters (for future RL training)

```python
alpha = 0.1              # Learning rate
gamma = 0.95             # Discount factor
epsilon = 0.2            # Exploration rate
episodes = 500           # Training episodes
```

---

## ⚖️ Ethical & Compliance Considerations

✅ **Transparent Pricing**: Every decision includes explicit agent reasoning  
✅ **Fairness Constraints**: CRI prevents discriminatory price targeting  
✅ **Cost Accountability**: Financial agent prevents predatory margins  
✅ **Retention Focus**: Balances short-term profit with long-term CLV  

---

## 🤝 Contributing

To extend this system:

1. **New Industry**: Add `IndustryParams` dataclass in `math_engine.py`
2. **New Cost Model**: Extend `CostCalculator` with domain-specific logic
3. **New Agent**: Subclass `AgentPosition` and implement in `pricing_agents.py`
4. **New Visualization**: Add Plotly chart to `page_visualizations()`

---

## 📚 References

- Mnih et al. (2015): "Human-level control through deep reinforcement learning"
- Sutton & Barto (2018): "Reinforcement Learning: An Introduction"
- Liu et al. (2019): "Dynamic pricing on e-commerce platform with deep RL"
- Ameli et al. (2025): "Deep RL for Dynamic Pricing in E-Commerce Platforms"

---

## 📧 Support

For issues, suggestions, or domain expertise:
- Review `page_math_help()` for formula explanations
- Check `app/agents/pricing_agents.py` for agent logic
- Test with sample parameters in Control Center

---

**Built for Indian MSMEs. Designed for transparency. Optimized for profit.**

🏭 **Industrial-Grade. Production-Ready. Ethically Aligned.**
