# pqc-deadlines

Post-quantum compliance as code. Give it your system inventory and it tells you which published deadlines bind each system, the earliest hard date, how many days are left, and whether your planned migration date misses it. It runs in CI and fails the build when a plan misses a deadline.

```
pqc-deadlines list
pqc-deadlines gap examples/inventory.csv
pqc-deadlines gap inventory.csv --fail-on no-plan --json
```

Inventory columns: `name, category, algorithms, jurisdictions, priority, planned_migration`. Categories follow CNSA 2.0 (for example `software-firmware-signing`, `web-browser-server-cloud`, `networking-equipment`); use `*` otherwise.

## Install

```bash
pip install "git+https://github.com/devsoniclk/pqc-deadlines.git"
```

## Built-in policies

| id | source |
|---|---|
| us-cnsa2 | NSA CNSA 2.0 and FAQ (updated Dec 2024) |
| us-nist-ir-8547 | NIST IR 8547 initial public draft (Nov 2024): deprecate 112-bit RSA/ECC after 2030, disallow after 2035 |
| uk-ncsc | NCSC migration timelines (Mar 2025): 2028, 2031, 2035 |
| eu-roadmap | NIS Cooperation Group coordinated roadmap (Jun 2025): 2026, 2030 high risk, 2035 |
| au-asd | ASD ISM guidance (Dec 2024): cease traditional asymmetric crypto by 2030 |

Guidance changes. Every milestone lives in `pqc_deadlines/policies.json` with its source; check it before relying on a date, pass your own file with `--policies`, and open a pull request when a date moves. This is not legal advice.

## Related work

Vendors run compliance hubs that map inventories to these deadlines (for example Keyfactor). We found no open source, policy-as-code tool for it.

MIT licensed. No dependencies.
