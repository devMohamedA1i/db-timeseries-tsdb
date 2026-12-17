"""Gorilla-style TSDB compression."""

from .core import compress_series, compression_stats, decompress_series, downsample

__version__ = "0.1.0"
__all__ = [
    "compress_series",
    "compression_stats",
    "decompress_series",
    "downsample",
]
