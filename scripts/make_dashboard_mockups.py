"""Draw design mockups of the 3 Power BI dashboard pages, using the real numbers.

These are a BLUEPRINT for building the dashboard in Power BI (see
dashboard/powerbi_build_guide.md). After you build the real dashboard,
replace these images with real Power BI screenshots.

Usage:  python scripts/make_dashboard_mockups.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
from matplotlib.patches import FancyBboxPatch

root = Path(__file__).resolve().parents[1]
df = pd.read_csv(root / "data" / "processed" / "customers_scored.csv")
drivers = pd.read_csv(root / "data" / "processed" / "churn_drivers.csv")
personas = pd.read_csv(root / "data" / "processed" / "persona_summary.csv", index_col=0)

BLUE, ORANGE, GREY, AMBER = "#257de0", "#f47230", "#b8c4d6", "#f2a600"
INK, MUTED, PAGE, BORDER = "#191919", "#666666", "#f2f4f8", "#e3e7ee"
plt.rcParams.update({"font.family": "Segoe UI", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#cccccc",
                     "xtick.color": MUTED, "ytick.color": MUTED})

W, H = 16, 9


def crore(x):
    return f"₹{x/1e7:.2f} Cr" if x >= 1e7 else f"₹{x/1e5:.1f} L"


def new_page(title, subtitle, page_no):
    fig = plt.figure(figsize=(W, H), facecolor=PAGE)
    fig.add_artist(FancyBboxPatch((0, 0.915), 1, 0.085, boxstyle="square,pad=0",
                                  transform=fig.transFigure, facecolor=INK, edgecolor="none"))
    fig.text(0.02, 0.957, "SubscribeCo  |  " + title, color="white", fontsize=20, weight="bold", va="center")
    fig.text(0.98, 0.957, subtitle, color="#c9ced6", fontsize=11, va="center", ha="right")
    for i, name in enumerate(["Executive Summary", "Why They Leave", "Action List"], start=1):
        x = 0.02 + (i - 1) * 0.11
        fig.text(x, 0.89, name, fontsize=10, color=BLUE if i == page_no else MUTED,
                 weight="bold" if i == page_no else "normal")
    fig.text(0.98, 0.012, "Design mockup: rebuild in Power BI (see dashboard/powerbi_build_guide.md)",
             fontsize=8, color=MUTED, ha="right")
    return fig


def card_box(fig, x, y, w, h):
    fig.add_artist(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008",
                                  transform=fig.transFigure, facecolor="white", edgecolor=BORDER, lw=1, zorder=1))


def kpi(fig, x, y, w, h, label, value, note, accent=INK):
    card_box(fig, x, y, w, h)
    fig.text(x + 0.012, y + h - 0.035, label, fontsize=10.5, color=MUTED)
    fig.text(x + 0.012, y + h * 0.38, value, fontsize=26, weight="bold", color=accent)
    fig.text(x + 0.012, y + 0.02, note, fontsize=9, color=MUTED)


def panel(fig, x, y, w, h, title, left=0.04):
    card_box(fig, x, y, w, h)
    fig.text(x + 0.012, y + h - 0.035, title, fontsize=11.5, weight="bold", color=INK)
    ax = fig.add_axes([x + left, y + 0.05, w - left - 0.025, h - 0.13])
    ax.set_zorder(5)
    ax.patch.set_alpha(0)
    return ax


def hbar(ax, labels, values, highlight_max=True, fmt="{:.1f}%", color=None):
    colors = color or [ORANGE if (highlight_max and v == max(values)) else GREY for v in values]
    bars = ax.barh(labels, values, color=colors, height=0.6)
    ax.invert_yaxis()
    for b in bars:
        ax.text(b.get_width() * 1.02, b.get_y() + b.get_height() / 2, fmt.format(b.get_width()),
                va="center", fontsize=9.5, color=INK)
    ax.set_xlim(0, max(values) * 1.3)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", labelsize=9.5, length=0)


churned = df[df.churn == "Yes"]
active = df[df.churn == "No"]
rate = len(churned) / len(df)
m_lost = churned.monthly_charges_inr.sum()

# ------------------------------------------------------------------ PAGE 1
fig = new_page("Executive Summary", "Customer churn & retention | snapshot month", 1)
kpi(fig, 0.02, 0.70, 0.225, 0.16, "Churn Rate", f"{rate:.1%}", f"{len(churned):,} of {len(df):,} customers left", ORANGE)
kpi(fig, 0.265, 0.70, 0.225, 0.16, "Monthly Revenue Lost", crore(m_lost), f"{crore(m_lost*12)} a year · 30.5% of revenue", ORANGE)
kpi(fig, 0.51, 0.70, 0.225, 0.16, "Average Tenure", f"{df.tenure_months.mean():.1f} mo",
    f"Leavers {churned.tenure_months.mean():.0f} mo vs stayers {active.tenure_months.mean():.0f} mo")
kpi(fig, 0.755, 0.70, 0.225, 0.16, "Avg Customer Lifetime Value", f"₹{df.total_charges_inr.mean()/1e5:.2f} L",
    "Two-year: ₹2.9 L vs month-to-month: ₹1.0 L")

card_box(fig, 0.02, 0.585, 0.96, 0.095)
fig.add_artist(FancyBboxPatch((0.028, 0.597), 0.005, 0.07, boxstyle="square,pad=0",
                              transform=fig.transFigure, facecolor=ORANGE, edgecolor="none"))
fig.text(0.06, 0.645, "We lost 1,869 customers (26.5%) last month, taking ₹1.18 Cr of monthly revenue.",
         fontsize=13, weight="bold", va="center")
fig.text(0.06, 0.612, "Month-to-month customers in their first year are the biggest risk; one segment "
         "(month-to-month + electronic check) causes 56% of losses.", fontsize=11, color=MUTED, va="center")

ax = panel(fig, 0.02, 0.04, 0.31, 0.52, "Churn rate by contract", left=0.085)
t = df.groupby("contract").churn_flag.mean().mul(100).reindex(["Month-to-month", "One year", "Two year"])
hbar(ax, t.index, t.values)

ax = panel(fig, 0.345, 0.04, 0.31, 0.52, "Churn rate by tenure")
order = ["0-6 months", "7-12 months", "13-24 months", "25-48 months", "49-72 months"]
t = df.groupby("tenure_group").churn_flag.mean().mul(100).reindex(order)
ax.plot(range(5), t.values, color=ORANGE, lw=2.5, marker="o", ms=8)
for i, v in enumerate(t.values):
    ax.text(i, v + 3, f"{v:.0f}%", ha="center", fontsize=9.5)
ax.set_xticks(range(5), [o.replace(" months", "m") for o in order], fontsize=9)
ax.set_ylim(0, 65); ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

ax = panel(fig, 0.67, 0.04, 0.31, 0.52, "Monthly revenue lost by contract (₹ L)", left=0.085)
t = churned.groupby("contract").monthly_charges_inr.sum().div(1e5).reindex(["Month-to-month", "One year", "Two year"])
hbar(ax, t.index, t.values, fmt="₹{:.1f} L")
fig.savefig(root / "images" / "dashboard_page1_executive_summary.png", dpi=110, facecolor=PAGE)
plt.close(fig)

# ------------------------------------------------------------------ PAGE 2
fig = new_page("Why They Leave", "Drivers of churn & customer personas", 2)
# slicer strip
for i, s in enumerate(["Contract: All", "Internet: All", "Payment: All", "Senior: All"]):
    card_box(fig, 0.02 + i * 0.125, 0.81, 0.115, 0.05)
    fig.text(0.03 + i * 0.125, 0.835, s, fontsize=10, color=MUTED, va="center")

ax = panel(fig, 0.02, 0.43, 0.31, 0.36, "Churn rate by payment method", left=0.11)
t = df.groupby("payment_method").churn_flag.mean().mul(100).sort_values(ascending=False)
hbar(ax, t.index, t.values)

ax = panel(fig, 0.345, 0.43, 0.31, 0.36, "Fiber without tech support churns most", left=0.12)
t = (df[df.internet_service != "No"].groupby(["internet_service", "tech_support"]).churn_flag.mean().mul(100))
labels = [f"{i} · support: {s}" for i, s in t.index]
hbar(ax, labels, t.values)

ax = panel(fig, 0.67, 0.43, 0.31, 0.36, "Churn rate by number of add-ons")
t = df[df.internet_service != "No"].groupby("num_addon_services").churn_flag.mean().mul(100)
ax.bar(t.index.astype(str), t.values, color=[ORANGE if v == t.max() else GREY for v in t.values], width=0.6)
for i, v in enumerate(t.values):
    ax.text(i, v + 2, f"{v:.0f}%", ha="center", fontsize=9)
ax.set_ylim(0, 65); ax.set_yticks([])
ax.spines["left"].set_visible(False)

ax = panel(fig, 0.02, 0.04, 0.47, 0.37, "Personas: churn rate (bar) & share of lost revenue", left=0.19)
p = personas.sort_values("churn_rate", ascending=False)
hbar(ax, [f"{n}  ({s:.0f}% of loss)" for n, s in zip(p.index, p.share_of_loss)], p.churn_rate.values)

ax = panel(fig, 0.505, 0.04, 0.475, 0.37, "Top churn factors (model odds ratios)", left=0.2)
top = drivers.head(8).sort_values("coefficient")
ax.barh(top.factor, top.coefficient, color=[ORANGE if c > 0 else BLUE for c in top.coefficient], height=0.6)
ax.axvline(0, color="#999999", lw=1)
for y, (c, o) in enumerate(zip(top.coefficient, top.odds_ratio)):
    ax.text(c + (0.05 if c > 0 else -0.05), y, f"{o:.2f}x", va="center", ha="left" if c > 0 else "right", fontsize=9)
ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.tick_params(axis="y", labelsize=9, length=0)
ax.set_xlim(top.coefficient.min() - 0.5, top.coefficient.max() + 0.5)
fig.savefig(root / "images" / "dashboard_page2_why_they_leave.png", dpi=110, facecolor=PAGE)
plt.close(fig)

# ------------------------------------------------------------------ PAGE 3
fig = new_page("Action List", "Active customers to contact this week", 3)
high = active[active.risk_band == "High"]
med = active[active.risk_band == "Medium"]
kpi(fig, 0.02, 0.70, 0.225, 0.16, "High-risk active customers", f"{len(high):,}", "Personal call from Customer Success", ORANGE)
kpi(fig, 0.265, 0.70, 0.225, 0.16, "Medium-risk active customers", f"{len(med):,}", "Automated email / offer", AMBER)
kpi(fig, 0.51, 0.70, 0.225, 0.16, "Yearly revenue at risk (High)", crore(high.monthly_charges_inr.sum() * 12), "If every High-risk customer left")
card_box(fig, 0.755, 0.70, 0.225, 0.16)
fig.text(0.767, 0.825, "What-if: retention %", fontsize=10.5, color=MUTED)
ax = fig.add_axes([0.767, 0.775, 0.2, 0.02]); ax.axis("off"); ax.set_zorder(5)
ax.plot([0, 1], [0, 0], color=GREY, lw=4); ax.plot([0, 0.4], [0, 0], color=BLUE, lw=4)
ax.plot(0.4, 0, "o", color=BLUE, ms=10); ax.set_xlim(-0.02, 1.02)
fig.text(0.767, 0.735, "20% kept → saves ₹2.47 Cr / year", fontsize=11.5, weight="bold", color=BLUE)

ax = panel(fig, 0.02, 0.04, 0.24, 0.62, "Risk band (active customers)", left=0.05)
t = active.risk_band.value_counts().reindex(["High", "Medium", "Low"])
hbar(ax, t.index, t.values, fmt="{:,.0f}", color=[ORANGE, AMBER, GREY])

card_box(fig, 0.275, 0.04, 0.705, 0.62)
fig.text(0.287, 0.625, "High-risk customers, sorted by expected monthly loss", fontsize=11.5, weight="bold")
cols = ["customer_id", "persona", "contract", "tenure_months", "payment_method",
        "monthly_charges_inr", "churn_probability", "main_risk_reason"]
heads = ["Customer", "Persona", "Contract", "Tenure", "Payment", "Bill ₹", "Risk", "Main reason"]
xs = [0.287, 0.355, 0.475, 0.565, 0.61, 0.72, 0.775, 0.825]
for x, h in zip(xs, heads):
    fig.text(x, 0.59, h, fontsize=9.5, weight="bold", color=MUTED)
rows = high.sort_values("expected_monthly_loss_inr", ascending=False).head(13)
for r, (_, row) in enumerate(rows.iterrows()):
    y = 0.555 - r * 0.038
    if r % 2 == 0:
        fig.add_artist(FancyBboxPatch((0.282, y - 0.012), 0.69, 0.034, boxstyle="square,pad=0",
                                      transform=fig.transFigure, facecolor="#f7f8fb", edgecolor="none"))
    vals = [row.customer_id, row.persona, row.contract, f"{row.tenure_months} mo",
            row.payment_method, f"{row.monthly_charges_inr:,.0f}", f"{row.churn_probability:.0%}", row.main_risk_reason]
    for x, v in zip(xs, vals):
        color = ORANGE if v == vals[6] else INK
        fig.text(x, y, str(v), fontsize=9, color=color, weight="bold" if v == vals[6] else "normal")
fig.savefig(root / "images" / "dashboard_page3_action_list.png", dpi=110, facecolor=PAGE)
plt.close(fig)
print("Saved 3 dashboard mockups to images/")
