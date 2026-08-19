#!/usr/bin/env python3
r"""
300b_zmq_publisher.py

STANDALONE TEST TOOL -- sends one ZeroMQ PUSH message to
300b_zmq_listener.py (or main.py in autonomous mode), simulating what
Lin's real pipeline will eventually send. Not part of the numbered
pipeline itself -- run by hand for testing only.

Sends the file's CONTENT, not its path -- that's what Lin's
zmq_bridge.py actually sends, and a path only means anything on the
sender's own filesystem. This used to send `str(path_json)`, which
main.py (the real receiver) then wrote verbatim into a new path.json,
producing a capture file containing nothing but a Windows path.

Usage:
    python 300b_zmq_publisher.py
    python 300b_zmq_publisher.py data\in\2026-08-07_13-04-06\path.json
"""

import sys
import time
from pathlib import Path

import zmq

import pipeline_utils as pu
from network_config import CAPTURE_CONNECT_ADDRESS, LINGER_MS


def main():
    if len(sys.argv) > 1:
        path_json = Path(sys.argv[1])
    else:
        path_json = pu.latest_input_path()
        print(f"No path given -- auto-picked latest: {path_json}")

    if not path_json.is_file():
        raise FileNotFoundError(f"Not found: {path_json}")

    context = zmq.Context()
    sender = context.socket(zmq.PUSH)
    sender.setsockopt(zmq.LINGER, LINGER_MS)
    sender.connect(CAPTURE_CONNECT_ADDRESS)
    time.sleep(0.5)

    payload = path_json.read_text(encoding="utf-8")
    sender.send_string(payload)
    print(f"Sent contents of {path_json} ({len(payload)} chars) to {CAPTURE_CONNECT_ADDRESS}")

    sender.close()
    context.term()


if __name__ == "__main__":
    main()