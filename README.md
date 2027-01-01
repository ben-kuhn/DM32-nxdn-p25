# DM32-nxdn-p25 — firmware and KISS TNC for the Baofeng DM-32UV

This is a fork of the DM-32UV multimode firmware. It keeps the DMR, P25,
NXDN, M17, YSF, D-STAR, FM and AM receive modes, and turns the radio into a
**transparent KISS packet TNC** on the current FM channel.

The radio does the packet modem work; your computer runs the packet program.
The radio itself needs no APRS configuration or callsign; your packet program
supplies the callsign. No host-side TNC daemon is needed.

> **Experimental firmware.** Keep a backup of your radio before flashing.
> Transmit only on frequencies you are licensed to use, and only where the
> repeater or system owner allows it.

## What you need

- A Baofeng DM-32UV.
- The radio's USB programming cable (the CH340-type cable supplied with the
  radio; a charge-only USB cable will not work).
- A Windows, macOS or Linux desktop or laptop.
- **Chrome, Edge, or a recent Firefox** for the web flasher and codeplug editor.  Safari and older versions of Firefox do not support the Web Serial connection these tools use.
- The KISS packet program you want to use on the computer (for example
  QtTermTCP, BPQ32/LinBPQ, or the Linux AX.25 tools).

## HTs, Rubber Duck Antennas, and Ground Planes
A rubber duck antenna is only half of an antenna system.  The other half is the handheld transceiver, the operator touching it, and anything plugged into it—including the USB cable. When running packet at high transmit power or if the USB cable is close to the antenna, RF currents easily couple onto the shield and pull the computer into that ground plane, which can triggers USB disconnects and drop your packet session. To keep links stable, the following options can help:
- Use an external antenna
- Route the USB cable away from the antenna or feedline
- If possible, use low power
- Keep the USB cable short
- Use a well-shielded cable
- Add a common-mode choke by winding the cable through toroids
- Use a USB isolator


## Part 1 — Flash the firmware

The firmware image on the release page does **not** contain the proprietary
AMBE voice codec. The web flasher takes the codec from your own radio during
the backup, or from a Baofeng stock firmware file you select. The codec never
leaves your computer.

### 1. Save your radio first

Before changing anything, make a backup with the web flasher (**Back Up**) or
with the programming software you normally use. Keep the backup file private:
it contains your radio's calibration and codec.

If you already have a Baofeng stock firmware file for your model, keep it
handy. The flasher may ask for it if it cannot read the codec from the radio.

### 2. Download the firmware

Download the `.bin` from this fork's
[Releases](https://github.com/ben-kuhn/DM32-nxdn-p25/releases) page. Do not
unzip or rename it.

### 3. Put the radio in update mode

1. Connect the programming cable to the radio and to the computer.
2. Turn the radio off.
3. Hold **PTT** and **SK1** together.
4. While holding both keys, turn the radio on.
5. The LED turns **green**. Release the keys.

The radio is now in its factory update mode. The flasher may also ask you to
power-cycle the radio instead; follow the step shown on the page. Update mode
is the reliable fallback.

### 4. Run the web flasher

Open the
[DM32 Web CPS & Flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/)
in Chrome or Edge.

1. Choose **Baofeng / DM-32UV**.
2. Choose **Use my own firmware build** (Spanish: **Usar mi propia compilación
   del firmware**).
3. Select the `.bin` you downloaded.
4. Follow the page's steps. It will offer to back up the radio and to use the
   codec already in the radio or from your stock firmware file.
5. Press **Install** and wait. **Do not unplug the cable, turn the radio off,
   or close the browser while it is writing.**
6. When it finishes, the radio restarts. The flasher shows the installed
   version and whether DMR voice is ready.

### 5. Check the result

- The flasher shows the installed version, and the radio should start
  normally.
- If the flasher reports that DMR voice is not ready, flash again and select
  your Baofeng stock firmware file when asked for the codec.
- If the radio does not start, put it back in update mode (PTT + SK1) and
  flash again. The flasher never writes the bootloader, so a failed install
  can be recovered.

### If the computer cannot see the radio

- Make sure the radio is in update mode and the LED is green.
- Use a USB **data** cable, not a charge-only cable.
- Try another USB port. On Windows, install the CH340/CH341 driver if no COM
  port appears.
- Close any other program that may be holding the serial port (the stock CPS,
  qdmr, a terminal program).
- On Linux, add your user to the `dialout` group and log out and back in:
  `sudo usermod -aG dialout "$USER"`.

## Part 2 — Program the radio

"Programming" the radio means loading its **codeplug**: the channels, zones,
contacts and settings. You can do this with the web codeplug editor, or with
the radio's own menus.

### Option A — web codeplug editor (recommended)

Use the
[codeplug editor](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/)
in Chrome or Edge.

1. Turn the radio on normally (not in update mode) and connect the cable.
   Turn **Tools → KISS on USB** off first if the editor cannot connect.
2. Open the editor and connect to the radio.
3. **Read** the codeplug from the radio.
4. Save a copy of the file before you change anything.
5. Add or edit a **zone** and a **channel** (see the packet channel settings
   below).
6. **Write** the codeplug back to the radio.
7. Read it back once to confirm the channel is there.

The editor can also import and export files, so you can prepare a codeplug
offline and write it later.

### Option B — the radio's menus

You can also create a channel on the radio itself:

1. Tune the receive frequency in VFO mode.
2. Open the channel menu and store the VFO to a memory channel.
3. Set the transmit frequency, mode, bandwidth, power and tone for that
   channel.

The exact key sequence depends on the firmware menu; the codeplug editor is
easier for more than one or two channels.

### Settings for a packet channel

Create one FM channel for packet operation:

| Setting | Value |
|---|---|
| Channel name | `PACKET` (or the name your group uses) |
| RX frequency | Your local packet frequency |
| TX frequency | The same frequency for simplex, or the repeater input |
| Mode | **FM** |
| Bandwidth | **12.5 kHz** is a good default; match the other stations |
| Tone / CTCSS / DCS | **Off**, unless the repeater requires one |
| Power | As needed; start low and increase if the path is marginal |
| RX only | On if you only want to receive |

For APRS, use your national APRS frequency (144.390 MHz in North America) and
check your local band plan. For general packet, use the frequency your group
or local packet network uses. The radio does not add any APRS policy: your
computer's packet program builds the AX.25 frames.

### Squelch and audio

- Set the FM squelch **low** (0 or 1) for packet. A high squelch can cut off
  the start of a weak packet before the TNC hears it.
- The receiver's discriminator audio is what the TNC uses. The speaker volume
  does not change the decoded data, but the radio's receiver must be open and
  on the packet channel.
- If the channel is noisy, raise the squelch only as far as needed; do not
  use a level that closes on weak packets.

## Part 3 — Use the KISS TNC

1. Select the FM packet channel.
2. Open **Menu → Tools → KISS on USB** and press **OK** to turn the TNC on.
3. The radio is now a KISS TNC on that channel. Its APRS side is suspended
   while KISS is on.
4. Connect the computer to the radio and start your packet program.

### Serial connection

The radio appears as a USB serial port at **115200 baud, 8N1, no flow
control**.

- **Windows:** find the COM port in Device Manager (for example `COM5`).
- **Linux:** usually `/dev/ttyUSB0`; check with `dmesg` after plugging in.
- **macOS:** usually `/dev/cu.usbserial-*` or `/dev/cu.wchusbserial*`.

In your packet program, select **KISS**, the serial port and 115200 baud.

### TCP connection (optional)

The radio can also be a USB network adapter. Open **Tools → USB network** and
switch USB to network mode; the Home screen shows the radio's IP address. KISS
over TCP is on port **8001**. Use the radio's address (or
`rfoundry-<your-DMR-ID>.local`) and port 8001 in a KISS client that supports
TCP.

To go back to serial, open **Tools → USB network** again and choose the serial
mode, or restart the radio.

### KISS menu settings

Under **Tools → KISS on USB**:

| Setting | What it does |
|---|---|
| **Speed** | `1200`, `2400`, `4800`, `9600` or `19200` baud. |
| **Modulation** | The modes the speed can carry. `1200`: **AFSK** (Bell 202). `2400`: **QPSK-B** is V.26B (MFJ-2400/Direwolf `-J`) on 1800 Hz; **QPSK-A** is V.26A on 1500 Hz, the NinoTNC/QtSoundModem mode. `4800`: **8PSK** is V.27 on 1800 Hz; **GFSK** is the baseband RUH-4800 mode (Dire Wolf `-B 4800 -g`, NinoTNC mode 4). `9600`: **GFSK** is G3RUH (Dire Wolf `MODEM 9600`, NinoTNC mode 2); **C4FSK** is NinoTNC mode 3. `19200`: **C4FSK** is NinoTNC mode 1. |
| **FEC** | `Off` sends ordinary AX.25 HDLC. `FX.25` adds the standard FX.25 correlation tag and Reed–Solomon check bytes around an ordinary AX.25 frame. `IL2P` is plain IL2P (Dire Wolf). `IL2P+CRC` adds the standard trailing CRC and is the variant NinoTNC uses by default. The receiver accepts both plain and CRC IL2P, so `IL2P+CRC` talks to either reference TNC. C4FSK is IL2P+CRC only (the FEC row is fixed there). |

Both ends of a link must use the **same speed**, **modulation** and **FEC
setting**. A 300 ms KISS TXDELAY preamble (the default) gives the 4800 timing
loop enough symbols to lock. `QPSK-A` also wants that preamble: its V.26A
timing detector has a null at an exact half-symbol clock offset, which a real
signal's noise breaks but a noiseless loopback does not.

### Dire Wolf and NinoTNC

The two reference TNCs do not support the same set of modes. This is the
honest map, not a claim that every mode talks to both:

| Mode | Dire Wolf | NinoTNC | This firmware |
|---|---|---|---|
| 1200 AFSK AX.25 (Bell 202) | yes | yes | yes |
| 1200 AFSK IL2P | yes, plain | yes, **IL2P+CRC** | yes: `IL2P` for Dire Wolf, `IL2P+CRC` for NinoTNC; the receiver accepts both, Type 0 and Type 1 headers |
| 2400 QPSK | V.26A (`-j`) and V.26B (`-J`) | V.26A at 1500 Hz | both: `QPSK-B` is V.26B, `QPSK-A` is V.26A |
| 4800 | V.27 8PSK | GFSK RUH-4800 | V.27 and GFSK |
| 4800 GFSK RUH-4800 | yes (Dire Wolf/QtSM RUH) | yes | yes, on the air (Dire Wolf byte-perfect) |
| 9600 GFSK (G3RUH) | yes (`MODEM 9600`) | yes | yes, on the air both directions (1 KiB suite all FECs, 10 KB connected PAT) |
| 9600 C4FSK (NinoTNC mode 3) | no | yes (with pdn-soundmodem) | yes, on the air both directions (pdn-soundmodem: 144 B and 1016 B frames, both ways) |
| 19200 C4FSK (NinoTNC mode 1) | no | yes (with pdn-soundmodem) | yes, on the air both directions (pdn-soundmodem: 144 B and 1016 B frames, both ways) |
| FX.25 | yes | no | yes, with the standard NRZI |
| 3600 QPSK | no | yes | not implemented |

**1200 AFSK AX.25** talks to both reference TNCs. **1200 IL2P** now does too:
use `IL2P` for a plain-IL2P Dire Wolf and `IL2P+CRC` for NinoTNC's default; the
receiver reads either, and accepts Dire Wolf's translated (Type 1) headers as
well as the transparent (Type 0) form. **2400** has both variants: `QPSK-B` is
the V.26B/MFJ/Direwolf `-J` mode (checked in both directions), and `QPSK-A` is
the V.26A/1500 Hz mode for NinoTNC and QtSoundModem. **4800 8PSK** is V.27,
checked against Dire Wolf `-B 4800`. **FX.25** is Dire Wolf only, now with the
standard NRZI (verified against Dire Wolf's `gen_packets -X` and `atest`).

**RUH-4800 GFSK** is the 4800 mode both Dire Wolf and NinoTNC support. The
DM-32UV's FM tap is 8 kHz, only 1.67 samples per bit, so the receiver uses a
feed-forward phase search: each 80-sample block (exactly 48 bits) picks the
sampling phase with the largest eye, with a slow tracker between blocks. It
decodes Dire Wolf's 8 kHz AX.25, FX.25 and IL2P GFSK files, and Dire Wolf's
44.1 kHz `atest` decodes our GFSK output. The offline checks are
`tests/host/gfskTest` (AX.25, FX.25, IL2P and IL2P+CRC loopback at 8 kHz) and
`tests/host/gfskTest --decode ax25|il2p|fx25 recording.wav` for a 16-bit
8 kHz capture. While receiving GFSK the radio turns off the FM voice band-pass
(`FM_BANDWIDTH` bit 6) so the discriminator audio stays flat, and restores the
channel's filter on leaving KISS or selecting another modulation.

**9600 G3RUH GFSK** runs the transmitter through the HR_C7000's two-point
modulator: a timer interrupt draws the symbols into the `SIG_CENTER` bias at
9600 symbols/s (+/-3 kHz outer, Gaussian BT 0.5) while the radio is keyed in
plain FM with the microphone routed off (the modulator is ported from
PACKET/P under MIT). The receiver switches the FM receive copy to 24 kHz
through `CLK_MGR`'s 32 kHz divider and runs the GFSK demodulator with 2.5
samples a bit. The bias step is the radio's VCO gain, calibrated per unit on
air (`KISS_SOFTTX_HZ_X10` in `platform/hrc7000/kiss_softtx.h`; this radio
measured ~33 Hz a step). With Dire Wolf at `MODEM 9600` the 1 KiB raw-KISS
frames pass both directions on all four FEC modes, and the 10 KB PAT/Winlink
connected transfer passes both directions (123 s on the 446.5 MHz bench,
2026-01-01).

FX.25 is kept for Dire Wolf compatibility. It is a single RS block, so a full
256-byte-information AX.25 frame does not fit; the radio falls back to plain
AX.25, as Dire Wolf does. Plain AX.25 carries information fields up to 1024
bytes; IL2P's payload limit is 1023 bytes, so use **FEC Off** for the largest
frames.

**C4FSK 9600 and 19200** are the four-level NinoTNC modes (3 and 1), IL2P+CRC
only. 9600 uses 4800 symbols/s with ±2.5 kHz outer deviation; 19200 uses 9600
symbols/s with ±5 kHz outer deviation (the second modulator assists above the
bias byte's range). Dire Wolf has no C4FSK mode; interoperability was checked
in both directions at both speeds against pdn-soundmodem (NinoTNC lineage),
including 144-byte and 1016-byte frames. Because C4FSK carries IL2P+CRC only,
its largest AX.25 frame is IL2P's 1023-byte payload (about 1007 bytes of
information); use plain AX.25 or GFSK for 1 KiB information fields.

The host program sets **TXDELAY**, **PERSIST**, **SLOTTIME** and **TXTAIL**
through KISS. The defaults are fine for a first test.

The 1200 AFSK AX.25 mode is Bell 202 and talks to both reference TNCs,
Dire Wolf and NinoTNC, as well as classic hardware TNCs. The main image has
no IL2P or FX.25; the feature branch adds those and the faster PSK modes,
with the interoperability caveats documented there.

### Host program examples

**QtTermTCP** (Windows, Linux, macOS) is the simplest way to try a connection:
choose a KISS TNC, select the serial port, 115200 baud, then connect to a
station.

**BPQ32 / LinBPQ** can use the radio as a KISS port for a node or BBS. Configure
a KISS port on the radio's serial device at 115200 baud.

**Linux AX.25 tools** give a command-line test:

```sh
sudo kissattach /dev/ttyUSB0 tnc0 115200
sudo ifconfig tnc0 44.0.0.1 netmask 255.255.255.0 up
axcall tnc0 N0CALL
```

The last command connects to the station `N0CALL` through the radio. Use your
own callsign and a station that is actually on the air. `44.0.0.1` is only an
example; use an address assigned to you if you connect to a real AX.25
network.

## What this fork changes

- A transparent KISS TNC on the current FM channel: raw AX.25 frames, no APRS
  policy, the channel's frequency, power, bandwidth and tone.
- 1200 AFSK, 2400 QPSK-B (V.26B) or QPSK-A (V.26A at 1500 Hz), and 4800
  8PSK (V.27) or GFSK (RUH-4800), with speed, modulation and FEC chosen
  separately.
- Optional FX.25, IL2P or IL2P+CRC framing with Reed–Solomon error correction.
- A variable-length KISS queue supports 1024-byte information fields and
  streams any AX.25 v2.2 window the host paces through it.
- The HDLC decoder accepts 17-byte supervisory frames (`RR`, `REJ`, `UA`), so
  connected-mode transfers no longer stall at the first ACK.
- After a KISS transmission the receiver is restored directly, so the radio
  does not stay deaf through the peer's immediate ACK.
- All of the upstream DMR, P25, NXDN, M17, YSF, D-STAR, FM and AM receive
  features are retained.

## AX.25 v2.2

The radio is still a transparent modem: your computer's AX.25 stack runs
v2.2. SABME, XID, SREJ, FRMR and modulo-128 control fields pass through
untouched. The transparent TNC accepts AX.25 frames up to 1097 bytes without
FCS (a 1024-byte information field with the full ten-address path); APRS and
the radio's own beacons stay at the standard 256-byte limit.

While Tools > KISS is on, host frames use a variable-length queue in the
10.5 KB DMR/NXDN replay workspace. There is **no frame-count window limit**:
anything that fits is buffered whole (for example 9 × 1 KiB frames, 31 ×
329-byte frames, or a 127-frame window of short frames), and larger byte
volumes stream through the queue as frames are transmitted. KISS has no flow
control, so a host that writes a whole maximum-size window faster than the
radio can send it can still overrun the queue; drops are counted. Use a
smaller MAXFRAME/PACLEN or pace the host for those windows. KISS over TCP
streams large frames with TCP backpressure; the USB network serial/UDP path
remains limited by its 600-byte frames. Local DMR/NXDN voice replay is
unavailable while KISS is on and is reset when KISS is turned off.

FX.25 uses one Reed-Solomon block, so a frame larger than about 239 bytes
after bit stuffing does not fit. The radio then falls back to plain AX.25 for
that frame, as Direwolf does. IL2P's payload limit is 1023 bytes; use FEC
Off if you need the full 1024-byte information field.
## Troubleshooting

**The flasher does not see the radio.**
Check update mode (green LED), the cable, the USB port and the browser. Close
the stock CPS or any other program using the port. On Windows, install the
CH340 driver.

**The radio has no channels after flashing.**
The installer may not have been able to convert the original codeplug. Restore
your backup with the web flasher, or open the codeplug editor and write your
channels.

**The TNC receives nothing.**
Check the packet channel, the squelch (try 0 or 1), the speed and FEC
settings, and that the host program is in KISS mode on the right serial port.
Make sure the other station is using the same speed and framing.

**The TNC will not transmit.**
Check that the channel is not RX-only, that the TX frequency is correct, that
no CTCSS/DCS tone is blocking the repeater, and that the host program is
actually sending a frame. KISS waits for a clear channel before keying.

**Garbled or missing frames.**
The usual causes are a speed mismatch (1200 versus 2400/4800), an FEC
mismatch, the wrong bandwidth, or too much/too little deviation. Start with
1200 AFSK, FEC off, 12.5 kHz, and a low squelch; once that works, try the
faster modes.

**The radio will not start.**
Put it back in update mode (PTT + SK1) and flash again. The bootloader is not
changed by a normal install.

## For developers

The firmware is built from the RadioFoundry base at a pinned commit plus the
patch series in `integration/current`:

```sh
python3 tools/build_current.py
```

The image is `build/current/build/dm32/rfoundry_dm32.bin`. Building needs the
C-SKY toolchain and network access to fetch the pinned upstream tree. The
host tests and the full build with stack checks are described in the upstream
documentation.

## Testing

The firmware and KISS path were checked with host tests and over the air
between a DM-32UV and a TS-2000 running Dire Wolf. "Bidirectional" means each
station sent a transfer and the other received it; received attachments were
compared byte for byte with the payload that was sent.

| Test | What it covers | Result |
|---|---|---|
| Host tests | Firmware host suites in `tests/host`: APRS/AX.25, APRS radio path, FX.25, GFSK, IL2P, PSK, KISS queue and KISS-over-TCP (`aprsTest`, `aprsRadioTest`, `fx25Test`, `gfskTest`, `il2pTest`, `kissqTest`, `pskTest`, `kissTcpTest`) | Pass |
| Build and stack check | `python3 tools/build_current.py` prepares the pinned source, applies the fork patches, builds the DM-32UV image and runs the firmware stack checker | Pass |
| tncd unit suite | `go test ./...` in the `tncd` repository: AX.25 v2.2 SREJ recovery, delayed-ACK T2 auto-sizing, `resptime`, and mod-8 fallback window handling | Pass |
| Dire Wolf internal-stack diagnostic | 10 KB PAT/Winlink transfer in both directions with Dire Wolf's own AX.25/AGWPE stack on the TS-2000 side (mod-128, XID, SREJ); 4800 8PSK, plain AX.25, maximum profile | Pass in both directions |
| 10 KB PAT/Winlink RF matrix | 6 modems (1200 AFSK, 2400 QPSK-A, 2400 QPSK-B, 4800 8PSK, 4800 GFSK, 9600 GFSK) × 4 FEC modes (plain, FX.25, IL2P, IL2P+CRC) × 2 profiles (common: paclen 128/window 3; max: paclen 1024/window 127), bidirectional | All combinations were exercised during development; remaining failures were fixed and rechecked. Final synced image passed both directions for common AFSK/plain, common QPSK-B/plain, max GFSK/plain, max GFSK/IL2P and max 8PSK/plain. 9600 GFSK passes both directions on both profiles (max 122.8 s, common 218.7 s on the 446.5 MHz bench, 2026-01-01) |
| Direct 1 KiB raw-KISS frames | One 1024-byte information-field AX.25 frame sent directly over KISS in each direction for every modem/FEC combination | AFSK 1200 and both QPSK 2400 modes passed both directions for all FEC; 8PSK 4800 mostly passed with occasional single-shot DM-32UV→Dire Wolf timeouts (the long 1 KiB 8PSK frame also fails to decode; a short frame decodes); 4800 GFSK passes both directions for all FEC on the air-session transmit path; 9600 GFSK passes both directions for all FEC (the 446.5 MHz bench, 2026-01-01 build) |

The final upstream-synced image was spot-checked on the five 10 KB
combinations listed above rather than re-running the whole 40-combination
sweep. GFSK transmits through the chip's 4FSK physical layer as two-level
symbols (the air session's 4800-baud GMSK profile) instead of the prompt FIFO's
audio tone, whose band-limited path distorted long frames; with that path the
direct 1 KiB GFSK frames pass both directions and Dire Wolf decodes the signal
byte-perfect. `CONFIG_KISS_GFSK_AIRTX=n` takes the audio path again.

9600 GFSK is the software modulator on the SIG_CENTER bias (`kiss_softtx.c`,
ported from PACKET/P, MIT) with the receiver on the 24 kHz FM receive copy
(`CONFIG_KISS_GFSK9600`, on with APRS_AFSK like the 4800 air path). The
connected-mode turnaround needs the receiver open during the clear-channel
wait and a 200 ms carrier hold after the peer's burst: a PTT-switched peer
(the TS-2000 over CAT) needs about 150 ms to turn around, and keying straight
after its burst lost every reply until the hold covered it.

## Credits

- **RadioFoundry** for the open firmware base, board support, radio state
  machine and APRS/AX.25 engine.
- **lyra XE1POC** and the **donttellmeimcute/DM32-nxdn-p25** contributors for
  the multimode DM-32UV work, M17, YSF, D-STAR and the web CPS/flasher.
- The DM-32UV and packet radio community.

## License

GPL-3.0-or-later. See [`LICENSE`](LICENSE) and [`LICENSES/`](LICENSES/).
