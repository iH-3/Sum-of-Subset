"""Project entry points. Long historical replays are opt-in."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "baseline"
RESEARCH = ROOT / "research"
WORK = ROOT / ".work"
UPPER = ROOT / "proofs/upper80/replay.py"
LATTICE = RESEARCH / "lattice"
MODES = {"interface80": "interface", "finite80": "finite", "upper80": "full"}


def run_script(script, *args, cwd=BASE, local_imports=False):
    # Only drivers with sibling imports need their script directory.
    flags = ["-E", "-s"] if local_imports else ["-I"]
    subprocess.run(
        [sys.executable, *flags, "-S", "-B", "-X", "utf8", str(script), *map(str, args)],
        cwd=cwd, check=True,
    )


def capture(script, local_imports=False, args=()):
    flags = ["-E", "-s"] if local_imports else ["-I"]
    return subprocess.check_output(
        [sys.executable, *flags, "-S", "-B", "-X", "utf8", str(script), *args],
        cwd=script.parent, encoding="utf-8",
    )


def status():
    old = json.loads(capture(BASE / "verification/check_status.py"))
    current = json.loads(capture(UPPER))
    if current["inherited_digest"] != old["archived_upper81"]["finite_digest"]:
        raise ValueError("Different inherited finite proof")
    print(json.dumps({
        "written_bounds": [71, 71],
        "upper71": {
            "proof": "proofs/upper71/proof.pdf",
            "new_step": "python verify.py upper71",
            "sizes_excluded": [72],
            "size72_rank_cases_closed": 4,
            "size72_remaining": 0,
            "terminal_gap_cases": 3,
            "new_step_replayed_in_status": False,
        },
        "size72": {
            "proof": "proofs/size72/proof.pdf",
            "new_step": "python verify.py size72",
            "initial_profiles": 986,
            "remaining_rank_cases": 4,
            "nonzero_sign_counts_up_to_reflection": [35, 36],
            "normalized_subset_sums_must_be_an_interval": True,
            "new_step_replayed_in_status": False,
        },
        "upper72": {
            "proof": "proofs/upper72/proof.pdf",
            "new_step": "python verify.py upper72",
            "sizes_excluded": [73],
            "size73_rank_cases_closed": 6,
            "size73_remaining": 0,
            "direct_checks": 845,
            "new_step_replayed_in_status": False,
        },
        "size73": {
            "proof": "proofs/size73/proof.pdf",
            "new_step": "python verify.py size73",
            "initial_profiles": 986,
            "remaining_rank_cases": 6,
            "maximum_if_A_equals_minus_A": 71,
            "new_step_replayed_in_status": False,
        },
        "upper73": {
            "proof": "proofs/upper73/proof.pdf",
            "new_step": "python verify.py upper73",
            "sizes_excluded": [74],
            "size74_profiles_closed": ["3300/3300", "3300/3301", "3301/3301"],
            "rank_cases": 7,
            "new_step_replayed_in_status": False,
        },
        "upper74": {
            "proof": "proofs/upper74/proof.pdf",
            "new_step": "python verify.py upper74",
            "sizes_excluded": [75],
            "size75_orders_closed": 3,
            "size74_profiles_total": 962,
            "size74_profiles_remaining": {"3300/3300": 17, "3300/3301": 17, "3301/3301": 23},
            "new_step_replayed_in_status": False,
        },
        "upper75": {
            "proof": "proofs/upper75/proof.pdf",
            "new_step": "python verify.py upper75",
            "sizes_excluded": [76],
            "size76_profiles_closed": 470,
            "size75_profiles_remaining": ["3300/3301", "3301/3301"],
            "new_step_replayed_in_status": False,
        },
        "upper76": {
            "proof": "proofs/upper76/proof.pdf",
            "new_step": "python verify.py upper76",
            "sizes_excluded": [79, 78, 77],
            "size79_profiles_closed": 5,
            "size78_profile_counts": {"12-14": 268, "15-18": 125},
            "size77_profile_counts": {"12-14": 405, "15-18": 125},
            "new_step_replayed_in_status": False,
        },
        "upper79": {
            "proof": "proofs/upper79/proof.pdf",
            "new_step": "python verify.py upper79",
            "size80_excluded": True,
            "size79_profiles_passed_to_upper76": 5,
            "new_step_replayed_in_status": False,
        },
        "construction": old["construction"],
        "archived_upper81": old["archived_upper81"],
        "upper80": current,
        "historical_size81_research": old["size81_research"],
        "historical_size81_sources": old["size81_research_source_files"],
        "fresh_upper_bound_arithmetic_replay": False,
        "written_reduction_machine_checked": False,
    }, indent=2), flush=True)


def lattice(scope):
    selected = [("check_route.py", "check.txt")]
    if scope != "outer":
        selected.append(("radius.py", "radius.txt"))
    if scope != "lattice":
        selected.append(("check_outer.py", "outer.txt"))
    for script, table in selected:
        actual = capture(LATTICE / script)
        if actual != (LATTICE / table).read_text(encoding="utf-8"):
            raise ValueError("Changed lattice table: " + table)
        print(actual, end="", flush=True)
    if scope == "outer":
        return
    for script in ("check_radius.py", "controls.py"):
        run_script(LATTICE / script, cwd=LATTICE, local_imports=True)
    print("PASS_LATTICE_ARITHMETIC", flush=True)


def certified_step(folder):
    actual = capture(folder / "check.py", local_imports=True)
    if actual != (folder / "result.txt").read_text(encoding="utf-8"):
        raise ValueError("Changed results in " + folder.name)
    print(actual, end="", flush=True)


def coverage():
    certified_step(RESEARCH / "coverage")


def upper79():
    certified_step(ROOT / "proofs/upper79")


def upper71(with_parent=False):
    folder = ROOT / "proofs/upper71"
    if not with_parent:
        certified_step(folder)
        return
    # Replay the parent just once, passing the row systems directly to the finish.
    actual = capture(folder / "check.py", local_imports=True, args=("--with-size72",))
    expected = "".join((p / "result.txt").read_text(encoding="utf-8")
                       for p in (ROOT / "proofs/size72", folder))
    if actual != expected:
        raise ValueError("Changed results in size72 or upper71")
    print(actual, end="", flush=True)


def size72():
    certified_step(ROOT / "proofs/size72")


def upper72():
    certified_step(ROOT / "proofs/upper72")


def size73():
    certified_step(ROOT / "proofs/size73")


def upper73():
    certified_step(ROOT / "proofs/upper73")


def upper74():
    certified_step(ROOT / "proofs/upper74")


def upper75():
    certified_step(ROOT / "proofs/upper75")


def upper76():
    certified_step(ROOT / "proofs/upper76")


def check_set(values):
    # Keep the exact arithmetic in one place. Accept signed rational strings
    # directly (argparse would parse -1/2 as an option).
    sys.path.insert(0, str(BASE / "verification"))
    from exact import analyze
    result = analyze(values)
    print(json.dumps(result, indent=2))
    return 0 if result["feasible"] else 1


def replay(target):
    if target == "upper71":
        replay("upper72")
        upper71(with_parent=True)
        print("PASS_UPPER71_FULL", flush=True)
        return
    if target == "size72":
        replay("upper72")
        size72()
        print("PASS_SIZE72_FULL_REDUCTION", flush=True)
        return
    if target == "upper72":
        replay("size73")
        upper72()
        print("PASS_UPPER72_FULL", flush=True)
        return
    if target == "size73":
        replay("upper73")
        size73()
        print("PASS_SIZE73_FULL", flush=True)
        return
    if target == "upper73":
        replay("upper74")
        upper73()
        print("PASS_UPPER73_FULL", flush=True)
        return
    if target == "upper74":
        replay("upper75")
        upper74()
        print("PASS_UPPER74_FULL", flush=True)
        return
    if target == "upper75":
        replay("upper76")
        upper75()
        print("PASS_UPPER75_FULL", flush=True)
        return
    if target == "upper76":
        replay("upper79")
        upper76()
        print("PASS_UPPER76_FULL", flush=True)
        return
    if target == "upper79":
        replay("upper80")
        lattice("check")
        coverage()
        upper79()
        print("PASS_UPPER79_FULL", flush=True)
        return
    if target in MODES:
        run_script(UPPER, MODES[target], cwd=ROOT)
        return
    if target == "ap10":
        run_script(RESEARCH / "ap10/verify.py", cwd=RESEARCH / "ap10", local_imports=True)
        return
    WORK.mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix=target + "-", dir=WORK))
    print("Output:", dest, flush=True)
    if target == "upper81":
        receipt = dest / "upper81.json"
        run_script(BASE / "verification/upper81/check.py", "--output", receipt)
        data = json.loads(receipt.read_bytes())
        if data["status"] != "PASS_COMPLETE_FINITE_REPLAY" or data["written_upper_bound"] != 81:
            raise ValueError("Expected the full upper-81 replay")
    elif target == "interval":
        run_script(RESEARCH / "interval/verify.py", cwd=dest)
    else:
        raise ValueError("Unknown replay target")


def main(argv):
    if sys.version_info < (3, 10):
        raise SystemExit("Requires Python 3.10+")
    if len(argv) >= 2 and argv[0] == "set" and argv[1] not in ("-h", "--help"):
        return check_set(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action")
    for key, help_text in (
        ("status", "Check 71 and the two archived upper bounds, without arithmetic replay"),
        ("baseline", "Show the historical snapshot before integration of the upper-80 proof"),
        ("outer", "Check outer integrality, the 80-point cases and the sharp inequality"),
        ("upper71", "Exclude all four size-72 cases and check the final two gaps"),
        ("size72", "Reduce size 72 to four rank cases with a full interval of subset sums"),
        ("upper72", "Close all six size-73 rank cases and exhaust the common integer box"),
        ("size73", "Reduce size 73 to six cases and exclude all origin-symmetric sets of size 73"),
        ("upper73", "Verify the seven rank cases excluding size 74"),
        ("upper74", "Verify the size-75 exclusion and the three remaining size-74 profiles"),
        ("upper75", "Verify the size-76 exclusion and the two remaining size-75 profiles"),
        ("upper76", "Verify the size-79, size-78 and size-77 exclusions"),
        ("upper79", "Verify the size-80 exclusion step and the remaining size-79 profiles"),
        ("coverage", "Verify the extended windows and the p=12,13,14 exclusions"),
        ("lattice", "Check structural inequalities, prefix bounds, masses and controls"),
        ("check", "Status, structural and size-72 to size-80 checks, package integrity, candidates and errata"),
        ("rank", "Replay the historical conditional rank bound inside (4,142,0)"),
        ("candidates", "Reconstruct both failed 81-element candidates from saved model points"),
        ("test", "Run regression tests without any full replay"),
    ):
        commands.add_parser(key, help=help_text)
    commands.add_parser("set", help="Test a set of distinct rationals").add_argument("values", nargs="+")
    long = commands.add_parser("replay", help="Opt in to a full, potentially long replay")
    long.add_argument("target", choices=(*MODES, "upper71", "size72", "upper72", "size73", "upper73", "upper74", "upper75", "upper76", "upper79", "upper81", "interval", "ap10"))
    args = parser.parse_args(argv)
    if args.action in (None, "status", "check"):
        status()
    elif args.action == "baseline":
        run_script(BASE / "verification/check_status.py")
    if args.action in ("check", "lattice", "outer"):
        lattice(args.action)
    if args.action in ("check", "coverage"):
        coverage()
    if args.action in ("check", "upper79"):
        upper79()
    if args.action in ("check", "upper76"):
        upper76()
    if args.action in ("check", "upper75"):
        upper75()
    if args.action in ("check", "upper74"):
        upper74()
    if args.action in ("check", "upper73"):
        upper73()
    if args.action in ("check", "size73"):
        size73()
    if args.action in ("check", "upper72"):
        upper72()
    if args.action == "size72":
        size72()
    if args.action in ("check", "upper71"):
        upper71(with_parent=args.action == "check")
    if args.action == "check":
        run_script(ROOT / "proofs/check_errata.py")
        run_script(RESEARCH / "check.py", cwd=ROOT)
    elif args.action == "rank":
        run_script(BASE / "verification/upper80/verify_rank_gap.py")
    elif args.action == "candidates":
        run_script(RESEARCH / "check.py", "--candidates", cwd=ROOT)
    elif args.action == "test":
        subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", "-m", "unittest",
                        "discover", "-s", "tests", "-v"], cwd=ROOT, check=True)
    elif args.action == "replay":
        replay(args.target)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, ZeroDivisionError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("Verification error:", exc, file=sys.stderr)
        sys.exit(2)
