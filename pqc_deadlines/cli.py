"""pqc-deadlines: which post-quantum deadlines bind your systems, and which plans miss them."""
import argparse, json, sys
from datetime import date
from .core import load_policies, assess, read_systems


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pqc-deadlines", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gap", help="gap report for an inventory")
    g.add_argument("inventory", help="CSV or JSON: name, category, algorithms, jurisdictions, priority, planned_migration")
    g.add_argument("--policies", help="custom policies JSON")
    g.add_argument("--today", help="YYYY-MM-DD (default: today)")
    g.add_argument("--fail-on", choices=["miss", "no-plan", "none"], default="miss")
    g.add_argument("--json", action="store_true")
    l = sub.add_parser("list", help="list policies and milestones")
    l.add_argument("--policies")
    a = ap.parse_args(argv)
    try:
        pol = load_policies(a.policies)
        if a.cmd == "list":
            for p in pol:
                print(f"{p['id']} ({p['jurisdiction']}): {p['name']}\n  source: {p['source']}")
                for m in p["milestones"]:
                    print("   ", ", ".join(f"{k}={v}" for k, v in m.items()))
            return 0
        rows = assess(read_systems(a.inventory), pol, date.fromisoformat(a.today) if a.today else None)
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    if a.json:
        print(json.dumps(rows, indent=2, default=str))
    else:
        for r in rows:
            d = r["deadline"]
            dl = f"{d['date']} ({d['policy']} {d['milestone']}, {r['days_left']} days)" if d else "-"
            print(f"{r['status'].upper():22} {r['system']:<26} deadline {dl}" +
                  (f"  plan {r['planned_migration']}" if r["planned_migration"] else ""))
    bad = {"miss": {"plan-misses-deadline"}, "no-plan": {"plan-misses-deadline", "no-plan"}, "none": set()}[a.fail_on]
    return 1 if any(r["status"] in bad for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
