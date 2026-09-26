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
        secret = b"alpha bravo charlie delta"
        sheets = split_secret(secret, threshold=3, total=5, seed=SEED)
        self.assertEqual(len(sheets), 5)
        rebuilt = combine_shares([sheets[0], sheets[2], sheets[4]])
        self.assertEqual(rebuilt, secret)
        rebuilt_other = combine_shares([sheets[1], sheets[3], sheets[4]])
        self.assertEqual(rebuilt_other, secret)

    def test_checksum_rejects_corrupted_sheet(self):
        sheets = split_secret(b"seed material", threshold=2, total=3, seed=SEED)
        line = encode_share(sheets[0])
        self.assertEqual(parse_share(line).index, sheets[0].index)
        parts = line.split()
        body = parts[5]
        flipped = ("0" if body[0] != "0" else "1") + body[1:]
        corrupted = " ".join(parts[:5] + [flipped])
        with self.assertRaises(ValueError):
            parse_share(corrupted)

    def test_insufficient_shares_raise(self):
        sheets = split_secret(b"another seed", threshold=3, total=4, seed=SEED)
        with self.assertRaises(ValueError):
            combine_shares(sheets[:2])


if __name__ == "__main__":
    unittest.main()
