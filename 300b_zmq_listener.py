#!/usr/bin/env python3
"""
300b_zmq_listener.py

Listens for ZeroMQ PUSH messages and runs the pipeline via
pipeline_utils.run_pipeline() on each one. See main.py's "autonomous"
mode for the same mechanism with a built-in testing watcher.

PUSH/PULL, not PUB/SUB: PUSH queues messages even if this listener
isn't running yet, delivering them once it connects. PUB/SUB would
silently drop a message sent before a subscriber connects.

The message payload is the capture's JSON CONTENT, saved here into a
new data/in folder -- identical to what main.py does, and to what Lin's
zmq_bridge.py actually sends. This used to treat the payload as a file
path instead, which quietly diverged from the real receiver.
"""

import subprocess

import zmq

import pipeline_utils as pu
from network_config import CAPTURE_BIND_ADDRESS


def main():
    context = zmq.Context()
    receiver = context.socket(zmq.PULL)
    try:
        receiver.bind(CAPTURE_BIND_ADDRESS)
    except zmq.ZMQError as error:
        raise SystemExit(
            f"Could not listen on {CAPTURE_BIND_ADDRESS}: {error}\n"
            "main.py (autonomous mode) is probably already running -- it binds the "
            "same capture port. Use one or the other, not both."
        )

    print(f"Listening on {CAPTURE_BIND_ADDRESS}")
    print("Waiting for new captures. Press Ctrl+C to stop.\n")

    try:
        while True:
            input_path = pu.save_received_capture(receiver.recv_string())
            if not input_path.is_file():
                print(f"Received path does not exist, skipping: {input_path}")
                continue

            pu.describe_input(input_path)
            try:
                pu.run_pipeline(input_path)
            except subprocess.CalledProcessError as error:
                print(f"Pipeline failed for {input_path}: {error}")

            print("Waiting for next capture...\n")

    except KeyboardInterrupt:
        print("\nStopped listening.")
    finally:
        receiver.close()
        context.term()


if __name__ == "__main__":
    main()