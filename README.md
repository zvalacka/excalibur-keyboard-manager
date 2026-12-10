<div align="center">

<img src="logo.png" alt="Excalibur Keyboard Manager Logo" width="128" />

# Excalibur Keyboard Manager

**100% Native Linux Keyboard RGB Driver & Desktop Controller for Casper Excalibur Laptops**

[![License: GPL v2](https://img.shields.io/badge/License-GPL%20v2-blue.svg)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.en.html)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux-1793d1.svg)](https://kernel.org)
[![DKMS: Supported](https://img.shields.io/badge/DKMS-Supported-22c55e.svg)](#installation)

</div>

---

## Features

- **Native Linux WMI Kernel Driver (`excalibur_wmi`):** Talks directly to the `644C5791-B7B0-4123-A90B-E93876E0DAAD` ACPI/WMI interface without bloatware.
- **DKMS Support:** Automatically rebuilds the kernel module on every Linux kernel update.
- **Interactive Full-Keyboard GUI:**
  - Realistic laptop keyboard layout with clickable **3-zone** selection (**Left**, **Middle**, **Right**, or **All**).
  - Live HSV color spectrum bar, `R / G / B` & `#HEX` inputs, and quick color presets.
  - All 8 hardware lighting effects: **Static**, **Breathing**, **Wave**, **Rainbow**, **Random**, **Heartbeat**, **Blink**, and **Off**.
  - 3-level hardware brightness control (**Off**, **Medium**, **High**).
- **System Tray & Autostart:** Minimizes cleanly to the system tray with quick actions and an optional autostart toggle (disabled by default).
- **CLI Support:** Scriptable command-line interface for automation and profiles.

## Supported Models

Works on Casper Excalibur laptops exposing the `644C5791-B7B0-4123-A90B-E93876E0DAAD` WMI GUID (including **G770**, **G870**, **G900**, **G911**, **G650**, **G670**, **G750**).

## Prerequisites

- **Arch Linux:** `sudo pacman -S base-devel linux-headers dkms tk python-pillow` + `pip install pystray`
- **Ubuntu / Debian:** `sudo apt install build-essential linux-headers-$(uname -r) dkms python3-tk python3-pil python3-pystray`

## Installation

```bash
git clone https://github.com/zvalacka/excalibur-keyboard-manager.git
cd excalibur-keyboard-manager
chmod +x install.sh
sudo ./install.sh
```

## CLI Usage

```bash
# Set all zones to cyan, static mode, high brightness
excalibur-rgb --zone 0 --mode 1 --brightness 2 --rgb 0 180 255

# Enable rainbow mode
excalibur-rgb --zone 0 --mode 7 --brightness 2 --rgb 255 255 255

# Turn off keyboard backlight
excalibur-rgb --zone 0 --mode 0 --brightness 0 --rgb 0 0 0
```
