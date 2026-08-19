"""
NETWORK CONFIG

Every port and address this repo uses, in ONE place -- the network
equivalent of fixed_geometry.py. Nothing else should hardcode a port;
scripts import from here instead, so a port can never be changed in one
file and silently missed in another.

*** WHY THESE NUMBERS ***

Several repos live side by side on this machine and are regularly run at
the same time. The two ZeroMQ ports below are a shared CONTRACT with
Lin's pipeline; the two ROS ports are private to this repo and were
deliberately moved OFF the defaults so both stacks can be up at once.

| Port    | Used here for                  | Who else touches it                        |
|--------:|--------------------------------|--------------------------------------------|
| `5557`  | captures in (we bind PULL)     | Lin's `zmq_bridge.py` connects PUSH here    |
| `5558`  | next tile out (we connect PUSH)| Lin's `zmq_bridge.py` binds PULL here       |
| `9190`  | rosbridge websocket (host side)| ours alone -- Lin's stack keeps `9090`      |
| `11411` | roscore (host side)            | ours alone -- Lin's stack keeps `11311`     |

Lin's apps also serve HTTP on `5005-5008` (depth_cam-to-robot) and
`5105-5108` (tracking/projecting). Nothing here goes near those.

*** THE TWO ZEROMQ PORTS ARE A CONTRACT ***
5557 and 5558 must match `CHARLOTTE_ADDRESS` / `RECEIVE_ADDRESS` in
Lin's `zmq_bridge.py`. Changing either side alone breaks the loop
silently -- messages just never arrive, with no error. Change both, or
neither.

*** THE TWO ROS PORTS ARE OURS ***
9190/11411 are host-side mappings only -- INSIDE the Docker network the
containers still talk on the standard 9090/11311, which is why
`ROS_MASTER_URI` in docker-compose.yml still says 11311 and does not
need to change. Only the left-hand side of the `ports:` mappings and
`ROS_BRIDGE_PORT` below have to agree.
"""

############## ZeroMQ -- shared with Lin's pipeline ##############

CAPTURE_PORT = 5557   # inbound: a captured drawing arrives
TILE_PORT = 5558      # outbound: the next tile to capture on

# We are the stable, always-listening side for captures, so we bind.
CAPTURE_BIND_ADDRESS = f"tcp://127.0.0.1:{CAPTURE_PORT}"
CAPTURE_CONNECT_ADDRESS = f"tcp://127.0.0.1:{CAPTURE_PORT}"

# Lin is the stable, always-listening side for tiles, so she binds and
# we connect -- the reverse of the inbound direction.
TILE_BIND_ADDRESS = f"tcp://127.0.0.1:{TILE_PORT}"
TILE_CONNECT_ADDRESS = f"tcp://127.0.0.1:{TILE_PORT}"

# Max milliseconds a PUSH socket waits on close trying to deliver an
# unsent message. ZeroMQ's default is "wait forever", which silently
# freezes the whole pipeline when no receiver is connected. Set this on
# EVERY sender.
LINGER_MS = 1000

############## ROS / rosbridge -- private to this repo ##############

ROS_HOST = "127.0.0.1"      # the machine running OUR containers, never the robot's own IP
ROS_BRIDGE_PORT = 9190      # must match the host side of ros-bridge's port mapping
ROS_MASTER_PORT = 11411     # must match the host side of ros-master's port mapping

ROS_NAMESPACE = "/rob1"     # must match `namespace:=rob1` in docker/docker-compose.yml


############## Two-machine setup ##############
# Only the ZeroMQ addresses change; the ROS ports stay local either way,
# because the containers always run on the same machine as this code.
#
#   CAPTURE_BIND_ADDRESS  -> "tcp://*:5557"          (listen on every interface)
#   TILE_CONNECT_ADDRESS  -> "tcp://<Lin's IP>:5558"
#
# No internet needed -- a router or a direct cable is enough. The usual
# thing that breaks it is a firewall blocking the port.
