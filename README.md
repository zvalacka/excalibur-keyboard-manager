<div align="center">

<img src="logo.png" alt="Excalibur Keyboard Manager Logo" width="110" />

# Excalibur Keyboard Manager

**100% Native Linux Keyboard RGB Driver & Desktop Controller for Casper Excalibur Laptops**

[![License: GPL v2](https://img.shields.io/badge/License-GPL%20v2-blue.svg?style=for-the-badge)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.en.html)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux-1793d1.svg?style=for-the-badge&logo=linux&logoColor=white)](https://kernel.org)
[![DKMS: Supported](https://img.shields.io/badge/DKMS-Auto--Rebuild-22c55e.svg?style=for-the-badge)](#installation)
[![WMI: 644C5791](https://img.shields.io/badge/ACPI%2FWMI-Native-3b82f6.svg?style=for-the-badge)](#architecture)

<br />

<img src="preview.png" alt="Excalibur Keyboard Manager UI" width="760" />

</div>

---

## Why This Exists

Casper Excalibur laptops control keyboard backlighting through a proprietary Windows ACPI/WMI interface (`644C5791-B7B0-4123-A90B-E93876E0DAAD`), leaving Linux users without out-of-the-box RGB control.  
**Excalibur Keyboard Manager** provides a lightweight, zero-bloatware **Linux WMI kernel module** (`excalibur_wmi`) paired with a modern **desktop GUI & CLI**.

## Features

- **Interactive Full-Keyboard Preview:** Realistic laptop layout with clickable **3-zone** selection (**Left**, **Middle**, **Right**, or **All**).
- **Live Color Controls:** Smooth HSV color spectrum bar, live `R / G / B` & `#HEX` inputs, and quick color presets.
- **All 8 Hardware Effects:** `Static`, `Breathing`, `Wave`, `Rainbow`, `Random`, `Heartbeat`, `Blink`, and `Off`.
- **3-Level Brightness:** Hardware `Off`, `Medium`, and `High` brightness levels.
- **System Tray & Autostart:** Minimizes to the system tray with quick-toggle actions and an optional autostart switch (off by default).
- **DKMS Kernel Protection:** Automatically rebuilds `excalibur_wmi.ko` whenever your Linux kernel updates.
- **Scriptable CLI:** Control lighting from terminal scripts, keybindings, or systemd services.

## Supported Models

Works on Casper Excalibur laptops exposing the `644C5791-B7B0-4123-A90B-E93876E0DAAD` WMI GUID:

| Model | Keyboard Zones | Status |
|---|---|---|
| **Excalibur G770** | 3 Zones (Left / Middle / Right) | Verified |
| **Excalibur G870 / G900 / G911** | 3 Zones | Supported |
| **Excalibur G650 / G670 / G750** | 3 Zones | Supported |

## Prerequisites

- **Arch Linux:**
  ```bash
  sudo pacman -S base-devel linux-headers dkms tk python-pillow
  pip install --break-system-packages pystray
  ```
- **Ubuntu / Debian:**
  ```bash
  sudo apt install build-essential linux-headers-$(uname -r) dkms python3-tk python3-pil python3-pystray
  ```

## Installation

```bash
git clone https://github.com/zvalacka/excalibur-keyboard-manager.git
cd excalibur-keyboard-manager
chmod +x install.sh
sudo ./install.sh
```

After installation, launch **Excalibur Keyboard Manager** from your application menu or run `excalibur-rgb` in the terminal.

## CLI Usage

```bash
# Set all zones to cyan, static mode, high brightness
excalibur-rgb --zone 0 --mode 1 --brightness 2 --rgb 0 180 255

# Enable rainbow mode
excalibur-rgb --zone 0 --mode 7 --brightness 2 --rgb 255 255 255

# Turn off keyboard backlight
excalibur-rgb --zone 0 --mode 0 --brightness 0 --rgb 0 0 0
```

## Architecture

- `excalibur_wmi.c`: Kernel WMI driver binding to `644C5791-B7B0-4123-A90B-E93876E0DAAD` via `wmidev_block_set()`, exposing `/sys/bus/wmi/devices/644C5791-B7B0-4123-A90B-E93876E0DAAD*/kbd_rgb`.
- `excalibur_rgb.py`: Native Python Tkinter/Canvas GUI, `pystray` system tray integration, and CLI.
- `dkms.conf` & `install.sh`: Automated DKMS registration, `udev` permissions, and desktop integration.

## License

GPL-2.0-or-later — see `LICENSE`.
