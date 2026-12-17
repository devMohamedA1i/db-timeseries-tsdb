"""CLI for db-timeseries-tsdb."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import compress_series, compression_stats, decompress_series, downsample

DEMO = [(1700000000 + i * 60, 100.0 + i * 0.5) for i in range(20)]


def build_parser():
    p = argparse.ArgumentParser(prog="db-timeseries-tsdb", description="Gorilla compression demo.")
    p.add_argument("--bucket", type=int, default=300)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    blob = compress_series(DEMO)
    restored = decompress_series(blob)
    assert restored == DEMO
    result = {**compression_stats(DEMO), "downsampled": downsample(restored, args.bucket)}
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
