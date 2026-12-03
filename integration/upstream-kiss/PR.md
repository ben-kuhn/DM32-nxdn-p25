# PR: a transparent KISS TNC on the current FM channel

## What and why

APRS already exposes a KISS TNC on the host port, but it is APRS's: it requires a callsign, runs on the APRS
frequency, enforces the APRS rate limits, and keeps the APRS engine (stations, messages, digipeater, iGate) running.
Packet programs that bring their own AX.25 (Winlink/PAT, BPQ, a terminal) need a transparent modem instead: any frame,
any source, the channel the operator selected, and no APRS policy.

This adds `CONFIG_KISS_TNC` (default `n`, needs `CONFIG_APRS_RX`) and **Tools > KISS on USB**.

## Behavior

- Raw AX.25 DATA frames from the host, any source/destination, control field, PID and payload up to `AX25_FRAME_MAX`.
- Every FCS-valid received frame to the host, including I/S frames and non-APRS PIDs.
- The current FM channel/VFO: RX and TX frequency (offset included), bandwidth, power and TX tone. No APRS frequency,
  callsign or rate policy.
- KISS TXDELAY, PERSIST, SLOTTIME, TXTAIL and FULLDUPLEX.
- The receiver is restored directly after a KISS transmission instead of a full retune.
- The APRS engine's radio side is suspended only in this mode. The APRS menu's KISS on USB keeps its previous behavior.
- Speaker muted by default, with a Speaker row on the TNC screen to monitor by ear.
- An 8-frame transmit queue and 8-frame host ring when the switch is on; the APRS queues keep their upstream sizes
  when it is off.

## Testing

- `tests/host/aprsRadioTest`: 748 checks, PASSED, including a transparent-mode test (non-UI SABM queued, current
  channel KISS job, RR delivered to the host, APRS station list untouched, mode restored).
- DM-32UV full build with `CONFIG_KISS_TNC=y`: RAM 194,552 / 211,456 (16,904 free), flash 706,892 B, every task
  stack fits.
- On-air KISS HIL/bench test pending; the image and test procedure are in `firmware/kiss-tnc-upstream/`.

## Notes

- The generic APRS API is not renamed here; a mass rename would be a separate, unrelated change.
- The APRS-menu KISS row is retained as the APRS-policy TNC.
