# scripts/generate_charts.py
"""
Script for generating charts for documentation.
Generates 3 PNG charts:
1. Portfolio loss distribution
2. Comparison of 3 VaR methods
3. Portfolio structure
"""
import sys
import os
from pathlib import Path

# Add main directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from app.services.simulation import (
    load_market_data,
    compute_log_returns,
    build_example_portfolio,
    portfolio_pnl_from_returns,
    simulate_monte_carlo_pnl,
)
from app.services.var_es import (
    historical_var_es,
    parametric_var_es,
    monte_carlo_var_es,
)

# Create directory for images
OUTPUT_DIR = Path(__file__).parent.parent / "docs" / "images"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print(f"📁 Charts will be saved to: {OUTPUT_DIR}")


def generate_loss_distribution_chart():
    """Generates portfolio loss distribution chart"""
    print("📈 Generating loss distribution...")
    
    portfolio = build_example_portfolio()
    prices = load_market_data()
    returns = compute_log_returns(prices)
    pnl = portfolio_pnl_from_returns(portfolio, returns)
    losses = -pnl.values
    
    hist_var, hist_es = historical_var_es(pnl, alpha=0.95)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    # Dark gray histogram, dark green and navy VaR/ES
    ax.hist(losses, bins=50, color="#34495E", alpha=0.8, density=True, edgecolor="#2C3E50", linewidth=0.8)
    ax.axvline(hist_var, color="#2980B9", linestyle="--", linewidth=3, label=f"VaR (95%): ${hist_var:.2f}")
    ax.axvline(hist_es, color="#27AE60", linestyle="--", linewidth=3, label=f"ES (95%): ${hist_es:.2f}")
    
    ax.set_title("Portfolio Loss Distribution", fontsize=14, fontweight="bold", color="#1A1F2E")
    ax.set_xlabel("Loss ($)", fontsize=12, color="#1A1F2E")
    ax.set_ylabel("Density", fontsize=12, color="#1A1F2E")
    ax.legend(fontsize=11, fancybox=True, shadow=True)
    ax.grid(True, alpha=0.2, linestyle="--")
    ax.set_facecolor("#F8F9FA")
    fig.patch.set_facecolor("white")
    
    plt.tight_layout()
    output_path = OUTPUT_DIR / "loss_distribution.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"✅ Saved: loss_distribution.png")


def generate_var_comparison_chart():
    """Generates comparison of 3 VaR methods"""
    print("📊 Generating VaR comparison...")
    
    portfolio = build_example_portfolio()
    prices = load_market_data()
    returns = compute_log_returns(prices)
    pnl = portfolio_pnl_from_returns(portfolio, returns)
    pnl_mc = simulate_monte_carlo_pnl(portfolio, returns, n_scenarios=5000)
    
    alpha = 0.95
    
    hist_var, hist_es = historical_var_es(pnl, alpha)
    par_var, par_es = parametric_var_es(pnl, alpha)
    mc_var, mc_es = monte_carlo_var_es(pnl_mc, alpha)
    
    methods = ["Historical", "Parametric", "Monte Carlo"]
    var_values = [hist_var, par_var, mc_var]
    es_values = [hist_es, par_es, mc_es]

    x = np.arange(len(methods))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    # Dark navy and dark green
    bars1 = ax.bar(x - width/2, var_values, width, label="VaR (95%)", color="#2980B9", alpha=0.9, edgecolor="#1A1F2E", linewidth=1.5)
    bars2 = ax.bar(x + width/2, es_values, width, label="ES (95%)", color="#27AE60", alpha=0.9, edgecolor="#1A1F2E", linewidth=1.5)
    
    ax.set_ylabel("Value ($)", fontsize=12, color="#1A1F2E")
    ax.set_title("VaR and ES Method Comparison", fontsize=14, fontweight="bold", color="#1A1F2E")
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=11, color="#1A1F2E")
    ax.legend(fontsize=11, fancybox=True, shadow=True)
    ax.grid(True, alpha=0.2, axis="y", linestyle="--")
    ax.set_facecolor("#F8F9FA")
    fig.patch.set_facecolor("white")
    
    # Add values on the bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f"${height:.0f}",
                   ha="center", va="bottom", fontsize=10, color="#1A1F2E", fontweight="bold")
    
    plt.tight_layout()
    output_path = OUTPUT_DIR / "var_comparison.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"✅ Saved: var_comparison.png")


def generate_portfolio_structure_chart():
    """Generates portfolio structure (pie chart)"""
    print("💰 Generating portfolio structure...")
    
    portfolio = build_example_portfolio()
    
    names = [p.instrument.name for p in portfolio.positions]
    values = [p.market_value for p in portfolio.positions]
    # Dark navy, gray and dark green
    colors = ["#2980B9", "#7F8C8D", "#27AE60"]
    explode = (0.05, 0.05, 0.05)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    wedges, texts, autotexts = ax.pie(
        values, 
        labels=names,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        explode=explode,
        textprops={"fontsize": 11, "color": "#1A1F2E"},
        wedgeprops={"edgecolor": "#1A1F2E", "linewidth": 2}
    )
    
    # Formatuj autotexts
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")
        autotext.set_fontsize(12)
    
    ax.set_title("Portfolio Composition (Market Value)", fontsize=14, fontweight="bold", color="#1A1F2E", pad=20)

    # Add legend with values
    legend_labels = [f"{name}: ${value:,.0f}" for name, value in zip(names, values)]
    ax.legend(legend_labels, loc="upper left", bbox_to_anchor=(1, 1), fontsize=10, frameon=True, fancybox=True, shadow=True)
    
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    output_path = OUTPUT_DIR / "portfolio_structure.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"✅ Saved: portfolio_structure.png")


if __name__ == "__main__":
    print("🎨 Generating charts...\n")
    
    try:
        generate_loss_distribution_chart()
        generate_var_comparison_chart()
        generate_portfolio_structure_chart()
        
        print(f"\n✨ All charts generated successfully!")
        print(f"📁 Location: {OUTPUT_DIR}")
        print("\n📷 Available charts:")
        print("  - loss_distribution.png")
        print("  - var_comparison.png")
        print("  - portfolio_structure.png")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
