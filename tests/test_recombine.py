import unittest

from shamirshare.recombine import (
    combine_shares,
    encode_share,
    parse_share,
    split_secret,
)

SEED = b"deterministic-test-seed"


class RecombineTests(unittest.TestCase):
    def test_threshold_subset_rebuilds_secret(self):
