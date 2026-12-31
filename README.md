# Periodic and Single-Outage Tests Do Not Guarantee Online Pinwheel Schedulability

**Author:** Kenji Sato (phase-shift-research (independent)) · X: [@ks_iq404](https://x.com/ks_iq404)  
**Date:** 2026-12-31  
**License:** MIT (code, see `LICENSE`), CC BY 4.0 (text, tables, and result/certificate JSON files, see `LICENSE-DATA.txt`)  
**External data:** None (0 bytes; all instances are generated from integer tuples)

## Summary

In single-machine pinwheel scheduling with deadlines $(a_1, \dots, a_k)$, suppose an adversary may declare an unavailable day (*outage*) before the day's scheduling choice, subject to a minimum spacing of $D$ days between consecutive outages.

A natural question is whether passing **both** of two simpler restricted checks guarantees winning the full online outage game:
1. **Strict periodic outages**: an outage occurs strictly every $D$ days ($t \equiv 0 \pmod D$).
2. **At most one unexpected outage**: at most a single outage occurs anywhere in the schedule.

Within $k = 3, 4$ tasks and deadlines $3 \le a_i \le 9$, the answer is **no**:
- For $k = 3$ tasks ($D = 2, \dots, 8$, 434 instances passing both simpler checks): **0** counterexamples found.
- For $k = 4$ tasks ($D = 3, \dots, 8$, 210 sorted tuples per $D$, 581 instances passing both simpler checks): **16** counterexamples pass both simpler checks yet lose the online game (**0** at $D=3$, **8** at $D=4$, **4** at $D=5$, **4** at $D=6$, **0** at $D=7,8$).

### Representative Counterexample (Smallest $D$ and Depth Among Found): `(4, 6, 6, 6)`, `D = 4`
- **Density:** $1/4 + 3/6 = 0.75 = (D-1)/D$.
- **Periodic outage test:** PASS via the 12-day cycle `– D A B – C A D – B A C` (where `A` has deadline 4, `B, C, D` have deadline 6, and `–` denotes an outage day).
- **Single-outage test:** PASS (an online strategy survives at most one unexpected outage).
- **Online outage game:** **LOSE in 8 steps** (`loss_depth = 8`). A self-contained 189-node losing-strategy DAG certificate is included in `results/cert_4666_D4.json`.

Even instances strictly below the density threshold $(D-1)/D$ can fail; for example, `(4, 6, 7, 9)` at `D = 4` (density `0.671`) loses in 32 steps.

## All 16 Counterexamples ($k = 4$, $3 \le a_i \le 9$)

| $D$ | Passing both tests | Failing online | Instances (loss depth) |
|---:|---:|---:|---|
| 3 | 46 | 0 | — |
| 4 | 88 | 8 | (4,6,6,6)(8), (4,6,6,7)(12), (4,6,6,8)(14), (4,6,6,9)(16), (4,6,7,7)(16), (4,6,7,8)(30), (4,6,7,9)(32), (5,6,6,6)(9) |
| 5 | 102 | 4 | (3,7,9,9)(14), (4,5,7,7)(22), (4,5,7,8)(26), (4,5,7,9)(27) |
| 6 | 115 | 4 | (4,4,7,7)(10), (4,4,7,8)(13), (4,4,7,9)(14), (4,5,6,9)(25) |
| 7 | 115 | 0 | — |
| 8 | 115 | 0 | — |

## Verification and Reproduction

The script `code/analyze_pinwheel.py` uses **only the Python standard library** (requires no external packages or network access). Note that running the full script overwrites `results/summary.json` and `results/cert_4666_D4.json` using LF (`\n`) line endings, and records the interpreter version in `results/summary.json` (`python_version`, generated with `3.13.0`). Running on a different Python version changes that field, so the regenerated `results/summary.json` will not match `MANIFEST.sha256` byte-for-byte even when all mathematical results agree.

To verify the bundled certificate **without overwriting any file**:

```bash
python3 code/analyze_pinwheel.py --verify-only results/cert_4666_D4.json
```

To reproduce the full enumeration and regenerate `results/`:

```bash
python3 code/analyze_pinwheel.py
```

Checks built into the script:
- **Two independent formulations:** backward least-fixed-point reachability on remaining-time states vs. greatest-fixed-point safe-set shrinking on elapsed-time states (**0 mismatches** across all instances that passed both simpler checks: 434 for $k=3$ and 581 for $k=4$).
- **Sound certificate verification:** `verify_losing_cert` checks deadline validity, exact initial state (`a + [0]`), node-key/state consistency, cooldown rules, all surviving player transitions, and strictly decreasing positive integer loss depths.
- **Negative controls (all asserted to REJECT):** (1) direct cooldown violation on an outage node (`illegal_outage_cooldown`), (2) omitted surviving player move, (3) non-decreasing loss depth (`depth_not_decreasing`), and (4) forged initial state (`bad_init_state`).
- **Periodic schedule verification:** the 12-day cycle for `(4, 6, 6, 6), D = 4` is independently verified.

## Limitations

- Exhaustive classification covers **$k = 3, 4$**, deadlines **$3 \le a_i \le 9$**, and $D \in \{2,\dots,8\}$ ($k=3$) or $\{3,\dots,8\}$ ($k=4$). Cases with $k = 1, 2$ and **$k = 4, D = 2$** are not enumerated in this script.
- While the full online outage game is cross-checked by two independent formulations (least-fixed-point reachability vs. greatest-fixed-point safe-set shrinking), the **strict periodic outage test** and the **single-outage test** each have a single implementation in `code/analyze_pinwheel.py` (with the 12-day cycle for `(4, 6, 6, 6), D = 4` separately verified).
- A closed-form necessary and sufficient condition for general $k$ and $a_i$ is not established here.
- Equivalent formulations under different terminology in real-time scheduling (e.g., sporadic unavailability or maintenance windows) may exist and are not exhaustively ruled out.

## Related Work

- Baruah, S., & Bestavros, A. (1997). *Pinwheel Scheduling for Fault-tolerant Broadcast Disks in Real-time Database Systems* (ICDE 1997, `doi:10.1109/ICDE.1997.582023`; author's ICDE 1997 version checked, technical report BUCS TR-1996-023 not read). Tolerates block transmission errors by adding redundancy to pinwheel conditions in a schedule fixed in advance; it does not consider unavailable days chosen adversarially, minimum outage spacing $D$, online scheduling, or losing-strategy certificates.
- Kawamura, A. (2026). *Proof of the density threshold conjecture for pinwheel scheduling* (`arXiv:2606.27104v2`, `doi:10.1073/pnas.2530214123`). Establishes the 5/6 density threshold without outages; does not address online adversarial outages.
- Gąsieniec, L., Smith, B., & Wild, S. (2022). *Towards the 5/6-Density Conjecture of Pinwheel Scheduling* (`arXiv:2111.01784`). Analyzes classical periodic schedules without adversarial outages.

## AI Assistance Disclosure

AI coding and research assistants (Antigravity Gemini Helium, OpenAI Codex, and Anthropic Claude) were used for literature search, problem formulation checks, code drafting, and independent pre-publication auditing. All numerical results and certificates are deterministically reproducible from `code/analyze_pinwheel.py` using only the Python standard library.
