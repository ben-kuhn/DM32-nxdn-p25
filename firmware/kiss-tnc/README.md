# DM-32UV KISS TNC test image

Raw application image for the **Baofeng DM-32UV**, built from the fork's `main` plus the
transparent KISS TNC work.

- Source: `2598dd3d` (upstream DM32 `785576e` plus the `integration/current` series)
- Image: `rfoundry_dm32.bin`, 818,588 bytes
- SHA-256: `f0f4631643b41832e81340cc43dd2e926d0083f51e49a5f35263d1cb26c8988e`
- Build: **Everything enabled** — M17, P25, NXDN, YSF, D-STAR, APRS,
  DMR repeater roaming, wireless Zone/Channel Share and KISS.
- While KISS is on, the radio's APRS side is fully suspended: no APRS RX,
  station list, messages, digipeater, iGate, sonde or APRS TX. The KISS host is
  the only consumer of received frames.
- Includes upstream **M17 fixed-point Codec 2 receive** (`m17-fixed-rx.patch`),
  NXDN48 hotspot fixes, NXDN RAN-only/VOX/talkaround, P25/NXDN Home name
  fixes, Tier III RX validation and radio-wide MDC-1200 PTT ID.
- RAM: 211,224 / 211,456 bytes (232 bytes free); every task stack check passed
- KISS TX and RX share one 8-slot pool (the link is half duplex).
- After each KISS transmission the current FM receiver is restored directly; the
  previous full retune kept it deaf through the peer's immediate ACK and stalled
  connected-mode transfers.
- APRS resumes only after KISS is switched off.
- The AMBE codec is **not** included. The flasher takes it from your own radio.

## Flash

1. Back up the radio first. The web flasher offers a backup; make one and keep a copy.
2. Use Chrome or Edge on a desktop/laptop (Web Serial), with the programming cable.
3. Open <https://donttellmeimcute.github.io/dm32-web-cps-flasher/>.
4. Put the radio in update mode: power it **off**, hold **PTT + SK1**, power it on, and
   wait for the green LED.
5. In the flasher choose **Use my own firmware build** / **Usar mi propia compilación del
   firmware** and select `rfoundry_dm32.bin`.
6. Let it make the backup and extract/install the AMBE codec from the radio.
7. After it reboots, open **Tools > KISS on USB**. Tune the packet channel in FM first.
   OK on the screen turns the TNC on.

## Use it

- Serial KISS: select the radio's USB serial port in your KISS client.
- KISS over TCP: USB network mode, port **8001**.
- The TNC is transparent 1200 baud Bell 202 on the current FM channel. The host owns
  AX.25; case, callsign, control field and PID are not filtered. TXDELAY, PERSIST,
  SLOTTIME, TXTAIL and FULLDUPLEX are honored.

## If something is wrong

The image is very tight on RAM: 232 bytes free. If the radio resets or the UI locks up
under heavy use, tell me and we can recover headroom by reducing internal buffers
without dropping a mode.
