#!/usr/bin/env bash
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Please run as root: sudo ./install.sh"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REAL_USER="${SUDO_USER:-$USER}"
REAL_HOME="$(getent passwd "$REAL_USER" | cut -d: -f6)"

echo "[1/5] Installing DKMS kernel module..."
rm -rf /usr/src/excalibur-wmi-1.0
mkdir -p /usr/src/excalibur-wmi-1.0
cp "$SCRIPT_DIR/excalibur_wmi.c" "$SCRIPT_DIR/Makefile" "$SCRIPT_DIR/dkms.conf" /usr/src/excalibur-wmi-1.0/
dkms remove -m excalibur-wmi -v 1.0 --all 2>/dev/null || true
dkms add -m excalibur-wmi -v 1.0
dkms build -m excalibur-wmi -v 1.0
dkms install -m excalibur-wmi -v 1.0 --force

echo "[2/5] Configuring auto-load and udev permissions..."
echo "excalibur_wmi" > /etc/modules-load.d/excalibur_wmi.conf
echo 'ACTION=="add|change", SUBSYSTEM=="wmi", KERNEL=="644C5791-B7B0-4123-A90B-E93876E0DAAD*", RUN+="/bin/chmod 0666 %S%p/kbd_rgb"' > /etc/udev/rules.d/99-excalibur-rgb.rules
modprobe excalibur_wmi
udevadm control --reload-rules && udevadm trigger --subsystem-match=wmi

echo "[3/5] Installing Excalibur Keyboard Manager..."
install -Dm755 "$SCRIPT_DIR/excalibur_rgb.py" /usr/local/bin/excalibur-rgb
install -Dm644 "$SCRIPT_DIR/logo.png" /usr/local/share/icons/excalibur-rgb.png

echo "[4/5] Creating desktop entry..."
mkdir -p "$REAL_HOME/.local/share/applications"
cat > "$REAL_HOME/.local/share/applications/excalibur-rgb.desktop" <<EOF
[Desktop Entry]
Name=Excalibur Keyboard Manager
GenericName=Keyboard Backlight Controller
Comment=Casper Excalibur Linux Keyboard RGB Controller
Exec=/usr/local/bin/excalibur-rgb
Icon=/usr/local/share/icons/excalibur-rgb.png
Terminal=false
Type=Application
Categories=Utility;Settings;HardwareSettings;
Keywords=excalibur;keyboard;rgb;led;backlight;klavye;
EOF
chown "$REAL_USER:$REAL_USER" "$REAL_HOME/.local/share/applications/excalibur-rgb.desktop"

echo "[5/5] Done! Launch 'Excalibur Keyboard Manager' from your app menu or run: excalibur-rgb"
