import json, math, re, yaml
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"data"
ART  = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)
NOW_YEAR = 2025

# weights by mode/treatment
MODE_W = {"explicit": 1.0, "functional": 0.7, "pending": 0.5}
TREAT_W = {"overrules": 1.0, "limits": 0.6, "erodes": 0.6, "likely_overrules": 0.5, "clarifies": 0.4}
COURT_W = {"SCOTUS": 1.0, "Circuit": 0.8, "District": 0.6, "Other": 0.5}

def load_yaml():
    y = yaml.safe_load((DATA/"citator_overrules_2025.yaml").read_text(encoding="utf-8"))
    cases = {c["name"]: c for c in y.get("cases",[])}
    edges = y.get("edges",[])
    return cases, edges

def node_weight(case):
    court = case.get("court","SCOTUS")
    return COURT_W.get(court, 0.5)

def edge_weight(edge, cases):
    mode = edge.get("mode","explicit"); treat = edge.get("treatment","overrules")
    year = int(edge.get("year", NOW_YEAR))
    base = MODE_W.get(mode, 0.5) * TREAT_W.get(treat, 0.5)
    # time decay (older edges matter, but decayed): decay factor = exp(-(NOW-year)/60)
    decay = math.exp(-(NOW_YEAR - year)/60.0)
    # authority of source (from-case)
    frm = cases.get(edge["from"], {"court":"SCOTUS"})
    auth = node_weight(frm)
    return base * decay * auth

def build_graph(cases, edges):
    idx = {name:i for i,name in enumerate(cases.keys())}
    names = list(cases.keys())
    n = len(names)
    adj = [[0.0]*n for _ in range(n)]  # directed: from -> to (treatment)
    for e in edges:
        if e["from"] not in idx or e["to"] not in idx: 
            # allow synthetic targets like "Circuit court two-step"
            if e["from"] not in idx:
                names.append(e["from"]); idx[e["from"]] = len(names)-1; adj.append([0.0]* (len(names)))
                for row in adj[:-1]: row.append(0.0)
            if e["to"] not in idx:
                names.append(e["to"]); idx[e["to"]] = len(names)-1; adj.append([0.0]* (len(names)))
                for row in adj[:-1]: row.append(0.0)
        w = edge_weight(e, cases)
        i = idx[e["from"]]; j = idx[e["to"]]
        adj[i][j] = max(adj[i][j], w)  # keep the strongest
    return names, adj

def ppr(names, adj, alpha=0.15, iters=50):
    n = len(names)
    # Build row-normalized transition matrix
    P = [[0.0]*n for _ in range(n)]
    for i in range(n):
        s = sum(adj[i])
        if s <= 0:
            # dead-end: uniform jump
            for j in range(n): P[i][j] = 1.0/n
        else:
            for j in range(n): P[i][j] = adj[i][j]/s
    # Global stationary distribution (not personalized) for simplicity
    v = [1.0/n]*n
    for _ in range(iters):
        v_new = [0.0]*n
        for j in range(n):
            s = 0.0
            for i in range(n):
                s += v[i]*P[i][j]
            v_new[j] = (1 - alpha)*s + alpha*(1.0/n)
        v = v_new
    return {names[i]: v[i] for i in range(n)}

def build():
    cases, edges = load_yaml()
    names, adj = build_graph(cases, edges)
    rank = ppr(names, adj)
    out = {"nodes": names, "ppr": rank}
    (ART/"citator_graph_ppr.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"nodes": len(names), "ppr_computed": True}, indent=2))

if __name__ == "__main__":
    build()
