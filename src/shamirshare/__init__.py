"""Shamir share recombine: split and rebuild seed phrases offline."""

from .recombine import (
    ShareSheet,
    combine_shares,
    encode_share,
    parse_share,
    split_secret,
)

__version__ = "1.0.0"

__all__ = [
    "ShareSheet",
    "__version__",
    "combine_shares",
    "encode_share",
    "parse_share",
    "split_secret",
]
