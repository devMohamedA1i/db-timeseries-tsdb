import json

from db_timeseries_tsdb import compress_series, compression_stats, decompress_series, downsample
from db_timeseries_tsdb.cli import main


def test_roundtrip_exact():
    points = [(1700000000 + i * 60, 100.0 + i * 0.5) for i in range(50)]
    points.append((1700000000 + 9999, -3.14159))
    blob = compress_series(points)
    assert decompress_series(blob) == points


def test_compression_beats_raw_and_downsample():
    points = [(i * 60, 10.0) for i in range(100)]
    stats = compression_stats(points)
    assert stats["compressed_bytes"] < stats["raw_bytes"]
    bucketed = downsample(points, 600)
    assert bucketed[0] == (0, 10.0)
    assert len(bucketed) == 10


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["points"] == 20
