# db-timeseries-tsdb

Compact Gorilla-style time-series compressor using delta-of-delta timestamps and XOR float encoding with varints. Written in Python for storage engines, SQLite internals, and caching, it runs locally and its test suite is fully testable offline.

## Problem

Metrics streams are smooth: timestamps tick regularly and floats change little. Delta-of-delta + XOR framing squeezes them far below naive 16-byte points.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compression demo:

```bash
db-timeseries-tsdb --json
```

3. Custom bucket size:

```bash
db-timeseries-tsdb --bucket 900 --json
```

## Architecture

Frame: count, first timestamp varint, first float64. Then per point: zigzag-varint delta-of-delta and varint XOR against previous float bits. Downsampling averages fixed buckets.

## Usage

```python
from db_timeseries_tsdb import compress_series, decompress_series

blob = compress_series(points)
print(decompress_series(blob) == points)
```

CLI flags: `--bucket SECONDS` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
