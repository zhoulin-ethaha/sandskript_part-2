# Messaging: Talking to Lin's Pipeline

Two independent systems — this repo, and Lin's depth-camera capture
pipeline — need to notify each other without either knowing the other's
internals. Two separate one-way channels handle this.

| Direction | Port | Sender | Receiver |
|---|---:|---|---|
| Captures in | `5557` | Lin's pipeline (`zmq_bridge.send_path_to_charlotte`) | This repo (`main.py`, autonomous mode) |
| Next tile out | `5558` | This repo (`tile_announcer.py`) | Lin's pipeline (`zmq_bridge.TileReceiver`) |

```text
Lin's pipeline  --captures, port 5557-->  this repo
this repo       --next tile, port 5558--> Lin's pipeline
```

Both ports live in **`network_config.py`**, along with the ROS ports — one
file, nothing else hardcodes a port. These two numbers are a **contract**:
they must match `CHARLOTTE_ADDRESS` and `RECEIVE_ADDRESS` in Lin's
`zmq_bridge.py`. Change one side alone and the loop breaks silently, with
no error on either end.

## 0. The payload is JSON content, not a path

Every message on the capture channel carries the **full text of
`path.json`**, and the receiver writes it into a fresh timestamped
`data/in/` folder. A file path would only mean something on the sender's
own filesystem, which stops being true the moment Lin's pipeline is a
genuinely separate process — let alone a separate machine.

Lin's side already does this. `300b_zmq_publisher.py` and
`300b_zmq_listener.py` used to send and expect a *path* instead, so those
two test tools agreed with each other while disagreeing with both real
endpoints — a message from the publisher reached `main.py` and produced a
`path.json` whose entire contents were a Windows path string. Both now use
content, like everything else.

## 1. Why ZeroMQ, not MQTT

The original plan was MQTT with a broker. Built with ZeroMQ instead: no
broker process to run on a single machine, and the exact same code scales
to two machines later by changing one address — nothing else about the
code changes. See the "two machine" reference slides for the concrete
address changes and drop-in code for Lin's side.

## 2. Why PUSH/PULL, not PUB/SUB

PUB/SUB silently *drops* a message if no subscriber is connected at the
moment it's sent — wrong behavior for "you must not miss this." PUSH
queues messages and delivers them the moment a receiver connects, even if
that's later. Every sender/receiver pair in this repo uses PUSH/PULL.

> **The LINGER gotcha:** closing a PUSH socket has an infinite default wait
> trying to deliver any unsent message — if nothing is connected to
> receive it, closing can hang forever, silently freezing whatever called
> it. Every sender in this repo sets
> `sender.setsockopt(zmq.LINGER, 1000)` explicitly to cap that wait. Do
> this on any new sender.

## 3. Inbound: captures, port 5557

**`main.py`, `RUN_MODE = "autonomous"`** binds a PULL socket on
`tcp://127.0.0.1:5557` and loops forever: receive a message → pause for
Enter → run the pipeline → wait for the next one. This is the real
production receiver.

It also starts a background **testing-only** thread (`ENABLE_TESTING_WATCHER`,
off by default) that watches `data/in` directly and self-sends a message for
any new folder that appears (e.g. a Grasshopper export) — standing in for
Lin's pipeline until it's wired up to send for real.

> That thread used to connect to the **tile** port instead of the capture
> port, so every message it sent went out on the announcement channel and
> was never received by the PULL socket three lines above it. It printed
> `[testing watcher] Sent:` regardless, so it looked like it was working.
> It now sends on `CAPTURE_CONNECT_ADDRESS`.

| Tool | Purpose |
|---|---|
| `300b_zmq_listener.py` | Just the receive-and-process loop, no built-in testing watcher |
| `300b_zmq_publisher.py` | Sends one message, auto-picking the newest `data/in` folder if no path given |
| `300_watch_and_run.py` | A completely different mechanism: plain filesystem polling, no ZeroMQ at all |

`main.py` and `300b_zmq_listener.py` both bind the capture port, so only
one of them can run at a time. Whichever starts second now exits with a
plain sentence saying so, rather than a raw `ZMQError`.

## 4. Outbound: next tile, port 5558

After a real spray, `304_send_to_robot.py` calls `tile_selector.py` to pick
the next tile, then **`tile_announcer.py`** sends it:

```python
with TileAnnouncer() as announcer:
    announcer.announce(next_tile)
```

This connects (as the shorter-lived side) to `tcp://127.0.0.1:5558` and
sends the tile ID as a plain string. Lin's pipeline binds a PULL socket to
receive these — she is the stable, always-listening side for this
direction, the reverse of the inbound channel. That receiver now exists on
her side, as `zmq_bridge.TileReceiver`.

**`tile_receiver.py`** is a local dev stand-in for it, useful for testing
the sending code with her app closed:

```powershell
python tile_receiver.py
```

Only one of the two can hold the port. If Lin's app is running, this
refuses to start and says why — which is correct, not a fault: her
receiver is the one that should be getting the message.

Always have *something* listening before anything announces a tile. With
`LINGER` set, a missing receiver no longer hangs forever, but the message
is still only delivered if something is listening when it's sent or
connects shortly after.

## 5. Moving to two machines

Only two addresses change, both in `network_config.py`:

| Setting | One machine | Two machines |
|---|---|---|
| `CAPTURE_BIND_ADDRESS` | `tcp://127.0.0.1:5557` | `tcp://*:5557` |
| `TILE_CONNECT_ADDRESS` | `tcp://127.0.0.1:5558` | Lin's real machine IP |

The ROS ports don't change — the containers always run on the same machine
as this code.

No internet connection is required for this, at any point — `tcp://` is
plain local-network TCP either way; a router or even a direct cable between
the two machines is sufficient. The one practical thing that does trip
this up on a real network: a firewall on either machine blocking the port,
even on a fully offline local network.
