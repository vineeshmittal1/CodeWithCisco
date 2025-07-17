def score_agent(original, candidate):
    sla_ok = candidate["sla"] <= original["sla"]
    cost_ok = candidate["cost_per_task"] <= original["cost_per_task"] * 1.05
    return sla_ok and cost_ok
