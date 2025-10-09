#!/usr/bin/env python3
"""
analysis.py  —  Pandas Analytics & Visualization Layer
=======================================================
Connects to mahabharat_db, runs the window-function analytics queries
against the 50k-row Skirmish_Event table, and produces:

  plots/01_warrior_damage_rank.png  — Horizontal bar: total damage by warrior
  plots/02_daily_strike_trend.png   — Line: daily strikes + 3-day rolling avg
  plots/03_outcome_funnel.png       — Grouped bar: outcome funnel by class

Run after generate_events.py:
    python3 src/analysis.py

Credentials: set DB_HOST / DB_NAME / DB_USER / DB_PASS in .env
"""

import os
import sys
from pathlib import Path
from getpass import getpass

import pymysql
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # headless — no display required
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# ── Config ────────────────────────────────────────────────────────────────────

PLOTS_DIR = Path(__file__).parent / "plots"
PLOTS_DIR.mkdir(exist_ok=True)

PALETTE = {
    "Maharathi": "#E07B39",
    "Atirathi":  "#4A90D9",
    "Rathi":     "#6DBF67",
    "grid":      "#2A2A2A",
    "bg":        "#1C1C1E",
    "text":      "#F0F0F0",
    "accent":    "#F5C842",
}

plt.rcParams.update({
    "figure.facecolor":  PALETTE["bg"],
    "axes.facecolor":    PALETTE["bg"],
    "axes.edgecolor":    "#444",
    "axes.labelcolor":   PALETTE["text"],
    "xtick.color":       PALETTE["text"],
    "ytick.color":       PALETTE["text"],
    "text.color":        PALETTE["text"],
    "grid.color":        "#333",
    "grid.linestyle":    "--",
    "grid.linewidth":    0.5,
    "font.family":       "DejaVu Sans",
    "font.size":         11,
})


# ── Database ──────────────────────────────────────────────────────────────────

def connect() -> pymysql.connections.Connection:
    host = os.getenv("DB_HOST", "localhost")
    name = os.getenv("DB_NAME", "mahabharat_db")
    user = os.getenv("DB_USER", "") or input("MySQL username (default: root): ").strip() or "root"
    pwd  = os.getenv("DB_PASS", "") or getpass("MySQL password: ")
    conn = pymysql.connect(host=host, user=user, password=pwd, database=name,
                           cursorclass=pymysql.cursors.DictCursor)
    print("✓ Connected to mahabharat_db")
    return conn


def run_query(conn, sql: str) -> pd.DataFrame:
    with conn.cursor() as cur:
        cur.execute(sql)
        rows = cur.fetchall()
    return pd.DataFrame(rows)


# ── Query Definitions ─────────────────────────────────────────────────────────

SQL_WARRIOR_DAMAGE = """
WITH warrior_damage AS (
    SELECT
        w.name                          AS warrior,
        w.classification,
        SUM(se.damage_dealt)            AS total_damage,
        COUNT(*)                        AS total_strikes,
        ROUND(AVG(se.damage_dealt), 1)  AS avg_damage,
        SUM(CASE WHEN se.outcome = 'kill' THEN 1 ELSE 0 END) AS kills
    FROM Skirmish_Event se
    JOIN Warrior w ON se.attacker_id = w.id
    GROUP BY w.id, w.name, w.classification
)
SELECT
    warrior, classification, total_damage, total_strikes, avg_damage, kills,
    DENSE_RANK() OVER (ORDER BY total_damage DESC) AS damage_rank
FROM warrior_damage
ORDER BY total_damage DESC
"""

SQL_DAILY_TREND = """
WITH daily AS (
    SELECT
        battle_day,
        COUNT(*)            AS strikes,
        SUM(damage_dealt)   AS damage
    FROM Skirmish_Event
    GROUP BY battle_day
)
SELECT
    battle_day,
    strikes,
    damage,
    ROUND(AVG(strikes) OVER (
        ORDER BY battle_day
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 0)  AS rolling_3day_strikes,
    LAG(strikes) OVER (ORDER BY battle_day) AS prev_day_strikes
FROM daily
ORDER BY battle_day
"""

SQL_OUTCOME_FUNNEL = """
SELECT
    w.classification,
    se.outcome,
    COUNT(*) AS count
FROM Skirmish_Event se
JOIN Warrior w ON se.attacker_id = w.id
GROUP BY w.classification, se.outcome
ORDER BY w.classification, se.outcome
"""


# ── Plot 1: Warrior Damage Ranking ───────────────────────────────────────────

def plot_warrior_damage(df: pd.DataFrame) -> None:
    colors = df["classification"].map(PALETTE).fillna("#888")

    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.barh(df["warrior"], df["total_damage"],
                   color=colors, edgecolor="none", height=0.65)

    # Annotate with damage value
    for bar, val in zip(bars, df["total_damage"]):
        ax.text(bar.get_width() + 500, bar.get_y() + bar.get_height() / 2,
                f"{int(val):,}", va="center", fontsize=9, color=PALETTE["text"])

    # Legend for classifications
    from matplotlib.patches import Patch
    legend_els = [Patch(color=PALETTE[c], label=c)
                  for c in ["Maharathi", "Atirathi", "Rathi"]]
    ax.legend(handles=legend_els, loc="lower right",
              facecolor=PALETTE["bg"], edgecolor="#444", labelcolor=PALETTE["text"])

    ax.invert_yaxis()
    ax.set_xlabel("Total Damage Dealt (50k events)", labelpad=8)
    ax.set_title("Warrior Damage Ranking — DENSE_RANK by Total Damage",
                 fontsize=13, fontweight="bold", color=PALETTE["accent"], pad=12)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.grid(axis="x")
    ax.set_axisbelow(True)

    path = PLOTS_DIR / "01_warrior_damage_rank.png"
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  ✓ Saved {path.name}")


# ── Plot 2: Daily Strike Trend + Rolling Average ──────────────────────────────

def plot_daily_trend(df: pd.DataFrame) -> None:
    fig, ax1 = plt.subplots(figsize=(12, 5))

    ax1.bar(df["battle_day"], df["strikes"],
            color="#4A90D9", alpha=0.55, label="Daily Strikes", zorder=2)
    ax1.plot(df["battle_day"], df["rolling_3day_strikes"],
             color=PALETTE["accent"], linewidth=2.5,
             marker="o", markersize=5, label="3-Day Rolling Avg", zorder=3)

    # DoD % change on secondary axis
    ax2 = ax1.twinx()
    dod = ((df["strikes"] - df["prev_day_strikes"]) / df["prev_day_strikes"] * 100).fillna(0)
    ax2.plot(df["battle_day"], dod, color="#E07B39", linewidth=1.5,
             linestyle="--", alpha=0.8, label="DoD % Change")
    ax2.axhline(0, color="#555", linewidth=0.8)
    ax2.set_ylabel("Day-over-Day Change (%)", color="#E07B39")
    ax2.tick_params(colors="#E07B39")

    ax1.set_xlabel("Battle Day", labelpad=8)
    ax1.set_ylabel("Strike Count")
    ax1.set_xticks(df["battle_day"])
    ax1.set_title("Daily Strike Volume — LAG() Day-over-Day + 3-Day Rolling Average",
                  fontsize=13, fontweight="bold", color=PALETTE["accent"], pad=12)
    ax1.grid(axis="y")
    ax1.set_axisbelow(True)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2,
               facecolor=PALETTE["bg"], edgecolor="#444", labelcolor=PALETTE["text"])

    path = PLOTS_DIR / "02_daily_strike_trend.png"
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  ✓ Saved {path.name}")


# ── Plot 3: Outcome Funnel by Classification ──────────────────────────────────

def plot_outcome_funnel(df: pd.DataFrame) -> None:
    pivot = df.pivot(index="classification", columns="outcome", values="count").fillna(0)

    # Compute rates
    totals = pivot.sum(axis=1)
    rates  = pivot.div(totals, axis=0) * 100

    outcomes  = ["kill", "hit", "miss", "retreat"]
    out_clrs  = ["#E07B39", "#4A90D9", "#888", "#6DBF67"]
    classes   = pivot.index.tolist()

    x      = range(len(classes))
    width  = 0.18
    fig, (ax_cnt, ax_rate) = plt.subplots(1, 2, figsize=(14, 5))

    for i, (out, clr) in enumerate(zip(outcomes, out_clrs)):
        offset = (i - 1.5) * width
        if out in pivot.columns:
            ax_cnt.bar([xi + offset for xi in x], pivot[out],  width=width,
                       color=clr, label=out.capitalize(), alpha=0.9)
            ax_rate.bar([xi + offset for xi in x], rates[out], width=width,
                        color=clr, label=out.capitalize(), alpha=0.9)

    for ax, ylabel, title in [
        (ax_cnt,  "Event Count",    "Outcome Funnel — Raw Counts by Classification"),
        (ax_rate, "Rate (%)",       "Outcome Funnel — Conversion Rates by Classification"),
    ]:
        ax.set_xticks(x)
        ax.set_xticklabels(classes)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontsize=12, fontweight="bold",
                     color=PALETTE["accent"], pad=10)
        ax.legend(facecolor=PALETTE["bg"], edgecolor="#444",
                  labelcolor=PALETTE["text"])
        ax.grid(axis="y")
        ax.set_axisbelow(True)

    path = PLOTS_DIR / "03_outcome_funnel.png"
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  ✓ Saved {path.name}")


# ── Summary Stats ─────────────────────────────────────────────────────────────

def print_summary(df_warriors: pd.DataFrame, df_daily: pd.DataFrame) -> None:
    print("\n" + "═" * 60)
    print("  ANALYTICAL SUMMARY")
    print("═" * 60)

    total_events = df_daily["strikes"].sum()
    total_damage = df_daily["damage"].sum()
    top_warrior  = df_warriors.iloc[0]
    peak_day     = df_daily.loc[df_daily["strikes"].idxmax()]
    best_dod_idx = ((df_daily["strikes"] - df_daily["prev_day_strikes"])
                    / df_daily["prev_day_strikes"].replace(0, float("nan"))).idxmax()
    best_dod_row = df_daily.loc[best_dod_idx]

    print(f"  Total events analysed   : {int(total_events):,}")
    print(f"  Total damage in war     : {int(total_damage):,}")
    print(f"  #1 warrior (damage)     : {top_warrior['warrior']} "
          f"({int(top_warrior['total_damage']):,} dmg)")
    print(f"  Peak battle day         : Day {int(peak_day['battle_day'])} "
          f"({int(peak_day['strikes']):,} strikes)")
    dod_val = ((best_dod_row['strikes'] - best_dod_row['prev_day_strikes'])
               / best_dod_row['prev_day_strikes'] * 100)
    print(f"  Largest DoD spike       : Day {int(best_dod_row['battle_day'])} "
          f"(+{dod_val:.1f}%)")
    print("═" * 60)
    print(f"\n  Plots saved to: {PLOTS_DIR.resolve()}")


# ── Entry Point ───────────────────────────────────────────────────────────────

def main():
    conn = connect()

    # Check Skirmish_Event exists and has data
    try:
        check = run_query(conn, "SELECT COUNT(*) AS n FROM Skirmish_Event")
        n = int(check.iloc[0]["n"])
        if n == 0:
            print("✗ Skirmish_Event is empty. Run generate_events.py first.")
            sys.exit(1)
        print(f"  Analysing {n:,} skirmish events...")
    except pymysql.Error:
        print("✗ Skirmish_Event table not found. Run generate_events.py first.")
        sys.exit(1)

    print("\n  Running analytics queries...")
    df_warriors = run_query(conn, SQL_WARRIOR_DAMAGE)
    df_daily    = run_query(conn, SQL_DAILY_TREND)
    df_funnel   = run_query(conn, SQL_OUTCOME_FUNNEL)
    conn.close()

    # Ensure numeric types
    for col in ["total_damage", "total_strikes", "kills"]:
        df_warriors[col] = pd.to_numeric(df_warriors[col], errors="coerce")
    for col in ["strikes", "damage", "rolling_3day_strikes", "prev_day_strikes"]:
        df_daily[col] = pd.to_numeric(df_daily[col], errors="coerce")
    df_funnel["count"] = pd.to_numeric(df_funnel["count"], errors="coerce")

    print("\n  Generating visualizations...")
    plot_warrior_damage(df_warriors)
    plot_daily_trend(df_daily)
    plot_outcome_funnel(df_funnel)

    print_summary(df_warriors, df_daily)


if __name__ == "__main__":
    main()
