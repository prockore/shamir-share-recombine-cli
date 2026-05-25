"""Threshold splitting and recombination of seed material over GF(256).

The module is fully offline and deterministic: share bytes are derived from a
caller supplied seed stream, so identical inputs always yield identical sheets.
"""
