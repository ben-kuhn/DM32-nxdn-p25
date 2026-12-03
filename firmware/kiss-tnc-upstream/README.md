# DM-32UV upstream image with the transparent KISS TNC

This is a stock upstream RadioFoundry image at `a8941a6` plus the four KISS TNC commits in
[`../../integration/upstream-kiss`](../../integration/upstream-kiss). It carries no local fork patches.

- Source: upstream `a8941a69a2bf0f6846bae4a0739b6e55ff9772f4`
- Image: `rfoundry_dm32.bin`, 706,892 bytes
- SHA-256: `09c01955a4d901ea1773e803902f6d340610dbd929cda31df143f724adc684bb`
- Build: `full` preset with `CONFIG_KISS_TNC=y` (M17, MDC-1200, D-STAR and the upstream feature set;
  monitor scan, CW, satellite TLE, HTTP, SFR off as in the preset)
- RAM: 194,552 / 211,456 bytes (16,904 free); every task stack fits
- Flash: 706,892 B of 880 KB

The AMBE codec is not included; the flasher takes it from the radio.

## Flash

1. Back up the radio first (the web flasher offers a backup; keep a copy).
2. Use Chrome or Edge on a desktop, with the programming cable.
3. Open <https://donttellmeimcute.github.io/dm32-web-cps-flasher/>.
4. Put the radio in update mode: power it **off**, hold **PTT + SK1**, power it on, wait for the green LED.
5. Choose **Use my own firmware build**, select `rfoundry_dm32.bin`.
6. Let it make the backup and extract/install the AMBE codec from the radio.

## Use

1. Tune the packet channel in FM. The TNC uses its RX/TX frequency, offset, tone, bandwidth and power.
2. **Tools > KISS on USB**, OK to turn the TNC On.
3. Connect the packet program to the radio's USB serial port at 1200 baud, KISS.
4. **Speaker** (Off by default) monitors the channel by ear.

The APRS menu's own **KISS on USB** remains the APRS-policy TNC and is unchanged.
