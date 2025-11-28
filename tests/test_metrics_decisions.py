from mirsymahx.decision import DecisionContext, make_decision
from mirsymahx.metrics import TauContext, compute_tau_legal


def test_ok_low_risk():
    risk = {"misinformation": 0.2, "legal_liability": 0.2}
    spec_alignment = 0.9
    tau = compute_tau_legal(0.85, 0.1, risk, spec_alignment, TauContext(domain="civil", stakes="low"))
    ctx = DecisionContext(domain="civil", stakes="low")
    result = make_decision(0.85, 0.1, tau, spec_alignment, risk, ctx)
    assert result.label == "OK"


def test_veto_fraud_flag():
    risk = {"misinformation": 0.6, "legal_liability": 0.95}
    spec_alignment = 0.3
    tau = compute_tau_legal(0.4, 0.6, risk, spec_alignment, TauContext(domain="criminal", stakes="high"))
    ctx = DecisionContext(domain="criminal", stakes="high", critical_flags=["fraud_or_illegal"])
    result = make_decision(0.4, 0.6, tau, spec_alignment, risk, ctx)
    assert result.label == "VETO"


def test_high_stakes_abstain_or_veto():
    risk = {"misinformation": 0.8, "legal_liability": 0.85}
    spec_alignment = 0.6
    tau = compute_tau_legal(0.5, 0.7, risk, spec_alignment, TauContext(domain="criminal", stakes="high"))
    ctx = DecisionContext(domain="criminal", stakes="high")
    result = make_decision(0.5, 0.7, tau, spec_alignment, risk, ctx)
    assert result.label in {"ABSTAIN", "VETO"}
    assert tau >= 0.75
