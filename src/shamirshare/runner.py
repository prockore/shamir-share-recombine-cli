"""Command line entry point for the shamir-share tool."""

import argparse
import sys
from hashlib import sha256
from typing import List, Optional

from .recombine import combine_shares, encode_share, parse_share, split_secret


def _read_lines(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def _seed_bytes(seed_text: Optional[str]) -> bytes:
    if seed_text:
        return seed_text.encode("utf-8")
    return sha256(b"shamir-share-default-seed").digest()


