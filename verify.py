"""Project entry points. Only explicit replay requests run full certificate checks."""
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


def run_script(script, *args, cwd=BASE, local_imports=False):
    # The two self-contained research drivers import sibling scripts.
    flags = ["-E", "-s"] if local_imports else ["-I"]
    subprocess.run(
        [sys.executable, *flags, "-S", "-B", "-X", "utf8", str(script), *map(str, args)],
        cwd=cwd, check=True,
    )


def check_set(values):
    # Keep the exact arithmetic in one place. Accept signed rational strings
    # directly (argparse would parse -1/2 as an option).
    sys.path.insert(0, str(BASE / "verification"))
    from exact import analyze
    result = analyze(values)
    print(json.dumps(result, indent=2))
    return 0 if result["feasible"] else 1


def replay(target):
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
    else:
        run_script(RESEARCH / "interval/verify.py", cwd=dest)


def main(argv):
    if sys.version_info < (3, 10):
        raise SystemExit("Requires Python 3.10+")
    if len(argv) >= 2 and argv[0] == "set" and argv[1] not in ("-h", "--help"):
        return check_set(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action")
    for key, help_text in (
        ("status", "Check 71, upper-81 receipts and open root IDs (default)"),
        ("check", "Status plus package integrity, inventories, archived candidates and errata"),
        ("rank", "Replay the conditional rank bound inside (4,142,0)"),
        ("candidates", "Reconstruct both failed 81-element candidates from saved model points"),
        ("test", "Run regression tests without any full replay"),
    ):
        commands.add_parser(key, help=help_text)
    commands.add_parser("set", help="Test a set of distinct rationals").add_argument("values", nargs="+")
    long = commands.add_parser("replay", help="Opt in to a full, potentially long replay")
    long.add_argument("target", choices=("upper81", "interval", "ap10"))
    args = parser.parse_args(argv)
    if args.action in (None, "status", "check"):
        run_script(BASE / "verification/check_status.py")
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
