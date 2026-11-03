# Shamir Share Recombine CLI — Offline Seed Phrase Splitting

A stdlib-only Python command line tool that splits a seed phrase or private key into K-of-N threshold shares, verifies each printed share sheet, and rebuilds the original material offline. Shares are encoded as compact human-readable lines with a built-in checksum, so any threshold subset can be checked before recombination.

## Download

| System | Format | Release |
| --- | --- | --- |
| Windows | zip | [Download](../../releases/latest/download/shamir-share-win-x64.zip) |
| macOS | zip | [Download](../../releases/latest/download/shamir-share-macos-universal.zip) |
| Linux | tar.gz | [Download](../../releases/latest/download/shamir-share-linux-x86_64.tar.gz) |

## What's New

<img src="screenshots/shamir-share-windows-0564c4.jpg" width="660" alt="Shamir Share Recombine CLI — Offline Seed Phrase Splitting Windows">

<img src="screenshots/shamir-share-linux-b75d11.webp" width="640" alt="Shamir Share Recombine CLI — Offline Seed Phrase Splitting Linux">

<img src="screenshots/shamir-share-macos-1b86f5.png" width="630" alt="Shamir Share Recombine CLI — Offline Seed Phrase Splitting macOS">

Version v1.0.0 introduces deterministic GF(256) share derivation, per-sheet checksum verification, and flag-based split, combine and verify commands. The splitter works entirely offline, never writes the secret to disk, and prints one share sheet per line so shares can be copied to paper or separate media.

## Output

![Shamir Share Recombine CLI — Offline Seed Phrase Splitting console log](screenshots/shamir-share-view1-e214d4.webp)

Each share sheet prints as a single line: the `SHR1` prefix, threshold, total, index, checksum and hex payload. Recombining any threshold subset reproduces the original secret exactly, while a missing or mistyped share is rejected by the checksum before decoding.

## Changelog

- v1.0.0: initial release with threshold splitting, share encoding, verification and recombination.
- v1.0.0: added checksum validation on every share sheet and clear error codes for bad input.
- v1.0.0: added unit tests covering GF(256) arithmetic and round-trip recombination.

## Local Build

```
pyproject.toml
setup.cfg
src/shamirshare/__init__.py
src/shamirshare/recombine.py
src/shamirshare/runner.py
tests/test_recombine.py
```

Run the test suite with `python3 -m unittest discover -s tests -v` and byte-compile the package with `python3 -m compileall -q .`. No third-party packages are required; Python 3.9 or newer is sufficient.

## License

Released under the MIT License. See [LICENSE](LICENSE).
