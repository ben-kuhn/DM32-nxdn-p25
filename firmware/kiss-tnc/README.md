# DM-32UV KISS TNC test image

Raw application image for the **Baofeng DM-32UV**, built from the fork's `main` plus the
transparent KISS TNC work.

- Source: `be41e1dc` (RadioFoundry `e89121e9` + the `integration/current` patch series)
- Image: `rfoundry_dm32.bin`, 820,460 bytes
- SHA-256: `f9b244c1d9b57dc486175ccd8c19c70dad2ed9b35bd2ee8ce4c259a53c42cca5`
- Build: Full mode set; **wireless zone/channel sharing disabled** to fit RAM
- RAM: 210,840 / 211,456 bytes (616 bytes free); every task stack check passed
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

The image is tight on RAM. If the radio boots but a task fails under load, tell me and I
will replace the separate TX/RX queues with a shared 8-slot pool to recover headroom.
