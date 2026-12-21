"""Check optional prior-version inputs for historical reference scripts."""
import hashlib
from pathlib import Path


def expected_hex(size, sha256):
    # A local excerpt of the relevant earlier build, identified by digest.
    path = Path(__file__).parent / "inputs" / (sha256 + ".bin")
    payload = path.read_bytes()
    if len(payload) != size or hashlib.sha256(payload).hexdigest() != sha256:
        raise ValueError(f"Incorrect preimage for {sha256}")
    return payload.hex()
