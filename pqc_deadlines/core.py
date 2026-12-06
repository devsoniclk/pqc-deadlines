"""Work out which post-quantum deadlines bind each system and whether its plan meets them."""
import csv, json, os, re
from datetime import date

VULN = re.compile(r"(?<![a-z0-9-])(rsa|ecdsa|ecdhe?|ecc|dsa|dhe?|ffdhe?)(?![a-z])|x25519|x448|ed25519|ed448|p-?(256|384|521)", re.I)
SMALL = re.compile(r"rsa-?(1024|2048)|p-?256|x25519|ed25519|secp256", re.I)   # ~112 to 128-bit classical security


def load_policies(path=None):
    path = path or os.path.join(os.path.dirname(__file__), "policies.json")
    with open(path) as f:
        return json.load(f)["policies"]


def _d(s):
    return date.fromisoformat(s)


def applicable(system, policies):
    """Yield (policy, milestone name, date) binding this system."""
    jur = {j.strip() for j in system.get("jurisdictions", "").replace(";", ",").split(",") if j.strip()}
    cat = system.get("category", "*") or "*"
    algs = system.get("algorithms", "")
    vulnerable = bool(VULN.search(algs))
    small = bool(SMALL.search(algs))
    out = []
    for p in policies:
        if p["jurisdiction"] not in jur:
            continue
        ms = [m for m in p["milestones"] if m["category"] == cat] or [m for m in p["milestones"] if m["category"] == "*"]
        for m in ms:
            at = m.get("applies_to")
            if at == "quantum-vulnerable" and not vulnerable:
                continue
            if at == "quantum-vulnerable-112" and not small:
                continue
            for k, v in m.items():
                if k in ("category", "applies_to"):
                    continue
                out.append({"policy": p["id"], "milestone": k, "date": v, "source": p["source"]})
    return sorted(out, key=lambda x: x["date"])


# milestones that mean "this system must be migrated by then"
HARD = {"exclusive", "disallowed", "complete", "cease_traditional_asymmetric", "high_priority_migrated", "high_risk_migrated"}


def assess(systems, policies, today=None):
    today = today or date.today()
    rows = []
    for s in systems:
        algs = s.get("algorithms", "")
        vulnerable = bool(VULN.search(algs))
        ms = applicable(s, policies)
        hard = [m for m in ms if m["milestone"] in HARD
                and (m["milestone"] not in ("high_priority_migrated", "high_risk_migrated") or s.get("priority", "").lower() == "high")]
        deadline = hard[0] if hard else None
        plan = s.get("planned_migration", "").strip()
        if not vulnerable:
            status = "compliant"
        elif not deadline:
            status = "no-binding-deadline"
        elif not plan:
            status = "no-plan"
        elif _d(plan) > _d(deadline["date"]):
            status = "plan-misses-deadline"
        else:
            status = "on-track"
        days = (_d(deadline["date"]) - today).days if deadline else None
        rows.append({"system": s.get("name"), "vulnerable": vulnerable, "status": status,
                     "deadline": deadline, "days_left": days, "planned_migration": plan or None,
                     "milestones": ms})
    order = {"plan-misses-deadline": 0, "no-plan": 1, "on-track": 2, "no-binding-deadline": 3, "compliant": 4}
    return sorted(rows, key=lambda r: (order[r["status"]], r["days_left"] if r["days_left"] is not None else 10 ** 9))


def read_systems(path):
    with open(path) as f:
        return list(csv.DictReader(f)) if path.endswith(".csv") else json.load(f)
