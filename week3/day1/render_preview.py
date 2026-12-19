from collections import defaultdict
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root = Path(__file__).parent
with (root / "retail_sales.csv").open(newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

months = defaultdict(float)
regions = defaultdict(float)
for row in rows:
    revenue = float(row["Net Sales"])
    months[row["Month"]] += revenue
    regions[row["Region"]] += revenue

ink, muted, teal, canvas = "#142d42", "#4f6778", "#087f81", "#f0f5f7"
fig = plt.figure(figsize=(12.8, 7.2), dpi=115, facecolor=canvas)
fig.text(.041, .935, "Retail sales overview", color=ink, fontsize=29, weight="bold")
fig.text(.042, .882, "January to June 2026  •  Simulated retail orders  •  INR",
         color=muted, fontsize=12)
for box_x, value, name in [
    (.043, f"₹{sum(months.values()) / 100_000:.2f} lakh", "NET REVENUE"),
    (.38, f"{len(rows):,}", "ORDERS"),
    (.68, f"{sum(int(r['Units']) for r in rows):,}", "UNITS SOLD"),
]:
    fig.text(box_x, .755, value, color=ink, fontsize=24, weight="bold")
    fig.text(box_x, .713, name, color=muted, fontsize=10, weight="bold")

trend = fig.add_axes([.078, .175, .48, .43], facecolor=canvas)
mix = fig.add_axes([.68, .175, .266, .43], facecolor=canvas)
for ax in [trend, mix]:
    ax.set_axisbelow(True)
    ax.grid(axis="y" if ax is trend else "x", color="#d5e0e5", linewidth=.8)
    ax.tick_params(length=0, colors=muted, labelsize=10, pad=9)
    for edge in ax.spines.values():
        edge.set_visible(False)

monthly = sorted(months.items())
trend.plot(["Jan", "Feb", "Mar", "Apr", "May", "Jun"], [v for _, v in monthly],
           color=teal, marker="o", markersize=6, linewidth=2.7)
trend.set_ylim(0, max(months.values()) * 1.15)
trend.yaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{value/100_000:g}L"))
trend.set_title("Monthly net revenue", color=ink, loc="left", pad=15, weight="bold")

regional = sorted(regions.items(), key=lambda pair: pair[1])
mix.barh([k for k, _ in regional], [v for _, v in regional], height=.53, color=teal)
mix.set_xlim(0, max(regions.values()) * 1.18)
mix.xaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{value/100_000:g}L"))
mix.set_title("Revenue by region", color=ink, loc="left", pad=15, weight="bold")
fig.text(.042, .067, "Static preview generated from retail_sales.csv  •  Values shown in lakh INR",
         color=muted, fontsize=10)
fig.savefig(root / "overview_preview.png", facecolor=canvas)
