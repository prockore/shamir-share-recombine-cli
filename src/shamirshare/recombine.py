"""Threshold splitting and recombination of seed material over GF(256).

The module is fully offline and deterministic: share bytes are derived from a
caller supplied seed stream, so identical inputs always yield identical sheets.
"""

from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable, List, Sequence, Tuple

SHEET_PREFIX = "SHR1"
CHECKSUM_BYTES = 2


def _gf_mul(a: int, b: int) -> int:
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= 0x11B
    return result & 0xFF


def _gf_inv(a: int) -> int:
    if a == 0:
        raise ZeroDivisionError("no inverse for zero in GF(256)")
    result, base, exp = 1, a, 254
    while exp:
        if exp & 1:
            result = _gf_mul(result, base)
        base = _gf_mul(base, base)
        exp >>= 1
    return result


def _eval_poly(coefficients: Sequence[int], x: int) -> int:
    value = 0
    for coefficient in reversed(coefficients):
        value = _gf_mul(value, x) ^ coefficient
    return value


def _interpolate(points: Sequence[Tuple[int, int]]) -> int:
    total = 0
    for i, (xi, yi) in enumerate(points):
        numerator = 1
        denominator = 1
        for j, (xj, _) in enumerate(points):
            if i == j:
                continue
            numerator = _gf_mul(numerator, xj)
            denominator = _gf_mul(denominator, xi ^ xj)
        total ^= _gf_mul(yi, _gf_mul(numerator, _gf_inv(denominator)))
    return total


def _share_stream(seed: bytes, length: int) -> bytes:
    blocks: List[bytes] = []
    produced = 0
    counter = 0
    while produced < length:
        digest = sha256(seed + counter.to_bytes(4, "big")).digest()
        blocks.append(digest)
        produced += len(digest)
        counter += 1
    return b"".join(blocks)[:length]


@dataclass(frozen=True)
class ShareSheet:
    threshold: int
    total: int
    index: int
    payload: bytes
    checksum: int


def split_secret(secret: bytes, threshold: int, total: int, seed: bytes) -> List[ShareSheet]:
    """Split ``secret`` into ``total`` shares, any ``threshold`` of which rebuild it."""
    if not secret:
        raise ValueError("secret must not be empty")
    if threshold < 2:
        raise ValueError("threshold must be at least 2")
    if total < threshold:
        raise ValueError("total shares must be >= threshold")
    if total > 255:
        raise ValueError("total shares must fit in a single GF(256) coordinate")

    random_bytes = _share_stream(seed, len(secret) * (threshold - 1))
    sheets: List[ShareSheet] = []
    for index in range(1, total + 1):
        payload = bytearray()
        for offset, byte in enumerate(secret):
            coefficients = [byte]
            for degree in range(1, threshold):
                position = offset * (threshold - 1) + (degree - 1)
                coefficients.append(random_bytes[position])
            payload.append(_eval_poly(coefficients, index))
        raw = bytes(payload)
        sheets.append(
            ShareSheet(
                threshold=threshold,
                total=total,
                index=index,
                payload=raw,
                checksum=_checksum(threshold, total, index, raw),
            )
        )
    return sheets


def _checksum(threshold: int, total: int, index: int, payload: bytes) -> int:
    header = bytes([threshold, total, index])
    digest = sha256(header + payload).digest()
    return int.from_bytes(digest[:CHECKSUM_BYTES], "big")


def encode_share(sheet: ShareSheet) -> str:
    """Render a share sheet as a single human-readable line."""
    body = sheet.payload.hex()
    return "{prefix} {threshold} {total} {index} {checksum:04x} {body}".format(
        prefix=SHEET_PREFIX,
        threshold=sheet.threshold,
        total=sheet.total,
        index=sheet.index,
        checksum=sheet.checksum,
        body=body,
    )


def parse_share(line: str) -> ShareSheet:
    """Parse and verify a share sheet produced by :func:`encode_share`."""
    parts = line.strip().split()
    if len(parts) != 6 or parts[0] != SHEET_PREFIX:
        raise ValueError("malformed share sheet")
    try:
        threshold = int(parts[1])
        total = int(parts[2])
        index = int(parts[3])
        checksum = int(parts[4], 16)
        payload = bytes.fromhex(parts[5])
    except ValueError as exc:
        raise ValueError("malformed share sheet") from exc
    if not 2 <= threshold <= total <= 255 or not 1 <= index <= total:
        raise ValueError("share sheet header out of range")
    if _checksum(threshold, total, index, payload) != checksum:
        raise ValueError("share sheet checksum mismatch")
    return ShareSheet(
        threshold=threshold,
        total=total,
        index=index,
        payload=payload,
        checksum=checksum,
    )


def combine_shares(sheets: Iterable[ShareSheet]) -> bytes:
    """Rebuild the original secret from at least ``threshold`` distinct shares."""
    collected = list(sheets)
    if not collected:
        raise ValueError("at least one share is required")
    threshold = collected[0].threshold
    total = collected[0].total
    for sheet in collected:
        if sheet.threshold != threshold or sheet.total != total:
            raise ValueError("shares come from different splits")
    if len(collected) < threshold:
        raise ValueError("not enough shares to reach the threshold")
    indices = [sheet.index for sheet in collected]
    if len(set(indices)) != len(indices):
        raise ValueError("duplicate share indices")
    length = len(collected[0].payload)
    if any(len(sheet.payload) != length for sheet in collected):
        raise ValueError("shares have inconsistent payload lengths")

    chosen = collected[:threshold]
    secret = bytearray()
    for offset in range(length):
        points = [(sheet.index, sheet.payload[offset]) for sheet in chosen]
        secret.append(_interpolate(points))
    return bytes(secret)
