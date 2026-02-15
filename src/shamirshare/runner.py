"""Command line entry point for the shamir-share tool."""

import argparse
import sys
from hashlib import sha256
from typing import List, Optional

from .recombine import combine_shares, encode_share, parse_share, split_secret


