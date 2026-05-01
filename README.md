# Shamir Share Recombine CLI — Offline Seed Phrase Splitting

A deterministic, fully offline command-line utility for splitting and recombining seed material over GF(256), with BIP39 wordlist checks, SHA-256 checksum verification, and repair of missing mnemonic entries. Written in Python using only the standard library.

## How It Works

Each sheet is a threshold share of the seed bytes, evaluated as a polynomial over GF(256) with the AES reduction polynomial `0x11B`. The module is deterministic: share bytes derive from a caller-supplied seed stream, so identical inputs always produce identical sheets and recombination is reproducible across machines. Every emitted sheet carries the prefix `SHR1`, followed by the share index, the threshold value, and the payload bytes. A two-byte checksum (`CHECKSUM_BYTES = 2`) trails each sheet, so truncated or mistyped sheets are rejected before any reconstruction is attempted.

