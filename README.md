# DM32-nxdn-p25 — KISS TNC fork for the Baofeng DM-32UV

This is Ben Kuhn's fork of the DM-32UV multimode firmware. It keeps the
DMR / P25 / NXDN / M17 / YSF / D-STAR feature set and adds a **transparent
1200 baud KISS TNC**, together with the RAM, decoder and CI work needed to
make it fit and ship.

## Upstream lineage

This fork stands on two upstream projects:

- **[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry)** is the
  open firmware base. This tree builds RadioFoundry at the pinned commit
  `e89121e9`; the DM-32UV board support, radio state machine, APRS/AX.25
  engine, digital voice modes and host tools come from there.
- **[donttellmeimcute/DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25)**
  is the multimode DM-32UV fork maintained by lyra XE1POC. It adds M17,
  YSF, D-STAR, MDC-1200, the DM32 UI/band work and the APRS/DMR feature
  set this fork starts from.
- **This fork**, [ben-kuhn/DM32-nxdn-p25](https://github.com/ben-kuhn/DM32-nxdn-p25),
  keeps those features and adds the KISS TNC work described below. It is
  synced with the `donttellmeimcute` main branch through `f72c12b`.

Full documentation for the base firmware, its modes and its codeplug
features lives in the upstream repositories. This README covers what this
fork changes.

## What this fork adds

### Transparent KISS TNC on the current FM channel

Open **Menu → Tools → KISS on USB**, tune any FM channel or VFO, and press
**OK** to turn the TNC on. The radio behaves as a 1200 baud Bell 202 modem:

- raw AX.25 HDLC frames, with **no APRS policy**: any callsign, control
  field or PID is passed through
- the **currently selected FM channel**, including repeater offset,
  bandwidth, power level and CTCSS/DCS tones
- USB serial at 115200 baud, or TCP port **8001** when the host link is
  running PPP over the programming cable (the DM-32UV's IP link; boards
  with USB can use the USB network personality instead)
- KISS **TXDELAY**, **PERSIST**, **SLOTTIME** and **TXTAIL** are honored
- `FULLDUPLEX` is accepted but not required

While the TNC is on, the radio's APRS side is fully suspended: no APRS
receive, station list, messages, digipeater, iGate, sonde or APRS
transmit. The KISS host is the only consumer of received frames.

After each KISS transmission the current FM receiver is restored directly,
not with a full retune, so the radio does not stay deaf through the peer's
immediate ACK.

### Connected-mode fix: accept 17-byte S-frames

AX.25 supervisory frames (`RR`, `REJ`, `UA`) are **17 bytes**: two address
fields, the control byte and the FCS, with no PID. The shared HDLC decoder
required 18 bytes, so every S-frame was dropped before the KISS host saw
it. I-frames and longer frames decoded, which is why connected-mode
transfers stalled at the first ACK even though the link looked alive.

The fix is:

```c
#define HDLC_FRAME_MIN (2u * AX25_ADDR_BYTES + 1u + 2u)  // 17 bytes, no PID
```

A host regression encodes and decodes a 15-byte AX.25 frame plus FCS and
checks that the KISS path still receives it.

### IP gateway and network services

The full build also keeps RadioFoundry's DMR IP gateway (`DMR_IP_GATEWAY`)
and PPP host link (`NET_PPP`). On the DM-32UV the host link is **PPP over
the programming cable**; the USB network personality is for boards that
have it. The gateway routes IPv4 over DMR — radios at `12.x.y.z`, talkgroups
at `225.x.y.z` — and exposes KISS on TCP port **8001**, plus mDNS and TFTP.
The web status page, web control, `rigctld` and APRS-IS are compiled out of
the full image to save RAM; a custom build can enable them.

## Memory work

The DM-32UV has **211,456 bytes** of application RAM, and the full
five-mode image was already close to that limit. The KISS TNC needs an
8-frame host window in both directions. The first version grew the APRS
state by **3,732 bytes**, so the shared pool and buffer tightening below
were required to get the full image back under the limit.

The changes that made it fit:

- **One shared 8-slot pool for KISS TX and RX.** The separate TX queue and
  host output ring (`QUEUE_LEN 2`, `OUT_RING 512/256`) were replaced by one
  `FRAME_POOL 8` of `FRAME_BYTES = KISS_FRAME_MAX + 1`. The link is half
  duplex: a full mod-8 transmit window and its received counterpart are
  never in flight at the same time, so one pool serves both directions.
- **A tighter AFSK transmission buffer.** `TONES_BYTES` went from 512 to
  480 bytes: a maximum frame, a 300 ms preamble and a 500 ms tail.

Results:

On the older base the KISS work first brought the full image to
211,320 / 211,456 bytes (136 bytes free). The latest upstream sync freed
several more kilobytes, so the merged tree now has much more headroom:

| Build | Flash | RAM | Free | Task stacks |
|---|---:|---:|---:|---|
| Full five-mode build with KISS | 822,748 B | 196,880 B | 14,576 B | pass |
| Full + Monitor Scan + Morse | 837,724 B | 198,064 B | 13,392 B | pass |

The earlier release-matrix limits were removed after the sync: the full
five-mode image now carries Monitor Scan and Morse again, and the
NXDN+YSF+M17 preset no longer needs its diagnostics/UTM trim.

One stack margin remained: the KISS UI's call graph left the YSF-only
preset's DMR task 24 bytes over its 512-word stack. The DMR task is now
544 words (128 bytes more), and every mode preset passes the stack check.

## Build and CI

The firmware is built from RadioFoundry at the pin plus the patch series in
[`integration/current`](integration/current):

```sh
python3 tools/build_current.py
```

The image is `build/current/build/dm32/rfoundry_dm32.bin`. The build script
fetches the pinned upstream, applies the patch series, runs the native
Monitor Scan/Morse checks, and builds the full image with a stack check.

CI:

- [`.github/workflows/firmware.yml`](.github/workflows/firmware.yml) builds
  every push to `main`, runs the host test suite, packages the full image,
  the Multimode and DMR + FM variants, the mode presets, manifests and
  `SHA256SUMS`, then publishes a GitHub release.
- `.github/workflows/kiss-tnc.yml` on the `kiss-tnc-fw` branch builds the
  KISS development image and runs the APRS/AX.25/KISS/UI host tests.

The build and release tests also caught one KISS-side issue: translations
must be synced after the KISS patches move a UI string from `ui_aprs.c` to
`ui_menus.c`. The latest upstream sync then restored the full mode-preset
matrix, including Monitor Scan and Morse with the five-mode image.

## Flash

The images never contain the proprietary AMBE codec; the flasher takes it
from your own radio.

1. Download `rfoundry_dm32-<version>.bin` from the
   [latest release](../../releases).
2. Open the **[web flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/)**
   in Chrome or Edge on a desktop/laptop, with the programming cable.
3. Put the radio in update mode: power it off, hold **PTT + SK1**, power it
   on, and wait for the green LED.
4. In the flasher choose **Use my own firmware build** / **Usar mi propia
   compilación del firmware** and select the `.bin`. Keep the backup it
   offers.
5. After it reboots, tune the packet channel in FM and open
   **Tools → KISS on USB**. **OK** turns the TNC on.

## Radio controls

- `OK` opens the menu; `*` opens the Quick settings tiles.
- Quick tile **1 Power** cycles the low/default/high levels. Use the
  channel editor or the CPS for the intermediate M / M+ levels.
- Quick tile **2 Squelch** sets the FM squelch; this is the radio-wide
  default on the VFO.
- **Tools → KISS on USB** toggles the TNC. Turning it off restores the
  radio's APRS side.

## Validation

- Host: `aprsTest` and `aprsRadioTest` (759 checks) pass, including the
  S-frame regression; `uiFlowTest`, the digital voice tests, MMDVM, D-STAR,
  CPS and the full CI matrix pass on `main`.
- On the radio: a connected-mode transfer through the **KU0HN-10 BBS**
  (CMS/WL2K) moved 10 KB in each direction with PAT at 100% and a clean
  disconnect, after the S-frame fix.
- The latest main release is built and verified by CI; its manifest and
  `SHA256SUMS` are attached to the release.

## Credits

- The **RadioFoundry** authors and contributors, for the open firmware base.
- **lyra XE1POC** and the **donttellmeimcute/DM32-nxdn-p25** contributors,
  for the multimode DM-32UV work this fork builds on.
- The DM-32UV and packet radio community, including KU0HN-10 for the BBS
  used in the connected-mode test.

## License

GPL-3.0-or-later. See [`LICENSE`](LICENSE) and [`LICENSES/`](LICENSES/).
