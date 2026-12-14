#!/usr/bin/env python3
"""Check the Z-Stack coordinator and reset it when it is stuck.

Reviewed excerpt from a privately operated Ansible repository; the code is
unchanged and the comments are translated from the original German.

Managed by Ansible (role zigbee2mqtt). Read-mostly: a SYS_RESETREQ (firmware
soft reset) is sent ONLY when the chip is stuck in state COORD_STARTING. It
NEVER erases NVRAM, never changes the network key and never discards pairings.

Background: if Z2M aborts commissioning on a timeout, the chip stays in
COORD_STARTING. Every subsequent start then fails with "network commissioning
timed out - most likely network with the same panId or extendedPanId already
exists nearby", even though no foreign network exists.

Exit 0 = coordinator ready (state HOLD or ZB_COORD), otherwise exit 1.
Prints "changed" on stdout when a reset was necessary.
"""
import os
import sys
import termios
import time

STATE_HOLD = 0
STATE_COORD_STARTING = 8
STATE_ZB_COORD = 9
NAMES = {
    0: "HOLD", 1: "INIT", 2: "NWK_DISC", 3: "NWK_JOINING", 4: "NWK_REJOIN",
    5: "END_DEVICE_UNAUTH", 6: "END_DEVICE", 7: "ROUTER",
    8: "COORD_STARTING", 9: "ZB_COORD", 10: "NWK_ORPHAN",
}


def open_raw(path, baud=115200):
    fd = os.open(path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    a = termios.tcgetattr(fd)
    speed = getattr(termios, f"B{baud}")
    cc = list(a[6])
    cc[termios.VMIN] = 0
    cc[termios.VTIME] = 0
    termios.tcsetattr(fd, termios.TCSANOW,
                      [0, 0, termios.CS8 | termios.CREAD | termios.CLOCAL, 0,
                       speed, speed, cc])
    termios.tcflush(fd, termios.TCIOFLUSH)
    return fd


def frame(cmd0, cmd1, data=b""):
    body = bytes([len(data), cmd0, cmd1]) + data
    fcs = 0
    for b in body:
        fcs ^= b
    return b"\xFE" + body + bytes([fcs])


def collect(fd, payload=None, wait=2.0):
    if payload is not None:
        termios.tcflush(fd, termios.TCIOFLUSH)
        os.write(fd, payload)
    end = time.time() + wait
    buf = b""
    while time.time() < end:
        try:
            chunk = os.read(fd, 512)
            if chunk:
                buf += chunk
        except BlockingIOError:
            pass
        time.sleep(0.02)
    return buf


def device_state(fd):
    raw = collect(fd, frame(0x27, 0x00), 1.5)
    idx = raw.find(b"\xFE\x0E\x67\x00")
    if idx < 0:
        return None
    return raw[idx + 4:][12]


def main():
    if len(sys.argv) < 2:
        print("Usage: coordinator_check.py <serial-port>", file=sys.stderr)
        return 2
    dev = sys.argv[1]
    if not os.path.exists(dev):
        print(f"Serial port missing: {dev}", file=sys.stderr)
        return 1

    try:
        fd = open_raw(dev)
    except OSError as exc:
        # If Z2M is already running it holds the port. That is not an error.
        print(f"Port busy or not openable ({exc}); no action.")
        return 0

    try:
        state = device_state(fd)
        if state is None:
            print("No response from the coordinator; no action.")
            return 0

        print(f"Coordinator state: {state} ({NAMES.get(state, '?')})")
        if state in (STATE_HOLD, STATE_ZB_COORD):
            return 0
        if state != STATE_COORD_STARTING:
            print(f"Unexpected state {state}; no reset triggered.")
            return 0

        print("Stuck coordinator detected, sending SYS_RESETREQ (soft reset).")
        collect(fd, frame(0x41, 0x00, bytes([0x01])), 4.0)
        time.sleep(1.5)
        after = device_state(fd)
        print(f"State after reset: {after} ({NAMES.get(after, '?') if after is not None else '?'})")
        if after in (STATE_HOLD, STATE_ZB_COORD):
            print("changed")
            return 0
        return 1
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
