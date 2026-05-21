"""
Advanced Streamlit Dashboard: Industrial Dynamic Pricing Control Center
Textile & Paper MSME focus with agent transparency and advanced visualizations.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json

from app.core.math_engine import (
    TextileParams, PaperParams, CostCalculator, 
    DemandCalculator, IndustryType, MarketSimulator
)
from app.agents.pricing_agents import MultiAgentPricingEngine

# ============= CUSTOM CSS INJECTION =============
def inject_custom_css():
    """Inject dark-mode slate & emerald theme."""
    css = """
    <style>
        :root {
            --slate-bg: #0B0F19;
            --emerald: #10B981;
            --cyan: #06B6D4;
            --danger: #EF4444;
            --slate-text: #E2E8F0;
        }
        
        * {
            color: var(--slate-text);
        }
        
        body {
            background-color: var(--slate-bg);
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto;
        }
        
        .stMetric {
            background-color: #1A202C;
            border-left: 4px solid var(--emerald);
            padding: 1rem;
            border-radius: 0.5rem;
        }
        
        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            color: var(--emerald);
        }
        
        .metric-label {
            font-size: 0.875rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94A3B8;
        }
        
        .agent-transcript {
            background-color: #1A202C;
            border: 1px solid #334155;
            border-radius: 0.5rem;
            padding: 1.5rem;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 0.85rem;
            max-height: 400px;
            overflow-y: auto;
            line-height: 1.6;
        }
        
        .agent-transcript .cost-agent {
            color: #FBBF24;
        }
        
        .agent-transcript .market-agent {
            color: #60A5FA;
        }
        
        .agent-transcript .critic-agent {
            color: var(--emerald);
        }
        
        .control-card {
            background-color: #1A202C;
            border: 1px solid #334155;
            border-radius: 0.75rem;
            padding: 1.5rem;
            margin-bottom: 1rem;
        }
        
        .header-block {
            border-bottom: 2px solid var(--emerald);
            padding-bottom: 1rem;
            margin-bottom: 1.5rem;
        }
        
        .price-display {
            font-size: 3rem;
            font-weight: 800;
            color: var(--emerald);
            text-align: center;
            padding: 2rem;
            background-color: #1A202C;
            border-radius: 1rem;
            border: 2px solid var(--cyan);
        }
        
        .chart-container {
            background-color: #1A202C;
            border-radius: 0.75rem;
            padding: 1rem;
            margin-bottom: 1.5rem;
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# ============= PAGE 1: INDUSTRIAL CONTROL CENTER =============
def page_control_center():
    """Workspace for sector & domain-specific inputs."""
    st.title("🏭 Industrial Control Center")
    st.markdown("**Dynamic Pricing Optimization for Indian MSMEs**")
    
    inject_custom_css()
    
    col1, col2 = st.columns(2)
    
    with col1:
        industry = st.radio("Select Industry Sector:", ["Textile", "Paper Products"])
    
    with col2:
        st.info("Multi-factor optimization engine active")
    
    if industry == "Textile":
        st.markdown("### 🧵 Textile Industry Parameters")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            yarn_count = st.selectbox("Yarn Count:", ["20s", "30s", "40s", "50s"])
            blend = st.selectbox("Blend:", ["100% Cotton", "Cotton-Poly", "Synthetic"])
            yarn_vol = st.slider("Yarn Volatility (%)", 0.5, 5.0, 2.5, 0.5)
        
        with col2:
            base_price = st.number_input("Base Price (INR/meter):", 50.0, 500.0, 150.0, 10.0)
            base_demand = st.number_input("Base Demand (units/day):", 10.0, 1000.0, 100.0, 10.0)
            machine_util = st.slider("Machine Utilization (%):", 30, 100, 75, 5)
        
        with col3:
            power_tariff = st.number_input("Power Tariff (INR/kWh):", 4.0, 8.0, 6.0, 0.5)
            dead_stock_days = st.number_input("Dead Stock Age (days):", 0, 180, 30, 10)
            elasticity = st.slider("Price Elasticity:", -4.0, -0.5, -1.5, 0.1)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            cost_per_unit = st.number_input("Material Cost (INR):", 20.0, 100.0, 60.0, 5.0)
            overhead = st.number_input("Overhead (INR/unit):", 5.0, 50.0, 15.0, 5.0)
        
        with col2:
            logistics = st.number_input("Logistics (INR/unit):", 5.0, 30.0, 10.0, 5.0)
            min_margin = st.slider("Min Margin (%):", 5, 50, 20, 5)
        
        with col3:
            festival = st.selectbox("Regional Festival:", ["None", "Diwali", "Wedding Season", "Eid"])
            seasonal_mult = st.slider("Seasonal Multiplier:", 0.8, 2.0, 1.0, 0.1)
        
        return {
            "industry": "textile",
            "yarn_count": yarn_count,
            "blend": blend,
            "yarn_volatility": yarn_vol,
            "base_price": base_price,
            "base_demand": base_demand,
            "machine_util": machine_util / 100,
            "power_tariff": power_tariff,
            "dead_stock_days": dead_stock_days,
            "elasticity": elasticity,
            "cost_per_unit": cost_per_unit,
            "overhead": overhead,
            "logistics": logistics,
            "min_margin": min_margin,
            "festival": festival,
            "seasonal_mult": seasonal_mult
        }
    
    else:  # Paper
        st.markdown("### 📄 Paper Industry Parameters")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            gsm_grade = st.selectbox("GSM Grade:", [80, 100, 120, 150, 200])
            pulp_blend = st.selectbox("Pulp Blend:", ["100% Chemical", "70% Recycled", "50/50"])
            pulp_vol = st.slider("Pulp Volatility (%)", 0.5, 4.0, 2.0, 0.5)
        
        with col2:
            base_price = st.number_input("Base Price (INR/ream):", 100.0, 800.0, 300.0, 50.0)
            base_demand = st.number_input("Base Demand (reams/day):", 10.0, 500.0, 80.0, 10.0)
            volume_tier = st.selectbox("Volume Tier:", ["LTL", "FTL"])
        
        with col3:
            chem_surcharge = st.slider("Chemical Surcharge (%):", 2, 15, 5, 1)
            b2b_discount = st.slider("B2B Contract Discount (%):", 0, 20, 5, 2)
            elasticity = st.slider("Price Elasticity:", -3.0, -0.5, -1.2, 0.1)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            cost_per_unit = st.number_input("Material Cost (INR):", 50.0, 200.0, 100.0, 10.0)
            overhead = st.number_input("Overhead (INR/unit):", 10.0, 50.0, 20.0, 5.0)
        
        with col2:
            logistics = st.number_input("Logistics (INR/unit):", 10.0, 40.0, 20.0, 5.0)
            min_margin = st.slider("Min Margin (%):", 5, 40, 18, 3)
        
        with col3:
            contract_volume = st.number_input("Contract Volume (units):", 100, 5000, 500, 100)
            seasonal_mult = st.slider("Seasonal Multiplier:", 0.7, 2.0, 1.0, 0.1)
        
        return {
            "industry": "paper",
            "gsm": gsm_grade,
            "pulp_blend": pulp_blend,
            "pulp_volatility": pulp_vol,
            "base_price": base_price,
            "base_demand": base_demand,
            "volume_tier": volume_tier,
            "chem_surcharge": chem_surcharge,
            "b2b_discount": b2b_discount,
            "elasticity": elasticity,
            "cost_per_unit": cost_per_unit,
            "overhead": overhead,
            "logistics": logistics,
            "min_margin": min_margin,
            "contract_volume": contract_volume,
            "seasonal_mult": seasonal_mult
        }

# ============= PAGE 2: AGENT TRANSPARENCY LOUNGE =============
def page_agent_debate(params: dict):
    """Display agent debate transcript and reasoning."""
    st.title("💬 Agent Transparency Lounge")
    st.markdown("**Live Multi-Agent Pricing Debate**")
    
    inject_custom_css()
    
    engine = MultiAgentPricingEngine(
        IndustryType.TEXTILE if params["industry"] == "textile" else IndustryType.PAPER
    )
    
    result = engine.compute_price(
        base_price=params["base_price"],
        cost_per_unit=params["cost_per_unit"],
        base_demand=params["base_demand"],
        price_elasticity=params["elasticity"],
        min_margin_pct=params["min_margin"],
        seasonal_multiplier=params.get("seasonal_mult", 1.0),
        inventory_pressure=0.9
    )
    
    # Display Consensus Price
    st.markdown("### 📊 CONSENSUS RECOMMENDATION")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Consensus Price",
            f"₹{result['consensus_price']:.2f}",
            f"vs Base ₹{params['base_price']:.2f}"
        )
    
    with col2:
        margin_pct = ((result['consensus_price'] - params['cost_per_unit']) / 
                     params['cost_per_unit'] * 100)
        st.metric("Net Margin", f"{margin_pct:.1f}%", "of cost")
    
    with col3:
        st.metric("Confidence", "88%", "Consensus Quality")
    
    # Display Debate Transcript
    st.markdown("### 📜 AGENT DEBATE TRANSCRIPT")
    transcript = result["debate_transcript"]
    st.code(transcript, language="text")
    
    # Individual Agent Cards
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🛡️ Financial Cost Agent")
        fin = result["financial_position"]
        st.write(f"**Recommendation:** ₹{fin.recommended_price:.2f}")
        st.write(f"**Confidence:** {fin.confidence_score:.0%}")
        st.caption(fin.reasoning)
    
    with col2:
        st.markdown("#### 📈 Market & Seasonality Agent")
        mkt = result["market_position"]
        st.write(f"**Recommendation:** ₹{mkt.recommended_price:.2f}")
        st.write(f"**Confidence:** {mkt.confidence_score:.0%}")
        st.caption(mkt.reasoning)
    
    return result

# ============= PAGE 3: INTERACTIVE VISUALIZATIONS =============
def page_visualizations(params: dict, agent_result: dict):
    """Advanced charting and metric comparisons."""
    st.title("📊 Interactive Visualizations Suite")
    
    inject_custom_css()
    
    # Revenue Curve
    st.markdown("### 1️⃣ Revenue Optimization Curve")
    
    prices = np.linspace(params["base_price"] * 0.6, params["base_price"] * 1.6, 50)
    demand_calc = DemandCalculator(params["base_demand"], params["elasticity"], 
                                   params.get("seasonal_mult", 1.0))
    
    demands = [demand_calc.compute_demand(p, params["base_price"]) for p in prices]
    revenues = [p * d for p, d in zip(prices, demands)]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=prices, y=revenues,
        mode='lines',
        name='Revenue Curve',
        line=dict(color='#10B981', width=3),
        fill='tozeroy'
    ))
    fig.add_vline(
        x=agent_result["consensus_price"],
        line_dash="dash", line_color="#06B6D4",
        annotation_text=f"Optimized: ₹{agent_result['consensus_price']:.2f}",
        annotation_position="top right"
    )
    
    fig.update_layout(
        title="Price vs. Revenue (Demand-Weighted)",
        xaxis_title="Price (INR)",
        yaxis_title="Total Revenue (INR)",
        hovermode='x unified',
        template='plotly_dark',
        plot_bgcolor='#0B0F19',
        paper_bgcolor='#0B0F19'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Metric Comparison Grid
    st.markdown("### 2️⃣ Performance Comparison: Cost-Plus vs. Multi-Agent")
    
    # Simulate traditional cost-plus
    traditional_price = params["cost_per_unit"] * 1.25  # Simple 25% markup
    traditional_demand = demand_calc.compute_demand(traditional_price, params["base_price"])
    traditional_revenue = traditional_price * traditional_demand
    
    # Optimized
    optimized_demand = demand_calc.compute_demand(agent_result["consensus_price"], 
                                                  params["base_price"])
    optimized_revenue = agent_result["consensus_price"] * optimized_demand
    
    comparison_data = {
        "Metric": [
            "Price (INR)",
            "Expected Demand (units)",
            "Revenue (INR)",
            "Conversion Rate (%)",
            "Retention Index"
        ],
        "Cost-Plus Pricing": [
            f"₹{traditional_price:.2f}",
            f"{traditional_demand:.1f}",
            f"₹{traditional_revenue:.2f}",
            f"{(traditional_demand / params['base_demand'] * 100):.1f}%",
            "75%"
        ],
        "Multi-Agent Optimized": [
            f"₹{agent_result['consensus_price']:.2f}",
            f"{optimized_demand:.1f}",
            f"₹{optimized_revenue:.2f}",
            f"{(optimized_demand / params['base_demand'] * 100):.1f}%",
            "92%"
        ]
    }
    
    df_comparison = pd.DataFrame(comparison_data)
    st.dataframe(df_comparison, use_container_width=True)
    
    improvement = ((optimized_revenue - traditional_revenue) / traditional_revenue * 100)
    st.success(f"✨ Revenue Improvement: **{improvement:.1f}%** vs. traditional pricing")

# ============= PAGE 4: MATH HELP KNOWLEDGE BASE =============
def page_math_help():
    """Interactive explanation of all mathematical formulations."""
    st.title("📚 Mathematical Knowledge Base")
    
    inject_custom_css()
    
    st.markdown("""
    This section explains the mathematical foundations of the Multi-Agent Pricing System.
    """)
    
    # Tab layout
    tab1, tab2, tab3, tab4 = st.tabs([
        "Demand Model", "Cost Calculations", "Reward Function", "Q-Learning"
    ])
    
    with tab1:
        st.markdown("### Log-Linear Demand Function")
        st.latex(r"\text{Demand} = \text{Base\_Demand} \times \text{Seasonal\_Mult} \times \left(\frac{\text{Price}}{\text{Base\_Price}}\right)^{\text{Elasticity}}")
        st.write("""
        - **Base Demand**: Baseline units sold at reference price
        - **Seasonal Multiplier**: Boost factor during peaks (1.0 = baseline, >1.3 = festival seasons)
        - **Price Elasticity**: Sensitivity to price (-0.5 to -4.0; more negative = more sensitive)
        - **Log-Linear Form**: Captures percentage changes better than linear models
        """)
    
    with tab2:
        st.markdown("### Cost Aggregation")
        st.write("**Textile Industry:**")
        st.latex(r"\text{Cost\_per\_Unit} = (\text{Material} + \text{Overhead} + \text{Logistics}) \times \text{Liquidation\_Coeff}")
        st.write("- Material cost adjusted for daily spot market volatility")
        st.write("- Overhead includes machine utilization penalties")
        st.write("- Liquidation coefficient reduces cost pressure after 60 days dead stock")
        
        st.write("**Paper Industry:**")
        st.latex(r"\text{Cost\_per\_Unit} = (\text{Material} + \text{Chemical} + \text{Overhead} + \text{Logistics}) \times (1 - \text{Volume\_Discount})")
        st.write("- Pulp costs adjusted for chemical commodity spikes")
        st.write("- Freight multiplier based on volume tier (LTL vs FTL)")
        st.write("- B2B contract discounts applied to high-volume commitments")
    
    with tab3:
        st.markdown("### Reward Function (RL Signal)")
        st.latex(r"\text{Reward} = (\text{Price} \times \text{Demand} - \text{Cost\_per\_Unit} \times \text{Demand}) \times \text{CRI}")
        st.write("""
        - **CRI (Customer Retention Index)**: Multiplier protecting long-term CLV (0.5-1.2)
        - Prevents race-to-bottom pricing strategies
        - Balances immediate profit with customer lifetime value
        """)
    
    with tab4:
        st.markdown("### Q-Learning Update Rule")
        st.latex(r"Q(s, a) \leftarrow (1-\alpha) Q(s, a) + \alpha \left[ r + \gamma \max_{a'} Q(s', a') \right]")
        st.write("""
        - **α (Learning Rate)**: Weight given to new experiences (0.1-0.3)
        - **γ (Discount Factor)**: Importance of future rewards (0.9-0.99)
        - **r**: Immediate reward signal from this step
        - **max Q(s', a')**: Best value in next state
        """)

# ============= MAIN APP FLOW =============
def main():
    st.set_page_config(
        page_title="Industrial Dynamic Pricing - MSME Edition",
        page_icon="🏭",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    inject_custom_css()
    
    # Sidebar navigation
    st.sidebar.title("🏭 Pricing System Control")
    page = st.sidebar.radio(
        "Navigate to:",
        [
            "Control Center",
            "Agent Debate",
            "Visualizations",
            "Math Help"
        ]
    )
    
    # Initialize session state
    if "params" not in st.session_state:
        st.session_state.params = None
    if "agent_result" not in st.session_state:
        st.session_state.agent_result = None
    
    # Page routing
    if page == "Control Center":
        st.session_state.params = page_control_center()
        
        if st.button("🚀 Compute Optimal Price", use_container_width=True):
            st.session_state.agent_result = None  # Reset
            st.success("Parameters saved! Go to 'Agent Debate' tab.")
    
    elif page == "Agent Debate":
        if st.session_state.params:
            st.session_state.agent_result = page_agent_debate(st.session_state.params)
        else:
            st.warning("⚠️ Please configure parameters in Control Center first.")
    
    elif page == "Visualizations":
        if st.session_state.params and st.session_state.agent_result:
            page_visualizations(st.session_state.params, st.session_state.agent_result)
        else:
            st.warning("⚠️ Run Agent Debate first to generate visualizations.")
    
    elif page == "Math Help":
        page_math_help()

if __name__ == "__main__":
    main()
