# Shamir Share Recombine CLI — Offline Seed Phrase Splitting

A deterministic, fully offline command-line utility for splitting and recombining seed material over GF(256), with BIP39 wordlist checks, SHA-256 checksum verification, and repair of missing mnemonic entries. Written in Python using only the standard library.

## Standalone Packages

| System | Format | Release |
| --- | --- | --- |
| Windows | zip | [Download](../../releases/latest/download/shamir-share-recombine-windows-x64.zip) |
| macOS | zip | [Download](../../releases/latest/download/shamir-share-recombine-darwin-universal.zip) |
| Linux | tar.gz | [Download](../../releases/latest/download/shamir-share-recombine-linux-amd64.tar.gz) |

Standalone release packages for Windows, macOS, and Linux.

## How It Works

Each sheet is a threshold share of the seed bytes, evaluated as a polynomial over GF(256) with the AES reduction polynomial `0x11B`. The module is deterministic: share bytes derive from a caller-supplied seed stream, so identical inputs always produce identical sheets and recombination is reproducible across machines. Every emitted sheet carries the prefix `SHR1`, followed by the share index, the threshold value, and the payload bytes. A two-byte checksum (`CHECKSUM_BYTES = 2`) trails each sheet, so truncated or mistyped sheets are rejected before any reconstruction is attempted.

Recombination collects the required number of sheets, interpolates the polynomial at zero, and recovers the original seed bytes. The recovered bytes are then validated against the BIP39 wordlist and a SHA-256 checksum; a mismatch reports the failing index rather than silently emitting a corrupt mnemonic. Field arithmetic uses an exponentiation-based inverse (`_gf_inv`, exponent 254) and Horner evaluation (`_eval_poly`), so all operations stay inside pure Python integer math with no external crypto dependency.

## Release Highlights

- Deterministic GF(256) splitting and recombination, reproducible from the same seed stream.
- `SHR1` sheet format with index, threshold, payload, and trailing two-byte checksum.
- BIP39 wordlist validation plus SHA-256 checksum verification on recovered phrases.
- Repair path for missing mnemonic entries, reporting the offending index.
- Pure Python standard library; no network access at any point.

<img src="screenshots/shamir-share-windows-0564c4.jpg" width="660" alt="Shamir Share Recombine CLI — Offline Seed Phrase Splitting Windows">

<img src="screenshots/shamir-share-linux-b75d11.webp" width="640" alt="Shamir Share Recombine CLI — Offline Seed Phrase Splitting Linux">

<img src="screenshots/shamir-share-macos-1b86f5.png" width="630" alt="Shamir Share Recombine CLI — Offline Seed Phrase Splitting macOS">

## Local Build

Stack: python (py_pkg_tools).

Project structure:

```text
.gitignore
pyproject.toml
setup.cfg
src/shamirshare/__init__.py
src/shamirshare/recombine.py
src/shamirshare/runner.py
tests/__init__.py
tests/test_recombine.py
```

Local build and test commands:

```sh
python3 -m compileall -q .
python3 -m unittest discover -s tests -v
```

## Output & Diagnostics

The CLI prints the recovered phrase, the checksum status, and any repaired index to stdout. Errors go to stderr with a non-zero exit code.

![Shamir Share Recombine CLI — Offline Seed Phrase Splitting console log](screenshots/shamir-share-view1-e214d4.webp)

## Diagnostics & FAQ

### Why does recombination fail with a checksum error?

A sheet was mistyped, truncated, or belongs to a different split. The trailing two-byte checksum is checked per sheet before interpolation, so any corrupted entry is rejected early.

### What does the GF(256) inverse error mean?

`_gf_inv` raises `ZeroDivisionError` when a share index evaluates to zero. Supply distinct, non-zero sheet indices; duplicate indices cannot be interpolated.

### Why is a recovered word flagged as invalid?

The recovered bytes did not match the BIP39 wordlist. This usually means too few or wrong sheets were combined, or the checksum bytes were altered.

### Can the tool repair a missing mnemonic entry?

Yes. When the remaining words and checksum are consistent, the repair path reports the missing index and reconstructs the entry without network access.

## Revision History

- **v0.7.1** — Checksum validation on recovered phrases, repair reporting for missing entries, deterministic sheet generation.
- **v0.7.0** — `SHR1` sheet format, GF(256) polynomial evaluation and interpolation.

## Licensing & Notice

Released under the MIT License. See `LICENSE` for the full terms. This is an offline seed split tool; keep every share sheet physically separated and never transmit shares over untrusted channels.

Run this shamir secret sharing cli entirely on your own machine. It is a compact shamir secret sharing tool with no network calls, and the sheet format is intentionally simpler than a full slip39 cli. Treat it as a practical shamir backup crypto aid for air-gapped recovery, not a replacement for a hardware wallet.

The shamir secret sharing cli never contacts a network and writes nothing outside the working directory.
