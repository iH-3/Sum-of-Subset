"""Extract a saved research frontier without running a search."""
import argparse
import errno
import gzip
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import record_pool as pool

DEFAULT_PACKET = ROOT / "data/upper80_last_root_incremental_frontier_20261024.json.gz"


def files_in(packet):
    for entry in packet["checkpoints"]:
        yield Path(entry["name"] + ".json.gz"), entry["checkpoint"], "checkpoint"
    for entry in packet.get("auxiliary_files", []):
        path = Path(entry["path"])
        if path.suffix != ".json" or not isinstance(entry["content"], str):
            raise ValueError(f"Invalid partition metadata: {path}")
        json.loads(entry["content"])
        yield path, entry["content"], "text"
    for name, result in packet.get("diagnostics", {}).items():
        yield Path(name + ".json"), json.dumps(result, indent=2) + "\n", "text"
    yield Path("resume_ledger.json"), json.dumps(packet["ledger"], indent=2) + "\n", "text"


def publish(staged, target):
    """Install a complete file without replacing another restore's output."""
    try:
        target.hardlink_to(staged)
    except FileExistsError:
        raise
    except OSError as error:
        if error.errno not in (errno.ENOTSUP, errno.EPERM, errno.EACCES, errno.ENOSYS, errno.EINVAL):
            raise
        # A removable Windows drive may not support hard links.
        with staged.open("rb") as source:
            dest = target.open("xb")
            try:
                with dest:
                    shutil.copyfileobj(source, dest)
            except BaseException:
                target.unlink()
                raise


def restore(packet, destination):
    if packet["format"] != "upper80-open-frontier-v1" or packet["global_upper_bound_certified"] is not False:
        raise ValueError("Unexpected research frontier scope")
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    seen = set()
    with TemporaryDirectory(dir=destination) as staging:
        pending = []
        for relative, value, kind in files_in(packet):
            target = destination / relative
            if (relative.is_absolute() or ".." in relative.parts or not target.resolve().is_relative_to(destination)
                    or target in seen):
                raise ValueError(f"Invalid or repeated frontier path: {relative}")
            seen.add(target)
            if kind == "checkpoint":
                content = pool.canonical(pool.pack(value))
                if target.exists():
                    if pool.canonical(pool.pack(pool.read_gzip(target))) != content:
                        raise ValueError(f"Different checkpoint already exists: {target}")
                    continue
                content = gzip.compress(content, mtime=0)
            elif target.exists():
                if target.read_text(encoding="utf-8") != value:
                    raise ValueError(f"Different metadata already exists: {target}")
                continue
            else:
                content = value.encode("utf-8")
            staged = Path(staging) / str(len(pending))
            staged.write_bytes(content)
            pending.append((target, staged))

        # Only publish complete files. A concurrent restore cannot replace an existing file.
        for target, staged in pending:
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                publish(staged, target)
            except FileExistsError:
                if target.read_bytes() != staged.read_bytes():
                    raise ValueError(f"Concurrent change at {target}") from None

    return {"status": "RESTORED_WITHOUT_SEARCH", "checkpoints": len(packet["checkpoints"]),
            "diagnostics": len(packet.get("diagnostics", {})), "destination": str(destination)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--packet", type=Path, default=DEFAULT_PACKET)
    args = parser.parse_args()
    print(json.dumps(restore(pool.read_gzip(args.packet), args.destination)))


if __name__ == "__main__":
    main()
