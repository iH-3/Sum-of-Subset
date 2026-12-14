"""Read a logical JSON proof packet, optionally stored as deterministic gzip.

Checksums used by proof references always concern the decompressed bytes.
Two competing physical versions are rejected instead of silently preferred.
"""
import gzip
from pathlib import Path


def packet_exists(path):
    path=Path(path)
    return path.exists() or Path(str(path)+'.gz').exists()


def packet_bytes(path):
    path=Path(path)
    if path.suffix=='.gz':
        logical=path.with_suffix('')
        if logical.exists():raise ValueError('ambiguous plain/compressed proof packet: '+str(logical))
        return gzip.decompress(path.read_bytes())
    compressed=Path(str(path)+'.gz')
    if path.exists():
        if compressed.exists():raise ValueError('ambiguous plain/compressed proof packet: '+str(path))
        return path.read_bytes()
    return gzip.decompress(compressed.read_bytes())
