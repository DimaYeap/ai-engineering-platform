#!/usr/bin/env python3
"""Send the verified S3 wake-on-wireless-LAN packet to the GPU worker.

Reviewed excerpt from a privately operated Ansible repository. The logic is
unchanged. The source address, broadcast address and the worker's wireless MAC
are replaced by placeholders and must be supplied per installation - a wake
sender is defined by its target identifier, so those three values are exactly
what cannot be published.

As published this file cannot run: `bytes.fromhex` raises on the placeholder,
which is the intended consequence of redacting the target identifier.

Scope: only S3 wake has been verified on this path. Packet delivery is not
proof of a wake, and this script makes no claim about any other power state.
"""
import datetime
import socket
import time

# Bind to the sending node's own address so the packet leaves the intended
# interface rather than whichever one the routing table happens to pick.
SOURCE = "<SENDER_IPV4>"
BROADCAST = "<SUBNET_BROADCAST_IPV4>"
WLAN_MAC = bytes.fromhex("<TARGET_WIRELESS_MAC_HEX>")

# A magic packet is six 0xFF bytes followed by the target MAC repeated 16 times.
PACKET = b"\xff" * 6 + WLAN_MAC * 16


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind((SOURCE, 0))
        # Four bursts of five packets with quiet intervals in between. The
        # quiet intervals matter: a wireless adapter in a low-power state
        # listens in windows rather than continuously, so a single burst can
        # be missed entirely while a spaced sequence is reliably received.
        for group in range(4):
            for _ in range(5):
                sock.sendto(PACKET, (BROADCAST, 9))
            if group != 3:
                time.sleep(3)
    print("PACKETS_SENT", datetime.datetime.now().astimezone().isoformat())
    print("Delivery is not proof of wake; verify target state separately.")


if __name__ == "__main__":
    main()
