#!/usr/bin/env python3
"""
tile_receiver.py

Receives tile announcements sent by tile_announcer.py. This is a
DEV STAND-IN for Lin's real receiver -- it lets you confirm the sending
side works without her app running at all.

*** ONLY ONE OF THE TWO CAN RUN ***
Lin's app (zmq_bridge.TileReceiver) binds this same port for real. If
her app is up, this will refuse to start -- that's correct, not a bug:
her receiver is the one that should get the message. Close her app
first if you specifically want to test against this stand-in.

Usage:
    python tile_receiver.py
"""

import zmq

from network_config import TILE_BIND_ADDRESS


def main():
    context = zmq.Context()
    receiver = context.socket(zmq.PULL)
    try:
        receiver.bind(TILE_BIND_ADDRESS)
    except zmq.ZMQError as error:
        raise SystemExit(
            f"Could not listen on {TILE_BIND_ADDRESS}: {error}\n"
            "Lin's app is probably already running and holding the tile port -- "
            "in which case her receiver is getting the announcements and this "
            "stand-in isn't needed. Close her app first to test against this one."
        )

    print(f"Listening for tile announcements on {TILE_BIND_ADDRESS}")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            tile_id = receiver.recv_string()
            print(f"Received tile announcement: tile {tile_id}")
    except KeyboardInterrupt:
        print("\nStopped listening.")
    finally:
        receiver.close()
        context.term()


if __name__ == "__main__":
    main()