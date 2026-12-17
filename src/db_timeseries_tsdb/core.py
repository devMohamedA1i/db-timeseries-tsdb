"""Gorilla-style delta-of-delta timestamp + XOR float compression."""

from __future__ import annotations

import struct


def _zigzag_encode(value):
    return (value << 1) ^ (value >> 63) if value >= 0 else ((-value << 1) - 1)


def _zigzag_decode(value):
    return (value >> 1) ^ -(value & 1)


def _varint_bytes(value):
    out = bytearray()
    value &= (1 << 64) - 1
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            break
    return bytes(out)


def _read_varint(data, offset):
    result = 0
    shift = 0
    while True:
        byte = data[offset]
        offset += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            break
        shift += 7
    return result, offset


def _xor_bits(value):
    return struct.unpack(">Q", struct.pack(">d", float(value)))[0]


def compress_series(points):
    """points: [(timestamp, value)] -> bytes (Gorilla-inspired)."""
    pts = [(int(ts), float(v)) for ts, v in points or []]
    if not pts:
        return struct.pack(">I", 0)
    chunks = [struct.pack(">I", len(pts))]
    first_ts, first_val = pts[0]
    chunks.append(_varint_bytes(first_ts))
    chunks.append(struct.pack(">d", first_val))
    prev_ts = first_ts
    prev_delta = 0
    prev_bits = _xor_bits(first_val)
    for ts, val in pts[1:]:
        delta = ts - prev_ts
        delta_of_delta = delta - prev_delta
        chunks.append(_varint_bytes(_zigzag_encode(delta_of_delta)))
        bits = _xor_bits(val)
        chunks.append(_varint_bytes(bits ^ prev_bits))
        prev_ts = ts
        prev_delta = delta
        prev_bits = bits
    return b"".join(chunks)


def decompress_series(data):
    if len(data) < 4:
        return []
    (count,) = struct.unpack_from(">I", data, 0)
    if count == 0:
        return []
    offset = 4
    ts, offset = _read_varint(data, offset)
    (value,) = struct.unpack_from(">d", data, offset)
    offset += 8
    points = [(ts, value)]
    prev_delta = 0
    prev_bits = _xor_bits(value)
    for _ in range(count - 1):
        encoded, offset = _read_varint(data, offset)
        delta_of_delta = _zigzag_decode(encoded)
        delta = prev_delta + delta_of_delta
        ts = ts + delta
        xor_value, offset = _read_varint(data, offset)
        bits = prev_bits ^ xor_value
        value = struct.unpack(">d", struct.pack(">Q", bits & ((1 << 64) - 1)))[0]
        points.append((ts, value))
        prev_delta = delta
        prev_bits = bits
    return points


def compression_stats(points):
    raw = 16 * len(points or [])
    comp = len(compress_series(points))
    return {
        "points": len(points or []),
        "raw_bytes": raw,
        "compressed_bytes": comp,
        "ratio": round(comp / raw, 4) if raw else 0.0,
    }


def downsample(points, bucket_seconds):
    buckets = {}
    for ts, value in points or []:
        bucket = int(ts) // int(bucket_seconds) * int(bucket_seconds)
        buckets.setdefault(bucket, []).append(float(value))
    return [(b, round(sum(vals) / len(vals), 10)) for b, vals in sorted(buckets.items())]
