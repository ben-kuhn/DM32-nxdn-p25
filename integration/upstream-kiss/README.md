# Transparent KISS TNC — upstream patch series

Four commits on top of RadioFoundry `a8941a69a2bf0f6846bae4a0739b6e55ff9772f4`. They add a host-owned AX.25
modem on the current FM channel, behind `CONFIG_KISS_TNC`, without changing APRS's own KISS mode.

```
0001 KISS: a transparent AX.25 TNC on the current FM channel
0002 Radio: key the transparent KISS TNC on the current channel
0003 UI: Tools > KISS on USB and a speaker toggle
0004 KISS TNC: host test and documentation
```

## What it does

- `CONFIG_KISS_TNC` (default `n`, needs `CONFIG_APRS_RX`).
- `Tools > KISS on USB` (`SETTINGS_NET_KISS_TNC`, `SETTINGS_NET_KISS_SPK`).
- Any AX.25 frame from the host, any source/control/PID, without APRS callsign, frequency or rate rules.
- Every FCS-valid received frame to the host; the APRS engine is suspended only in this mode.
- Current channel RX/TX frequency, offset, tone, bandwidth and power.
- KISS TXDELAY, PERSIST, SLOTTIME, TXTAIL and FULLDUPLEX.
- Direct receiver restore after a KISS transmission.
- An 8-frame transmit queue and an 8-frame host ring when the switch is on; the APRS queues keep their upstream sizes
  when it is off.
- Speaker muted by default, with a Speaker toggle on the TNC screen.

## Build and test

```
make BOARD=dm32 CONFIG_KISS_TNC=y ...
```

Measured on the DM-32UV, full preset with `CONFIG_KISS_TNC=y`:

- RAM 194,552 / 211,456 (16,904 free), every task stack fits.
- Flash 706,888 B.
- `tests/host/aprsRadioTest`: 748 checks, PASSED, including the transparent host test.

## Apply / submit

```sh
git clone https://github.com/RadioFoundry/RadioFoundry.git
cd RadioFoundry
git checkout -b kiss-tnc a8941a69a2bf0f6846bae4a0739b6e55ff9772f4
git am /path/to/integration/upstream-kiss/*.patch
```

The patches were generated with `git format-patch` from the branch at
`/tmp/opencode/upstream` (worktree of `build/current`); the same commits are in that worktree's
`kiss-tnc-upstream` branch.
