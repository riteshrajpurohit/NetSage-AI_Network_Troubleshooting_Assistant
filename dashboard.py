"""
NetSage AI - Dashboard & Analytics Visualizer
Generates clean, student-friendly charts for network case statistics and human oversight metrics.
"""

from typing import Dict, Optional
import matplotlib.pyplot as plt
import pandas as pd


def set_plot_style():
    """Configure modern, accessible styling for Matplotlib charts."""
    plt.rcParams["font.sans-serif"] = "Segoe UI, Arial, sans-serif"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["grid.color"] = "#E2E8F0"
    plt.rcParams["grid.linestyle"] = "--"
    plt.rcParams["grid.alpha"] = 0.7


def plot_issue_types(df_cases: pd.DataFrame) -> plt.Figure:
    """Plot horizontal bar chart of cases categorized by network issue type."""
    set_plot_style()
    fig, ax = plt.subplots(figsize=(6, 3.5), dpi=100)

    if df_cases.empty or "issue_type" not in df_cases.columns:
        ax.text(0.5, 0.5, "No Case Data Available", ha="center", va="center")
        return fig

    counts = df_cases["issue_type"].value_counts().sort_values(ascending=True)
    colors = ["#3B82F6", "#0EA5E9", "#06B6D4", "#10B981", "#6366F1", "#8B5CF6", "#EC4899", "#F59E0B"]
    bars = ax.barh(counts.index, counts.values, color=colors[: len(counts)], edgecolor="#1E293B", height=0.6)

    ax.set_title("Network Troubleshooting Cases by Issue Type", fontsize=11, fontweight="bold", pad=10)
    ax.set_xlabel("Number of Cases", fontsize=9)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.1, bar.get_y() + bar.get_height() / 2, f"{int(width)}", va="center", ha="left", fontsize=9, fontweight="bold")

    ax.set_xlim(0, max(counts.values) + 1.5)
    plt.tight_layout()
    return fig


def plot_severity_distribution(df_cases: pd.DataFrame) -> plt.Figure:
    """Plot distribution of case severities."""
    set_plot_style()
    fig, ax = plt.subplots(figsize=(5, 3.5), dpi=100)

    if df_cases.empty or "severity" not in df_cases.columns:
        ax.text(0.5, 0.5, "No Severity Data", ha="center", va="center")
        return fig

    order = ["Critical", "High", "Medium", "Low"]
    counts = df_cases["severity"].value_counts().reindex(order).fillna(0)
    colors = ["#EF4444", "#F97316", "#F59E0B", "#10B981"]

    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        colors=colors,
        autopct="%1.0f%%",
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5, "antialiased": True}
    )

    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")
        autotext.set_fontsize(9)

    ax.set_title("Case Severity Breakdown", fontsize=11, fontweight="bold", pad=10)
    plt.tight_layout()
    return fig


def plot_human_decisions(metrics: Dict[str, Any]) -> plt.Figure:
    """Plot bar chart of human review decisions: Accepted, Edited, Rejected."""
    set_plot_style()
    fig, ax = plt.subplots(figsize=(5.5, 3.5), dpi=100)

    categories = ["Accepted", "Edited", "Rejected"]
    values = [
        metrics.get("accepted_count", 0),
        metrics.get("edited_count", 0),
        metrics.get("rejected_count", 0),
    ]
    colors = ["#10B981", "#3B82F6", "#EF4444"]

    bars = ax.bar(categories, values, color=colors, edgecolor="#1E293B", width=0.5)
    ax.set_title("Human Review Decisions on AI Diagnoses", fontsize=11, fontweight="bold", pad=10)
    ax.set_ylabel("Count of Cases", fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    max_val = max(values) if values else 0
    ax.set_ylim(0, max(max_val + 2, 5))

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 0.2, f"{int(height)}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    plt.tight_layout()
    return fig


def plot_agreement_gauge(rate: float) -> plt.Figure:
    """Plot a clean donut chart representing the AI vs Human Agreement Rate."""
    set_plot_style()
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=100)

    rate_val = max(0.0, min(100.0, rate))
    remaining = 100.0 - rate_val

    wedges, _ = ax.pie(
        [rate_val, remaining],
        colors=["#10B981" if rate_val >= 70 else "#F59E0B", "#E2E8F0"],
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.35, "edgecolor": "white", "linewidth": 2}
    )

    ax.text(0, 0, f"{rate_val:.1f}%\nAgreement", ha="center", va="center", fontsize=12, fontweight="bold", color="#1E293B")
    ax.set_title("AI Agreement Rate", fontsize=11, fontweight="bold", pad=10)
    plt.tight_layout()
    return fig
