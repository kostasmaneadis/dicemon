# 🎲 DiceMon

**DiceMon** is a small collecting game for the **GeekMagic SmallTV Ultra**, the little ESP8266 desk display with a 240×240 screen. It replaces the stock weather/clock firmware.

Each day you get **one dice roll**, and the roll decides which creature you catch:

| Dice | Pool |
|---|---|
| 1, 2, 3 | Common |
| 4, 5 | Uncommon |
| 6 | **Rare** |

There are **151 pixel-art creatures** across 8 elements: Fire, Water, Leaf, Volt, Rock, Ghost, Ice and Sky. You never catch the same creature twice, so the collection is done once you have all of them. When nobody is rolling, the device shows your creatures one after another as a slideshow.

You roll from your phone: open the device's web page on your home Wi-Fi.

<p align="center">
  <img src="docs/images/screen-gallery.png" width="300" alt="Device showing a caught creature">
  <img src="docs/images/screen-rolling.png" width="300" alt="Device showing the dice roll">
</p>

<p align="center">
  <img src="docs/images/web-app.png" width="420" alt="Web app on a phone: roll button and collection">
</p>

> The device images above are mock-ups made from the real sprite data and screen layout. The web app screenshot is the real page, filled with sample data.

---

## Contents

- [Features](#features)
- [Hardware](#hardware)
- [Project layout](#project-layout)
- [Building the firmware](#building-the-firmware)
- [Installing on the SmallTV Ultra](#installing-on-the-smalltv-ultra)
- [First-time Wi-Fi setup](#first-time-wi-fi-setup)
- [Playing](#playing)
- [Updating DiceMon](#updating-dicemon)
- [Going back to the stock firmware](#going-back-to-the-stock-firmware)
- [Customising](#customising)
- [HTTP API](#http-api)
- [Troubleshooting](#troubleshooting)

---

## Features

- One roll per day. The day resets at local midnight; the clock comes from NTP.
- 151 creatures, each with a two-frame idle animation.
- Rolling animation on the device and on the phone at the same time.
- Your progress is kept in flash, so it survives reboots and power loss.
- Brightness slider and a backlight-polarity switch in the web app.
- Firmware updates over Wi-Fi from `/update`, with no USB cable.
- Reachable at **http://dicemon.local** (mDNS) as well as by IP address.
- Built-in Wi-Fi setup hotspot (`DiceMon-Setup`) on first boot.

## Hardware

| | |
|---|---|
| Device | GeekMagic **SmallTV Ultra** (tested starting from stock firmware V9.0.40) |
| MCU | ESP8266, 4 MB flash |
| Display | ST7789 240×240 over SPI (DC = GPIO0, RST = GPIO2, backlight = GPIO5) |

## Project layout

```
dicemon/
├── firmware/dicemon/
│   ├── dicemon.ino        # main sketch: display, game logic, web server
│   ├── creatures.h        # GENERATED – sprites, palettes, names (do not edit by hand)
│   └── web_ui.h           # phone web app + Wi-Fi setup page (HTML/JS in PROGMEM)
├── tools/
│   └── gen_creatures.py   # generates creatures.h and preview.png
├── docs/images/           # README images
├── preview.png            # sprite sheet of all 151 creatures (both frames)
├── build/                 # compiled output (git-ignored)
└── stock-firmware/        # backup of the original GeekMagic firmware (git-ignored)
```

## Building the firmware

### 1. Install the toolchain

You need either [arduino-cli](https://arduino.github.io/arduino-cli/) or the Arduino IDE.

```bash
# ESP8266 core
arduino-cli config add board_manager.additional_urls https://arduino.esp8266.com/stable/package_esp8266com_index.json
arduino-cli core update-index
arduino-cli core install esp8266:esp8266

# Libraries
arduino-cli lib install "Adafruit GFX Library" "Adafruit ST7735 and ST7789 Library"
```

Tested with ESP8266 core **3.1.2**, Adafruit GFX **2.0.0** and Adafruit ST7735/ST7789 **1.12.0**.

### 2. Compile

```bash
arduino-cli compile \
  --fqbn esp8266:esp8266:generic:eesz=4M2M \
  firmware/dicemon \
  --output-dir build
```

The file to flash is **`build/dicemon.ino.bin`** (about 500 KB).

> **Arduino IDE:** choose *Board → ESP8266 → Generic ESP8266 Module* and *Flash Size → 4MB (FS:2MB OTA:~1019KB)*, then use *Sketch → Export Compiled Binary*.

### 3. (Optional) Regenerate the creatures

`creatures.h` is generated. If you change names, elements, tiers or the sprite generator in `tools/gen_creatures.py`, run:

```bash
python3 tools/gen_creatures.py
```

This rewrites `firmware/dicemon/creatures.h` and `preview.png`. It uses only the Python standard library.

<p align="center"><img src="docs/images/creatures.png" width="560" alt="All 151 creatures"></p>

## Installing on the SmallTV Ultra

You can install DiceMon **over Wi-Fi** from the stock firmware's web page. You don't need to open the case or use a USB serial adapter.

> ⚠️ **Back up first.** Keep a copy of the stock firmware (for example `FW-Smalltv-Ultra-V9.0.40.bin`, from GeekMagic) so you can go back later. This repo expects it in `stock-firmware/`, which is git-ignored.

1. **Connect the SmallTV to your Wi-Fi** with the stock firmware, as described in GeekMagic's instructions. The screen then shows its IP address.
2. On a computer on the same network, open `http://<smalltv-ip>/` in a browser.
3. Go to the firmware update / OTA page. On most stock versions it is at **`http://<smalltv-ip>/update`**.
4. Choose **`build/dicemon.ino.bin`** and click **Update**.
5. Wait about 30 seconds. The device reboots into DiceMon.

```
 Computer browser                     SmallTV Ultra
 ──────────────────                   ─────────────
 http://<ip>/update  ──upload .bin──▶  flashes, reboots
                                      ▼
                                      "Connecting to Wi-Fi..."
```

DiceMon tries the Wi-Fi network the stock firmware had saved. If it connects, you go straight to the game. If not, it starts the setup hotspot (next section).

> **USB fallback:** if OTA isn't possible (for example the device won't boot), you can flash the `.bin` over the board's serial pads with `esptool.py write_flash 0x0 build/dicemon.ino.bin`, using a 3.3 V USB-serial adapter with GPIO0 held low at power-on.

## First-time Wi-Fi setup

If DiceMon can't join a network within 20 seconds, it opens its own hotspot and shows these instructions:

<p align="center">
  <img src="docs/images/screen-setup.png" width="300" alt="Device showing Wi-Fi setup instructions">
  <img src="docs/images/web-wifi-setup.png" width="380" alt="Wi-Fi setup page on a phone">
</p>

1. On your phone, join the Wi-Fi network **`DiceMon-Setup`** (it has no password).
2. Open **http://192.168.4.1** in the browser. Many phones open it for you.
3. Enter your home Wi-Fi name and password, then tap **Save & reboot**.
4. Switch your phone back to your normal Wi-Fi.

If nobody connects to the hotspot within 5 minutes, the device restarts and tries your saved Wi-Fi again. This helps after a router outage.

> The ESP8266 only supports **2.4 GHz** Wi-Fi.

## Playing

1. With your phone on the same network, open **http://dicemon.local**, or the IP address shown at the bottom of the device screen.
2. Tap **Roll today's dice**. The dice spins on your phone and on the device, then your new creature is revealed.
3. Come back tomorrow. The bottom line on the device counts down to your next roll.

The web app also shows:

- **Collection:** every creature you've caught. Missing ones appear as silhouettes marked `???`.
- **Screen:** a brightness slider, plus **Flip backlight** for when the screen stays dark (some units have inverted backlight wiring).
- **Device:** the IP address, firmware version, a link to firmware update, and **Reset progress**, which erases your collection after you confirm.

| Device screen | Meaning |
|---|---|
| `Roll ready! 192.168.x.x` (blinking) | Today's roll is waiting |
| `Next roll in HH:MM:SS` | Already rolled today |
| `Syncing clock...` | Waiting for NTP. You can't roll until the clock is set |
| `ALL CAUGHT! You are a champion!` | Collection complete 🏆 |

## Updating DiceMon

DiceMon has its own OTA updater:

1. Build a new `build/dicemon.ino.bin`.
2. Open **http://dicemon.local/update** and upload the file.

Your collection is kept across updates. The exception is a change to `SAVE_MAGIC` in `dicemon.ino`, which resets the save format.

## Going back to the stock firmware

1. Open **http://dicemon.local/update**.
2. Upload the stock firmware `.bin`, for example `stock-firmware/unzipped/FW-Smalltv-Ultra-V9.0.40.bin`.
3. The device reboots into the GeekMagic firmware.

## Customising

The main settings are at the top of [`firmware/dicemon/dicemon.ino`](firmware/dicemon/dicemon.ino):

| Setting | Default | What it does |
|---|---|---|
| `TZ_INFO` | `EET-2EEST,M3.5.0/3,M10.5.0/4` (Greece) | Time zone used for the midnight reset. Use a [POSIX TZ string](https://github.com/nayarsystems/posix_tz_db/blob/master/zones.csv) for your zone. |
| `HOSTNAME` | `dicemon` | mDNS name (`http://<name>.local`) |
| `SETUP_AP` | `DiceMon-Setup` | Name of the setup hotspot |
| `FW_VERSION` | `1.1.0` | Shown in the web app |
| `SAVE_MAGIC` | `0xD1CE0002` | Change it to force a save reset when you change the `Save` struct |

The number of creatures is limited to 160 by the save layout (`order[160]`).

## HTTP API

The web app uses a small JSON API, which you can also call from scripts:

| Method | Path | Description |
|---|---|---|
| GET | `/api/state` | Collection order, roll count, `canRoll`, seconds until next roll, last catch, brightness, IP, version |
| POST | `/api/roll` | Do today's roll. Returns `{ok, dice, creature}` or `{ok:false, reason}` |
| POST | `/api/set?bri=5..100` | Set brightness |
| POST | `/api/set?flip=1` | Toggle backlight polarity |
| POST | `/api/reset?confirm=yes` | Erase the collection (keeps screen settings) |
| GET/POST | `/update` | OTA firmware upload |

```bash
curl http://dicemon.local/api/state
curl -X POST http://dicemon.local/api/roll
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Screen is black, but the web page works | Tap **Flip backlight** in the web app, or raise the brightness |
| Stuck on `Syncing clock...` | The device can't reach `pool.ntp.org` / `time.google.com`. Check that your network allows outgoing NTP (UDP 123) |
| `dicemon.local` doesn't open | Some Android phones and Windows PCs don't support mDNS. Use the IP shown on the device |
| Keeps showing the setup screen | The saved Wi-Fi is wrong or uses 5 GHz. Run setup again with a 2.4 GHz network |
| The roll resets at the wrong hour | Set `TZ_INFO` for your time zone and reflash |

## License

[MIT](LICENSE). DiceMon is an unofficial project and is not affiliated with GeekMagic.
