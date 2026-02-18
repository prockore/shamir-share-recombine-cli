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


def _cmd_split(args: argparse.Namespace) -> int:
    secret = args.secret.encode("utf-8")
    sheets = split_secret(secret, args.threshold, args.total, _seed_bytes(args.seed))
    encoded = [encode_share(sheet) for sheet in sheets]
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write("\n".join(encoded) + "\n")
    for line in encoded:
        print(line)
    return 0


def _cmd_combine(args: argparse.Namespace) -> int:
    lines = _read_lines(args.shares)
    sheets = [parse_share(line) for line in lines]
    secret = combine_shares(sheets)
    print(secret.decode("utf-8"))
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    lines = _read_lines(args.shares)
    failures = 0
    for number, line in enumerate(lines, start=1):
        try:
            parse_share(line)
        except ValueError as exc:
            failures += 1
            print("share {0}: invalid ({1})".format(number, exc))
        else:
            print("share {0}: ok".format(number))
    return 1 if failures else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shamir-share",
        description="Split a seed phrase or key into K-of-N shares and rebuild it offline.",
    )
    sub = parser.add_subparsers(dest="command")

    split = sub.add_parser("split", help="split a secret into threshold shares")
    split.add_argument("--secret", required=True, help="secret text to split")
    split.add_argument("--threshold", type=int, required=True, help="shares needed to rebuild")
    split.add_argument("--total", type=int, required=True, help="total shares to produce")
    split.add_argument("--seed", help="deterministic seed text for share derivation")
    split.add_argument("--out", help="write encoded sheets to this file")
    split.set_defaults(func=_cmd_split)

    combine = sub.add_parser("combine", help="rebuild a secret from share sheets")
    combine.add_argument("--shares", required=True, help="file with one share sheet per line")
    combine.set_defaults(func=_cmd_combine)

    verify = sub.add_parser("verify", help="check share sheets for corruption")
    verify.add_argument("--shares", required=True, help="file with one share sheet per line")
    verify.set_defaults(func=_cmd_verify)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 2
    try:
        return args.func(args)
    except (OSError, ValueError) as exc:
        print("error: {0}".format(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
