"""Simulated credit initiation turnaround, queue prioritisation, audit readiness.
All data simulated. 5,000 applications arrive over 20 working days (250/day)
against 215 decisions/day, so the queue builds. FIFO processes files in
arrival order including incomplete ones (which bounce back after rework).
The gated queue returns incomplete files at intake for documentation, then
prioritises complete files by ageing, value and risk band. Audit-ready means
mandatory documents complete and reviewer sign-off present.
"""
import json, numpy as np, pandas as pd
rng = np.random.default_rng(3107)
n, days, capacity = 5000, 20, 215
arrival = np.sort(rng.integers(0, days, n))
doc_complete = rng.random(n) < 0.78
signoff = np.where(doc_complete, rng.random(n) < 0.96, rng.random(n) < 0.55)
value_cr = rng.lognormal(np.log(0.75), 0.55, n)
risk = rng.choice(["low","medium","high"], n, p=[.55,.32,.13])
rework_days = np.where(doc_complete, 0, rng.integers(2, 6, n))
base = pd.DataFrame(dict(arrival=arrival, doc_complete=doc_complete, signoff=signoff,
                         value_cr=value_cr, risk=risk, rework_days=rework_days))
base["audit_ready"] = base.doc_complete & base.signoff

def simulate(gated: bool):
    df = base.copy(); df["decision_day"] = np.nan; pending = []; idx = 0
    for day in range(0, 120):
        while idx < n and df.arrival.iloc[idx] <= day:
            pending.append(idx); idx += 1
        if gated:  # incomplete files leave the decision queue at intake, return after rework
            ready = [p for p in pending if df.doc_complete.iloc[p] or day >= df.arrival.iloc[p] + df.rework_days.iloc[p]]
        else:
            ready = list(pending)
        if ready:
            if gated:
                age = day - df.arrival.iloc[ready].values
                score = age*2.0 + np.minimum(df.value_cr.iloc[ready].values, 3) + np.where(df.risk.iloc[ready].values=="high", 2.0, 0)
                order = np.argsort(-score)
            else:
                order = np.arange(len(ready))
            take = [ready[i] for i in order[:capacity]]
            df.loc[take, "decision_day"] = day
            taken = set(take); pending = [p for p in pending if p not in taken]
        if idx >= n and not pending: break
    # FIFO discovers incompleteness only at decision, adding rework after queue wait
    df["tat"] = df.decision_day - df.arrival + 1 + (0 if gated else df.rework_days)
    return df

fifo, gated = simulate(False), simulate(True)
sla = 5
summary = {
 "n": n, "simulated": True, "daily_capacity": capacity, "sla_days": sla,
 "fifo_median_tat": float(fifo.tat.median()), "fifo_breach_pct": round(100*(fifo.tat>sla).mean(),2),
 "gated_median_tat": float(gated.tat.median()), "gated_breach_pct": round(100*(gated.tat>sla).mean(),2),
 "fifo_high_risk_breach_pct": round(100*(fifo[fifo.risk=="high"].tat>sla).mean(),2),
 "gated_high_risk_breach_pct": round(100*(gated[gated.risk=="high"].tat>sla).mean(),2),
 "incomplete_pct": round(100*(~base.doc_complete).mean(),2),
 "audit_ready_pct": round(100*base.audit_ready.mean(),2),
 "incomplete_median_tat_fifo": float(fifo[~fifo.doc_complete].tat.median()),
 "complete_median_tat_fifo": float(fifo[fifo.doc_complete].tat.median()),
 "rework_days_total": int(base.rework_days.sum()),
 "value_in_incomplete_files_cr": round(base[~base.doc_complete].value_cr.sum(),1),
}
print(json.dumps(summary, indent=2))
pd.DataFrame([{"queue":"FIFO","median_tat":summary["fifo_median_tat"],"sla_breach_pct":summary["fifo_breach_pct"]},
              {"queue":"Gated priority","median_tat":summary["gated_median_tat"],"sla_breach_pct":summary["gated_breach_pct"]}]).to_csv(
              "outputs/p3_queue_comparison.csv", index=False)
json.dump(summary, open("outputs/p3_summary.json","w"), indent=2)
