"""Reconstruct the exact 81-point certificate inputs in an isolated working tree."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "baseline"
PINS = "ded9156760d03fe91f6bc26ca626d73e016dd111390a89a48e9ac469fa3ef17a"
ADV = "nov/verification/upper80/advanced_complete.json.gz"
RESULTS = "nov/results/2026-11-01/upper80/"
FLAGS = [sys.executable, "-I", "-S", "-B", "-X", "utf8"]


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(data):
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def parts_data():
    chunks = sorted((HERE / "parts").glob("advanced_complete.gz.*"))
    need([p.name for p in chunks] == [f"advanced_complete.gz.{i:02d}" for i in range(8)],
         "Missing or unexpected certificate fragment")
    return b"".join(p.read_bytes() for p in chunks)


def stage(dest=None):
    """Read only manifest-selected files; never execute a modified input."""
    raw = (HERE / "archive-sha256.json").read_bytes()
    need(sha(raw) == PINS, "Archive manifest mismatch")
    pins = json.loads(raw)
    data_file = "nov/data/upper80_sources.json"
    raw_manifest = (HERE / data_file).read_bytes()
    need(sha(raw_manifest) == pins[data_file], "November manifest mismatch")
    manifest = json.loads(raw_manifest)
    required = {"nov/" + f["path"]: f["sha256"] for f in manifest["files"]}
    need(len(required) == len(manifest["files"]) == 234, "Source inventory")
    need(all(pins[k] == h for k, h in required.items()), "Inconsistent pins")
    files = set(required) | {data_file, "Sum-of-Subset-general.pdf", "README.md"}
    files.update(p for p in pins if p.startswith(("general/", "repo/")))
    tasks = set(manifest["required_checks"])
    for mode in ("normal", "optimized"):
        prefix = RESULTS + "complete_" + mode
        files.add(prefix + ".json")
        files.update(prefix + "_details/" + k + ".json" for k in tasks)
    reuse = 0
    alias = {"Sum-of-Subset-general.pdf": "general.pdf", "README.md": "source-notes.md"}
    for name in sorted(files):
        if name == ADV:
            buf = parts_data()
        else:
            path = HERE / alias.get(name, name)
            if name.startswith("repo/") or (name.startswith("nov/") and not path.is_file()):
                path = BASE / name.split("/", 1)[1]
                reuse += 1
            buf = path.read_bytes()
        need(sha(buf) == pins[name], "Changed input: " + name)
        if dest is not None:
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(buf)
    # Historical receipts are checked separately from fresh arithmetic.
    cat = read(HERE / "general/catalogue.json")
    for mode in ("normal", "optimized"):
        base = HERE / (RESULTS + "complete_" + mode)
        run = read(base.with_suffix(".json"))
        expected = "PASS_COMPLETE_FINITE_REPLAY" + ("_WITH_RETRIED_CONTROLS" if mode == "normal" else "")
        need(run["status"] == expected and run["written_upper_bound"] == 80, "Archive status")
        entries = {key: read(base.with_name(base.name + "_details") / (key + ".json")) for key in tasks}
        need(entries.pop("baseline81")["finite_digest"] == run["baseline_finite_digest"] == cat["baseline81"],
             "Inherited digest")
        need(digest(entries) == run["finite_digest"] == cat["finite"], "Receipt digest")
        need(run["source_manifest_sha256"] == sha(raw_manifest) == cat["manifest"], "Receipt source")
        cov = entries["coverage"]
        need(cov == run["coverage"] and cov["closed"] == cov["catalogue"] == 4654
             and not cov["remaining"] and cov["statistics"] == {"base":4298,"bulk":338,"advanced":18},
             "Incomplete proof inventory")
    partial = read(HERE / "finite-replay.json")
    need(partial["status"] == "PASS_NEW_FINITE_CHECKS_ONLY"
         and partial["written_upper_bound"] is None and partial["baseline_finite_digest"] is None
         and partial["source_manifest_sha256"] == cat["manifest"]
         and partial["finite_digest"] == cat["finite"] and partial["coverage"] == cov
         and partial["controls"] == entries["controls"]
         and sorted(t["name"] for t in partial["tasks"]) == sorted(entries),
         "Inconsistent partial receipt")
    return {"inputs":len(files), "from_baseline":reuse, "november_sources":len(required),
            "finite_digest":cat["finite"], "inherited_digest":cat["baseline81"],
            "archived_roots_closed":cov["closed"], "archived_open_roots":cov["remaining"],
            "archived_normal_retried_controls":True, "fresh_replay":False,
            "archived_negative_controls":len(partial["controls"]["rejected"]),
            "december_replay_scope":partial["status"]}


def interface(root):
    for name, result, trees in [("bridge", "bridge", ["repo"]), ("catalogue", "catalogue", ["repo","nov"]),
                                 ("last_root", "root", ["repo","nov"])]:
        script = root / "general" / (name + ".py")
        print("RUN", name, flush=True)
        actual = subprocess.check_output([*FLAGS, str(script), *trees], cwd=root)
        need(json.loads(actual) == read(script.with_name(result + ".json")), "Interface: " + name)
        print("PASS", name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("status","interface","finite","full"), default="status", nargs="?")
    mode = parser.parse_args().mode
    if mode == "status":
        print(json.dumps(stage(), indent=2))
        return
    work = ROOT / ".work"
    work.mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=work, prefix="upper80-"))
    print("Verification folder:", dest, flush=True)
    record = stage(dest)
    if mode in ("interface", "full"):
        interface(dest)
    if mode in ("finite", "full"):
        nov = dest / "nov"
        result = dest / "replay.json"
        cmd = [*FLAGS, "-O", str(nov / "verification/upper80/check.py"), "--output", str(result)]
        if mode == "finite":
            cmd.append("--new-only")
        subprocess.run(cmd, cwd=nov, check=True)
        data = read(result)
        need(data["finite_digest"] == record["finite_digest"], "Arithmetic digest")
        if mode == "full":
            need(data["status"] == "PASS_COMPLETE_FINITE_REPLAY" and data["written_upper_bound"] == 80 and
                 data["baseline_finite_digest"] == record["inherited_digest"], "Incomplete inherited replay")
        else:
            need(data["status"] == "PASS_NEW_FINITE_CHECKS_ONLY" and data["written_upper_bound"] is None,
                 "Wrong verification scope")
    print("PASS_UPPER80_" + mode.upper(), flush=True)


if __name__ == "__main__":
    main()
