import numpy as np
from sklearn.ensemble import RandomForestClassifier

def rank_agents(ticket, agents):
    X = np.array([[a["cost"], a["sla"], a["speed"], a["location_score"], a["trust"]] for a in agents])
    scores = X[:, 4] + X[:, 2] - X[:, 0]
    ranked = sorted(zip(agents, scores), key=lambda x: -x[1])
    return [a for a, _ in ranked]
