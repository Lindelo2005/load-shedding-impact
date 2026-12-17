# Assumed outage hours per day at each load-shedding stage
STAGE_HOURS_PER_DAY = {
    0: 0,
    1: 2,
    2: 4,
    3: 6,
    4: 8,
    5: 10,
    6: 12,
}

def daily_cost(stage, daily_revenue, backup_cost_per_hour, backup_available=True):
    """
    Return (lost_revenue, backup_cost, total_cost, recommendation).
    """
    hours = STAGE_HOURS_PER_DAY.get(stage, 0)
    if hours == 0:
        return 0.0, 0.0, 0.0, "No load-shedding — no cost."

    hourly_revenue = daily_revenue / 24
    lost_revenue = hourly_revenue * hours

    if backup_available:
        backup_cost = backup_cost_per_hour * hours
        total = backup_cost
        if backup_cost < lost_revenue:
            rec = (f"Run backup power: costs R{backup_cost:,.0f} vs "
                   f"R{lost_revenue:,.0f} lost revenue — save R{lost_revenue - backup_cost:,.0f}.")
        else:
            rec = (f"Absorb the outage: lost revenue R{lost_revenue:,.0f} is cheaper "
                   f"than backup power R{backup_cost:,.0f}.")
        return lost_revenue, backup_cost, total, rec
    else:
        return lost_revenue, 0.0, lost_revenue, "No backup power — revenue is lost during outages."


def backup_is_cheaper(daily_revenue, backup_cost_per_hour):
    """True if running backup power is cheaper than losing the revenue."""
    hourly_revenue = daily_revenue / 24
    return backup_cost_per_hour < hourly_revenue


def stage_table(daily_revenue, backup_cost_per_hour, backup_available=True):
    """Return a list of dicts with cost per stage 0–6."""
    rows = []
    for stage in range(7):
        lost, backup, total, rec = daily_cost(
            stage, daily_revenue, backup_cost_per_hour, backup_available
        )
        rows.append({
            "stage": stage,
            "outage_hours": STAGE_HOURS_PER_DAY[stage],
            "lost_revenue": lost,
            "backup_cost": backup,
            "total_cost": total,
            "recommendation": rec,
        })
    return rows


if __name__ == "__main__":
    rows = stage_table(50000, 800, backup_available=True)
    for r in rows:
        print(f"Stage {r['stage']} ({r['outage_hours']}h): "
              f"lost=R{r['lost_revenue']:,.0f}  backup=R{r['backup_cost']:,.0f}  "
              f"total=R{r['total_cost']:,.0f}  → {r['recommendation']}")
    print("\nIs backup cheaper than lost revenue?",
          backup_is_cheaper(50000, 800))
    print("Hourly revenue: R", round(50000 / 24, 2),
          "| Backup cost/hour: R", 800)