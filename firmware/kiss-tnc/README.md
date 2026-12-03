# DM-32UV KISS TNC firmware

Test image for the **Baofeng DM-32UV** with the transparent 1200 baud KISS TNC on the current FM
channel.

- Source: `f32cd26` (`kiss-tnc-fw`: RadioFoundry `e89121e9` plus the `integration/current` series)
- Image: `rfoundry_dm32.bin`, 837,508 bytes
- SHA-256: `11e60ecdcba2089cbf35f5e47e2550db56a55b67ee5548b9de7a04612a45c51d`
- Build: **everything enabled** — M17, P25, NXDN, YSF, D-STAR, APRS, DMR repeater roaming,
  wireless Zone/Channel Share and KISS.
- RAM: 211,320 / 211,456 bytes (136 bytes free); every task stack check passed.
- While KISS is on, the radio's APRS side is fully suspended: no APRS RX, station list, messages,
  digipeater, iGate, sonde or APRS TX. The KISS host is the only consumer of received frames.
- KISS TX and RX share one 8-slot pool (the link is half duplex).
- After each KISS transmission the current FM receiver is restored directly; the previous full retune
  kept it deaf through the peer's immediate ACK and stalled connected-mode transfers.
- The HDLC decoder accepts 17-byte S-frames (UA/RR/REJ, no PID). Requiring a PID dropped every
  supervisory frame before the KISS host saw it, which stalled connected mode even though I-frames
  decoded.
- Validated on the radio: 10 KB uploaded and 10 KB downloaded through the KU0HN-10 BBS (CMS/WL2K),
  PAT reported 100% and a clean disconnect.
- APRS resumes only after KISS is switched off.
- The AMBE codec is **not** included. The flasher takes it from your own radio.

Every push to `kiss-tnc-fw` rebuilds this image and publishes it with
[`.github/workflows/kiss-tnc.yml`](../../.github/workflows/kiss-tnc.yml).

## Flash

1. Back up the radio first. The web flasher offers a backup; make one and keep a copy.
2. Open the **[web flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/)** in Chrome or
   Edge on a desktop/laptop (Web Serial), with the programming cable.
3. Put the radio in update mode: power it **off**, hold **PTT + SK1**, power it on, and wait for the
   green LED.
4. In the flasher choose **Use my own firmware build** / **Usar mi propia compilación del firmware**
   and select `rfoundry_dm32.bin` from this directory or from the latest release.
5. Let it make the backup and extract/install the AMBE codec from the radio.
6. After it reboots, open **Tools > KISS on USB**. Tune the packet channel in FM first. OK on the
   screen turns the TNC on.

## Use it

- Serial KISS: select the radio's USB serial port in your KISS client.
- KISS over TCP: USB network mode, port **8001**.
- The TNC is transparent 1200 baud Bell 202 on the current FM channel. The host owns AX.25; case,
  callsign, control field and PID are not filtered. TXDELAY, PERSIST, SLOTTIME, TXTAIL and
  FULLDUPLEX are honored.

## If something is wrong

The image is very tight on RAM: 136 bytes free. If the radio resets or the UI locks up under heavy
use, tell me and we can recover headroom by reducing internal buffers without dropping a mode.
