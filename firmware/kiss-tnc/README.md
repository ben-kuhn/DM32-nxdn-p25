# DM-32UV KISS TNC test image

Raw application image for the **Baofeng DM-32UV**, built from the fork's `main` plus the
transparent KISS TNC work.

- Source: `cf45594f` (RadioFoundry `e89121e9` + the `integration/current` patch series)
- Image: `rfoundry_dm32.bin`, 820,584 bytes
- SHA-256: `766f64bcdbe5021060b551917e7183a411bfdf19ba243e4caa5119b30042cdff`
- Build: Full mode set with **DMR repeater roaming enabled**. Only wireless
  Zone/Channel Share is disabled to fit RAM. M17, P25, NXDN, YSF, D-STAR,
  APRS, roaming and KISS are present.
- RAM: 207,456 / 211,456 bytes (4,000 bytes free); every task stack check passed
- KISS TX and RX share one 8-slot pool (the link is half duplex).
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

Wireless Zone/Channel Share is the one feature left out so the shared KISS pool and DMR
repeater roaming both fit. If you need it, tell me and we can trade a different optional
feature without dropping a mode.
