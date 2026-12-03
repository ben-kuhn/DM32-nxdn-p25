#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Flash a DM-32UV over the programming cable, with no key hold and no power cycle.

Two ways in, fastest first:

  stub   the radio runs RadioFoundry with CONFIG_STUB_ENTRY: stubtool loads its RAM monitor over the debug link and
         rewrites only the sectors that differ (--rfoundry-enter). No bootloader, no codec slot touched.
  rom    the running firmware's CPS reboot (C 0 then C 6 1) is a soft reset, and the soft reset runs the boot ROM.
         The script sends it, then stubtool catches the ROM's greeting (--wait, --slow-cable) and writes the image.

The web flasher uses the same CPS reboot; this is the command-line version for iteration.

    tools/dm32_flash.py build/current/build/dm32/rfoundry_dm32.bin
    tools/dm32_flash.py --reboot build/current/build/dm32/rfoundry_dm32.bin
    tools/dm32_flash.py --port /dev/ttyUSB0 --stubtool build/current/stub/stubtool.py IMAGE

The radio must be on and running RadioFoundry for both routes. The codec, calibration, channels and settings are not
touched (only application sectors are written). The radio is reset into its firmware at the end.
"""
import argparse
import os
import subprocess
import sys
import time

try:
    import serial
except ImportError:
    serial = None

CPS_BAUD = 115200
CPS_BEGIN = b"\x43\x00"          # C 0: a CPS session
CPS_REBOOT = b"\x43\x06\x01"     # C 6 1: soft reset (the boot ROM, not the application)


def find_stubtool(explicit):
    if explicit:
        return explicit
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for p in (os.path.join(here, "build", "current", "stub", "stubtool.py"),
              os.path.join(here, "stub", "stubtool.py"),
              "/tmp/opencode/upstream/stub/stubtool.py"):
        if os.path.isfile(p):
            return p
    return "stub/stubtool.py"


def find_port(explicit):
    if explicit:
        return explicit
    if serial is not None:
        from serial.tools import list_ports
        ports = [p.device for p in list_ports.comports() if p.vid == 0x1A86]
        if len(ports) == 1:
            return ports[0]
    for p in ("/dev/ttyUSB0", "/dev/ttyACM0"):
        if os.path.exists(p):
            return p
    return None


def cps_reboot(port):
    """C 0, then C 6 1: the running firmware soft-resets and the boot ROM starts."""
    if serial is None:
        raise SystemExit("needs pyserial: pip install pyserial")
    s = serial.Serial(port, CPS_BAUD, timeout=0.2)
    try:
        s.write(CPS_BEGIN)
        s.flush()
        time.sleep(0.1)
        s.write(CPS_REBOOT)
        s.flush()
    finally:
        s.close()
    # the ROM greets about 0.6 s later; stubtool listens for it and repeats its answer (--slow-cable)
    time.sleep(0.2)


def stubtool_cmd(tool, port, image, route, wait):
    if route == "stub":
        return [sys.executable, tool, port, "--rfoundry-enter", "--board", "dm32", "--write-app", image,
                "--boot", "reset"]
    return [sys.executable, tool, port, "--board", "dm32", "--write-app", image, "--wait", str(wait),
            "--slow-cable", "--boot", "reset"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", help="the .bin to write (the application from 0xC000)")
    ap.add_argument("--port", help="the programming cable (default: the one CH340, else /dev/ttyUSB0)")
    ap.add_argument("--stubtool", help="path to stub/stubtool.py (default: this checkout's, else /tmp/opencode/upstream)")
    ap.add_argument("--reboot", action="store_true",
                    help="skip the stub route and reboot into the boot ROM first (the web flasher's way)")
    ap.add_argument("--wait", type=int, default=15, help="boot ROM wait after the reboot (default 15 s)")
    ap.add_argument("--dry-run", action="store_true", help="print the commands, touch nothing")
    a = ap.parse_args()

    image = os.path.abspath(a.image)
    if not os.path.isfile(image):
        raise SystemExit("no such image: %s" % image)
    port = a.port or find_port(None)
    if not port:
        raise SystemExit("no programming cable found: use --port")
    tool = find_stubtool(a.stubtool)
    if not os.path.isfile(tool):
        raise SystemExit("no stubtool.py found: use --stubtool")

    if a.dry_run:
        if not a.reboot:
            print("stub  ", " ".join(stubtool_cmd(tool, port, image, "stub", a.wait)))
        print("reboot", "C 0, C 6 1 on", port)
        print("rom   ", " ".join(stubtool_cmd(tool, port, image, "rom", a.wait)))
        return 0

    if not a.reboot:
        # Fast path: the stub over the debug link. Only the sectors that differ are written.
        rc = subprocess.call(stubtool_cmd(tool, port, image, "stub", a.wait))
        if rc == 0:
            return 0
        print("dm32_flash: the stub route did not finish (%d); rebooting into the boot ROM" % rc, file=sys.stderr)

    cps_reboot(port)
    return subprocess.call(stubtool_cmd(tool, port, image, "rom", a.wait))


if __name__ == "__main__":
    sys.exit(main())
