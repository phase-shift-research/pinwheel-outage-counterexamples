import itertools
import json
import sys
from collections import deque
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "results"


def solve_online_impl_a(a, D):
    """Impl A: Remaining days r_i in 1..a_i, cooldown c in 0..D-1.
    Backward least-fixed-point reachability of losing states with strategy depth."""
    k = len(a)
    init = tuple(a) + (0,)
    seen = {init}
    q = deque([init])
    adj = {}
    while q:
        s = q.popleft()
        rs, c = s[:-1], s[-1]
        norm_next = []
        for j in range(k):
            nr = []
            ok = True
            for i in range(k):
                if i == j:
                    nr.append(a[i])
                else:
                    v = rs[i] - 1
                    if v <= 0:
                        ok = False
                        break
                    nr.append(v)
            if ok:
                ns = tuple(nr) + (max(0, c - 1),)
                norm_next.append((j, ns))
                if ns not in seen:
                    seen.add(ns)
                    q.append(ns)
        out_next = None
        if c == 0:
            nr = [r - 1 for r in rs]
            if all(v > 0 for v in nr):
                out_next = tuple(nr) + (D - 1,)
                if out_next not in seen:
                    seen.add(out_next)
                    q.append(out_next)
            else:
                out_next = "DEAD"
        adj[s] = (norm_next, out_next)

    dist = {}
    changed = True
    step = 1
    while changed:
        changed = False
        new_lose = {}
        for s, (norm_next, out_next) in adj.items():
            if s in dist:
                continue
            lose = False
            reason = None
            if s[-1] == 0:
                if out_next == "DEAD":
                    lose = True
                    reason = ("outage", "DEAD")
                elif out_next in dist:
                    lose = True
                    reason = ("outage", out_next)
            if not lose:
                if len(norm_next) == 0 or all(ns in dist for _, ns in norm_next):
                    lose = True
                    reason = ("normal", None)
            if lose:
                new_lose[s] = (step, reason)
        if new_lose:
            dist.update(new_lose)
            changed = True
            step += 1
    return (init not in dist), len(seen), dist, adj


def solve_online_impl_b(a, D):
    """Impl B: Elapsed days e_i in 0..a_i-1, cooldown c in 0..D-1.
    Greatest-fixed-point safe-set shrinking from all reachable states."""
    k = len(a)
    init = tuple(0 for _ in a) + (0,)
    seen = {init}
    q = deque([init])
    adj = {}
    while q:
        s = q.popleft()
        es, c = s[:-1], s[-1]
        norm_next = []
        for j in range(k):
            ne = []
            ok = True
            for i in range(k):
                if i == j:
                    ne.append(0)
                else:
                    v = es[i] + 1
                    if v >= a[i]:
                        ok = False
                        break
                    ne.append(v)
            if ok:
                ns = tuple(ne) + (max(0, c - 1),)
                norm_next.append(ns)
                if ns not in seen:
                    seen.add(ns)
                    q.append(ns)
        out_next = None
        if c == 0:
            ne = [e + 1 for e in es]
            if all(v < a[i] for i, v in enumerate(ne)):
                out_next = tuple(ne) + (D - 1,)
                if out_next not in seen:
                    seen.add(out_next)
                    q.append(out_next)
            else:
                out_next = "DEAD"
        adj[s] = (norm_next, out_next)

    safe = set(seen)
    while True:
        to_rem = set()
        for s in safe:
            norm_next, out_next = adj[s]
            if s[-1] == 0 and (out_next == "DEAD" or out_next not in safe):
                to_rem.add(s)
                continue
            if not any(ns in safe for ns in norm_next):
                to_rem.add(s)
        if not to_rem:
            break
        safe -= to_rem
    return (init in safe)


def solve_periodic(a, D):
    k = len(a)
    init = tuple(a) + (0,)
    seen = {init}
    q = deque([init])
    adj = {}
    while q:
        s = q.popleft()
        rs, ph = s[:-1], s[-1]
        nph = (ph + 1) % D
        nxt = []
        if ph == 0:
            nr = [r - 1 for r in rs]
            if all(v > 0 for v in nr):
                ns = tuple(nr) + (nph,)
                nxt.append(ns)
                if ns not in seen:
                    seen.add(ns)
                    q.append(ns)
        else:
            for j in range(k):
                nr = [a[i] if i == j else rs[i] - 1 for i in range(k)]
                if all(v > 0 for v in nr):
                    ns = tuple(nr) + (nph,)
                    nxt.append(ns)
                    if ns not in seen:
                        seen.add(ns)
                        q.append(ns)
        adj[s] = nxt
    safe = set(seen)
    while True:
        rem = {s for s in safe if not any(ns in safe for ns in adj[s])}
        if not rem:
            break
        safe -= rem
    return init in safe


def solve_single_outage(a):
    k = len(a)
    init = tuple(a) + (0,)
    seen = {init}
    q = deque([init])
    adj = {}
    while q:
        s = q.popleft()
        rs, used = s[:-1], s[-1]
        norm_next = []
        for j in range(k):
            nr = [a[i] if i == j else rs[i] - 1 for i in range(k)]
            if all(v > 0 for v in nr):
                ns = tuple(nr) + (used,)
                norm_next.append(ns)
                if ns not in seen:
                    seen.add(ns)
                    q.append(ns)
        out_next = None
        if used == 0:
            nr = [r - 1 for r in rs]
            if all(v > 0 for v in nr):
                out_next = tuple(nr) + (1,)
                if out_next not in seen:
                    seen.add(out_next)
                    q.append(out_next)
            else:
                out_next = "DEAD"
        adj[s] = (norm_next, out_next)
    safe = set(seen)
    while True:
        rem = set()
        for s in safe:
            norm_next, out_next = adj[s]
            if s[-1] == 0 and (out_next == "DEAD" or out_next not in safe):
                rem.add(s)
                continue
            if not any(ns in safe for ns in norm_next):
                rem.add(s)
        if not rem:
            break
        safe -= rem
    return init in safe


def extract_losing_cert(a, D, dist, adj):
    init = tuple(a) + (0,)
    if init not in dist:
        return None
    nodes = {}
    q = deque([init])
    seen = {init}
    while q:
        s = q.popleft()
        d_val, (kind, target) = dist[s]
        key = ",".join(map(str, s))
        if kind == "outage":
            if target == "DEAD":
                nodes[key] = {"state": list(s), "depth": d_val, "move": "outage", "next": "DEAD"}
            else:
                tkey = ",".join(map(str, target))
                nodes[key] = {"state": list(s), "depth": d_val, "move": "outage", "next": tkey}
                if target not in seen:
                    seen.add(target)
                    q.append(target)
        else:
            norm_next, _ = adj[s]
            succs = {}
            for j, ns in norm_next:
                tkey = ",".join(map(str, ns))
                succs[str(j)] = tkey
                if ns not in seen:
                    seen.add(ns)
                    q.append(ns)
            nodes[key] = {"state": list(s), "depth": d_val, "move": "normal", "succs": succs}
    return {"a": list(a), "D": D, "init": ",".join(map(str, init)), "nodes": nodes}


def verify_losing_cert(cert):
    """Sound standalone verifier for a losing-strategy DAG certificate."""
    a = cert.get("a")
    D = cert.get("D")
    if not isinstance(a, list) or not a or not all(isinstance(x, int) and x >= 1 for x in a):
        return False, "bad_deadlines"
    if not isinstance(D, int) or D < 2:
        return False, "bad_D"
    k = len(a)
    nodes = cert.get("nodes")
    if not isinstance(nodes, dict):
        return False, "bad_nodes"
    expected_init_state = list(a) + [0]
    expected_init_key = ",".join(map(str, expected_init_state))
    init_k = cert.get("init")
    if init_k != expected_init_key:
        return False, "bad_init_key"
    if init_k not in nodes:
        return False, "init_missing"
    if nodes[init_k].get("state") != expected_init_state:
        return False, "bad_init_state"

    for key, info in nodes.items():
        s = info.get("state")
        if not isinstance(s, list) or len(s) != k + 1 or not all(isinstance(x, int) for x in s):
            return False, "bad_state_len"
        if key != ",".join(map(str, s)):
            return False, "key_state_mismatch"
        rs, c = s[:-1], s[-1]
        if not (0 <= c <= D - 1):
            return False, "bad_cooldown"
        if any(not (1 <= rs[i] <= a[i]) for i in range(k)):
            return False, "bad_remaining"
        d_val = info.get("depth")
        if not isinstance(d_val, int) or d_val < 1:
            return False, "bad_depth"
        mv = info.get("move")
        if mv == "outage":
            if c != 0:
                return False, "illegal_outage_cooldown"
            nr = [r - 1 for r in rs]
            if info.get("next") == "DEAD":
                if all(v > 0 for v in nr):
                    return False, "false_dead_claim"
            else:
                if any(v <= 0 for v in nr):
                    return False, "expected_dead"
                exp_ns = nr + [D - 1]
                nk = info.get("next")
                if nk not in nodes:
                    return False, "missing_next_node"
                if nodes[nk]["state"] != exp_ns:
                    return False, "bad_outage_transition"
                if nodes[nk]["depth"] >= d_val:
                    return False, "depth_not_decreasing"
        elif mv == "normal":
            succs = info.get("succs", {})
            for j in range(k):
                nr = [a[i] if i == j else rs[i] - 1 for i in range(k)]
                if all(v > 0 for v in nr):
                    if str(j) not in succs:
                        return False, f"missing_surviving_move_{j}"
                    nk = succs[str(j)]
                    if nk not in nodes:
                        return False, "missing_succ_node"
                    exp_ns = nr + [max(0, c - 1)]
                    if nodes[nk]["state"] != exp_ns:
                        return False, "bad_normal_transition"
                    if nodes[nk]["depth"] >= d_val:
                        return False, "depth_not_decreasing"
        else:
            return False, "unknown_move"
    return True, "VALID"


def verify_periodic_string(a, D, seq):
    if not seq:
        return False, "empty_seq"
    L = len(seq)
    k = len(a)
    allowed = {"-"} | set(range(k))
    if any(x not in allowed for x in seq):
        return False, "unknown_symbol"
    out_pos = [i for i, x in enumerate(seq) if x == "-"]
    if not out_pos:
        return False, "no_outages"
    for idx in range(len(out_pos)):
        nxt = out_pos[(idx + 1) % len(out_pos)]
        gap = (nxt - out_pos[idx]) % L
        if gap == 0:
            gap = L
        if gap != D:
            return False, f"gap_{gap}_ne_{D}"
    for task in range(k):
        pos = [i for i, x in enumerate(seq) if x == task]
        if not pos:
            return False, f"task_{task}_missing"
        for idx in range(len(pos)):
            nxt = pos[(idx + 1) % len(pos)]
            gap = (nxt - pos[idx]) % L
            if gap == 0:
                gap = L
            if gap > a[task]:
                return False, f"task_{task}_gap_{gap}_gt_{a[task]}"
    return True, "VALID"


def run_negative_controls(cert):
    neg = {}
    # (a) Direct cooldown violation on an outage node (key matches state so it hits illegal_outage_cooldown)
    bad1 = json.loads(json.dumps(cert))
    target_k = next(k for k, v in bad1["nodes"].items() if v["move"] == "outage")
    old_s = bad1["nodes"][target_k]["state"]
    new_s = list(old_s[:-1]) + [1]
    new_k = ",".join(map(str, new_s))
    bad1["nodes"][new_k] = {"state": new_s, "depth": 1, "move": "outage", "next": "DEAD"}
    if bad1["init"] == target_k:
        bad1["init"] = new_k
    ok1, m1 = verify_losing_cert(bad1)
    neg["bad_cooldown_outage"] = {"accepted": ok1, "reason": m1}
    assert (not ok1) and (m1 == "illegal_outage_cooldown"), f"unexpected: {ok1}, {m1}"

    # (b) Drop one surviving player move
    bad2 = json.loads(json.dumps(cert))
    for v_node in bad2["nodes"].values():
        if v_node["move"] == "normal" and len(v_node["succs"]) >= 2:
            del v_node["succs"][next(iter(v_node["succs"].keys()))]
            break
    ok2, m2 = verify_losing_cert(bad2)
    neg["missing_player_move"] = {"accepted": ok2, "reason": m2}
    assert not ok2

    # (c) Non-decreasing depth
    bad3 = json.loads(json.dumps(cert))
    bad3["nodes"][bad3["init"]]["depth"] = 1
    ok3, m3 = verify_losing_cert(bad3)
    neg["bad_depth_nondecreasing"] = {"accepted": ok3, "reason": m3}
    assert (not ok3) and (m3 == "depth_not_decreasing")

    # (d) Forged initial state (init claims [1,1,1,1,0] for a=[4,6,6,6])
    bad4 = {
        "a": [3],
        "D": 2,
        "init": "3,0",
        "nodes": {"3,0": {"state": [1, 0], "depth": 1, "move": "outage", "next": "DEAD"}},
    }
    ok4, m4 = verify_losing_cert(bad4)
    neg["forged_init_state"] = {"accepted": ok4, "reason": m4}
    assert (not ok4) and (m4 == "bad_init_state")

    return neg


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--verify-only":
        cert_file = Path(sys.argv[2])
        cert = json.loads(cert_file.read_text(encoding="utf-8"))
        ok, msg = verify_losing_cert(cert)
        print(json.dumps({"file": str(cert_file), "valid": ok, "msg": msg}))
        sys.exit(0 if ok else 1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cyc = ["-", 3, 0, 1, "-", 2, 0, 3, "-", 1, 0, 2]
    cyc_ok, cyc_msg = verify_periodic_string([4, 6, 6, 6], 4, cyc)
    assert cyc_ok, cyc_msg

    mismatches = 0
    k3_both_pass = 0
    k3_gaps = []
    k4_gaps = []
    k4_by_D = {}

    for D in range(2, 9):
        cap = (D - 1) / D
        for a in itertools.combinations_with_replacement(range(3, 10), 3):
            if sum(1.0 / x for x in a) > cap + 1e-12:
                continue
            if solve_periodic(a, D) and solve_single_outage(a):
                k3_both_pass += 1
                oa, nst, dist, _ = solve_online_impl_a(a, D)
                ob = solve_online_impl_b(a, D)
                if oa != ob:
                    mismatches += 1
                if not oa:
                    k3_gaps.append({"a": list(a), "D": D, "states": nst, "depth": dist[tuple(a) + (0,)][0]})

    for D in range(3, 9):
        cap = (D - 1) / D
        tested = 0
        both_pass = 0
        online_fail = []
        for a in itertools.combinations_with_replacement(range(3, 10), 4):
            tested += 1
            if sum(1.0 / x for x in a) > cap + 1e-12:
                continue
            if solve_periodic(a, D) and solve_single_outage(a):
                both_pass += 1
                oa, nst, dist, _ = solve_online_impl_a(a, D)
                ob = solve_online_impl_b(a, D)
                if oa != ob:
                    mismatches += 1
                if not oa:
                    entry = {
                        "a": list(a),
                        "D": D,
                        "density": sum(1.0 / x for x in a),
                        "states": nst,
                        "loss_depth": dist[tuple(a) + (0,)][0],
                    }
                    online_fail.append(entry)
                    k4_gaps.append(entry)
        k4_by_D[str(D)] = {
            "tested_tuples": tested,
            "both_pass": both_pass,
            "online_fail_count": len(online_fail),
            "online_fail_tuples": [x["a"] for x in online_fail],
        }

    assert mismatches == 0, f"Impl A/B mismatches: {mismatches}"

    oa_4666, _, dist_4666, adj_4666 = solve_online_impl_a((4, 6, 6, 6), 4)
    assert not oa_4666
    cert = extract_losing_cert((4, 6, 6, 6), 4, dist_4666, adj_4666)
    cert_path = OUT_DIR / "cert_4666_D4.json"
    with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cert, f, indent=2)
        f.write("\n")

    # Re-read the written certificate from disk and verify it
    cert_disk = json.loads(cert_path.read_text(encoding="utf-8"))
    cert_ok, cert_msg = verify_losing_cert(cert_disk)
    assert cert_ok, cert_msg

    neg_results = run_negative_controls(cert_disk)

    summary = {
        "python_version": sys.version.split()[0],
        "periodic_cycle_4666_D4_valid": cyc_ok,
        "impl_a_b_mismatches": mismatches,
        "k3_range_3_9_D_2_8_both_pass": k3_both_pass,
        "k3_range_3_9_D_2_8_gap_count": len(k3_gaps),
        "k3_gaps": k3_gaps,
        "k4_range_3_9_D_3_8_gap_count": len(k4_gaps),
        "k4_by_D": k4_by_D,
        "k4_gaps_detail": k4_gaps,
        "cert_4666_D4": {
            "path": "results/cert_4666_D4.json",
            "num_nodes": len(cert_disk["nodes"]),
            "init_loss_depth": dist_4666[(4, 6, 6, 6, 0)][0],
            "verifier_valid": cert_ok,
            "verifier_msg": cert_msg,
        },
        "negative_controls": neg_results,
    }
    with open(OUT_DIR / "summary.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
