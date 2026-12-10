#!/usr/bin/env python3
"""
Native Linux GUI & CLI for Casper Excalibur G770 Keyboard Backlight.
Talks to the excalibur_wmi kernel module via sysfs.
"""

import argparse
import colorsys
import glob
import os
import sys
import threading

SYSFS_GLOB = "/sys/bus/wmi/devices/644C5791-B7B0-4123-A90B-E93876E0DAAD*/kbd_rgb"
LOGO_PATH = "/usr/local/share/icons/excalibur-rgb.png"
AUTOSTART_DIR = os.path.expanduser("~/.config/autostart")
AUTOSTART_FILE = os.path.join(AUTOSTART_DIR, "excalibur-rgb.desktop")


def find_sysfs_path() -> str:
    matches = glob.glob(SYSFS_GLOB)
    if not matches:
        raise FileNotFoundError(
            "excalibur_wmi sysfs node not found. Load the module first:\n"
            "  sudo modprobe excalibur_wmi"
        )
    return matches[0]


def apply_rgb(zone: int, mode: int, brightness: int, r: int, g: int, b: int) -> None:
    path = find_sysfs_path()
    payload = f"{zone} {mode} {brightness} {r} {g} {b}\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(payload)


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def mix_hex(hex_color: str, factor: float) -> str:
    r, g, b = hex_to_rgb(hex_color)
    return f"#{int(r * factor):02x}{int(g * factor):02x}{int(b * factor):02x}"


def draw_rounded_rect(canvas, x1, y1, x2, y2, r=8, **kwargs):
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def is_autostart_enabled() -> bool:
    return os.path.exists(AUTOSTART_FILE)


def set_autostart(enabled: bool) -> None:
    if enabled:
        os.makedirs(AUTOSTART_DIR, exist_ok=True)
        with open(AUTOSTART_FILE, "w", encoding="utf-8") as f:
            f.write(
                "[Desktop Entry]\n"
                "Name=Excalibur Keyboard Manager\n"
                "Exec=/usr/local/bin/excalibur-rgb --minimized\n"
                f"Icon={LOGO_PATH}\n"
                "Terminal=false\n"
                "Type=Application\n"
                "X-GNOME-Autostart-enabled=true\n"
            )
    else:
        if os.path.exists(AUTOSTART_FILE):
            os.remove(AUTOSTART_FILE)


def run_gui(start_minimized: bool = False) -> None:
    import tkinter as tk
    from tkinter import messagebox

    BG = "#111215"
    PANEL = "#18191e"
    CARD = "#22242c"
    CARD_HOVER = "#2c2f3a"
    BORDER = "#2e313d"
    TEXT = "#f3f4f6"
    MUTED = "#9499a8"
    ACCENT = "#3b82f6"

    root = tk.Tk()
    root.title("Excalibur Keyboard Manager")
    root.geometry("880x600")
    root.resizable(False, False)
    root.configure(bg=BG)

    if os.path.exists(LOGO_PATH):
        try:
            icon_img = tk.PhotoImage(file=LOGO_PATH)
            root.iconphoto(True, icon_img)
        except Exception:
            pass

    selected_zone = tk.IntVar(value=0)
    selected_mode = tk.IntVar(value=1)
    selected_bright = tk.IntVar(value=2)
    zone_colors = {1: "#00b4ff", 2: "#00b4ff", 3: "#00b4ff"}

    class RoundedButton(tk.Canvas):
        def __init__(self, parent, text, width, height, radius=10, bg_col=CARD, fg_col=MUTED,
                     font=("Sans", 9, "bold"), command=None, parent_bg=PANEL):
            super().__init__(parent, width=width, height=height, bg=parent_bg, highlightthickness=0, cursor="hand2")
            self.w = width
            self.h = height
            self.r = radius
            self.bg_col = bg_col
            self.fg_col = fg_col
            self.command = command
            self.rect = draw_rounded_rect(self, 1, 1, width - 1, height - 1, r=radius, fill=bg_col, outline="")
            self.lbl = self.create_text(width // 2, height // 2, text=text, fill=fg_col, font=font)
            self.bind("<Button-1>", lambda _e: self.command() if self.command else None)
            self.bind("<Enter>", self._on_enter)
            self.bind("<Leave>", self._on_leave)

        def _on_enter(self, _e):
            if self.bg_col == CARD:
                self.itemconfig(self.rect, fill=CARD_HOVER)

        def _on_leave(self, _e):
            self.itemconfig(self.rect, fill=self.bg_col)

        def set_style(self, bg_col, fg_col, text=None):
            self.bg_col = bg_col
            self.fg_col = fg_col
            self.itemconfig(self.rect, fill=bg_col)
            self.itemconfig(self.lbl, fill=fg_col)
            if text is not None:
                self.itemconfig(self.lbl, text=text)

    # --- Top Bar ---
    topbar = tk.Frame(root, bg=PANEL, height=52, padx=24)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)

    tk.Label(topbar, text="EXCALIBUR", font=("Sans", 13, "bold"), bg=PANEL, fg=ACCENT).pack(side="left")
    tk.Label(topbar, text="  KEYBOARD MANAGER", font=("Sans", 13), bg=PANEL, fg=TEXT).pack(side="left")

    autostart_btn = None

    def toggle_autostart():
        new_state = not is_autostart_enabled()
        set_autostart(new_state)
        autostart_btn.set_style(
            ACCENT if new_state else CARD,
            "white" if new_state else MUTED,
            text=f"Açılışta Başlat: {'Açık' if new_state else 'Kapalı'}",
        )

    init_auto = is_autostart_enabled()
    autostart_btn = RoundedButton(
        topbar,
        f"Açılışta Başlat: {'Açık' if init_auto else 'Kapalı'}",
        width=165,
        height=28,
        radius=12,
        bg_col=ACCENT if init_auto else CARD,
        fg_col="white" if init_auto else MUTED,
        font=("Sans", 8, "bold"),
        parent_bg=PANEL,
        command=toggle_autostart,
    )
    autostart_btn.pack(side="right", pady=12)

    tk.Frame(root, bg=BORDER, height=1).pack(fill="x")

    # --- Keyboard Section ---
    kb_section = tk.Frame(root, bg=BG, padx=24, pady=14)
    kb_section.pack(fill="x")

    kb_hdr = tk.Frame(kb_section, bg=BG)
    kb_hdr.pack(fill="x", pady=(0, 8))

    zone_title_lbl = tk.Label(
        kb_hdr,
        text="Bölge: Tüm Klavye  (Bölge seçmek için klavye üzerine tıklayın)",
        font=("Sans", 9, "bold"),
        bg=BG,
        fg=MUTED,
    )
    zone_title_lbl.pack(side="left")

    pill_wrap = tk.Frame(kb_hdr, bg=BG)
    pill_wrap.pack(side="right")
    zone_pills = {}
    for z_id, label in [(0, "Tümü"), (1, "Sol"), (2, "Orta"), (3, "Sağ")]:
        b = RoundedButton(
            pill_wrap, label, width=58, height=26, radius=13,
            parent_bg=BG, command=lambda zi=z_id: select_zone(zi)
        )
        b.pack(side="left", padx=(6, 0))
        zone_pills[z_id] = b

    kb_frame = tk.Frame(kb_section, bg="#0b0c0e", highlightbackground=BORDER, highlightthickness=1)
    kb_frame.pack(fill="x")

    kb_canvas = tk.Canvas(kb_frame, width=828, height=206, bg="#0b0c0e", highlightthickness=0)
    kb_canvas.pack(padx=2, pady=2)

    ROWS = [
        [("Esc", 1.0, 1), ("F1", 1.0, 1), ("F2", 1.0, 1), ("F3", 1.0, 1), ("F4", 1.0, 1),
         ("F5", 1.0, 2), ("F6", 1.0, 2), ("F7", 1.0, 2), ("F8", 1.0, 2), ("F9", 1.0, 2),
         ("F10", 1.0, 2), ("F11", 1.0, 3), ("F12", 1.0, 3), ("Prt", 1.0, 3), ("Del", 1.0, 3),
         ("Home", 1.0, 3), ("PgUp", 1.0, 3), ("PgDn", 1.0, 3), ("End", 1.0, 3)],
        [("`", 1.0, 1), ("1", 1.0, 1), ("2", 1.0, 1), ("3", 1.0, 1), ("4", 1.0, 1), ("5", 1.0, 1),
         ("6", 1.0, 2), ("7", 1.0, 2), ("8", 1.0, 2), ("9", 1.0, 2), ("0", 1.0, 2), ("-", 1.0, 2),
         ("=", 1.0, 2), ("Back", 2.0, 2), ("Num", 1.0, 3), ("/", 1.0, 3), ("*", 1.0, 3), ("-", 1.0, 3)],
        [("Tab", 1.5, 1), ("Q", 1.0, 1), ("W", 1.0, 1), ("E", 1.0, 1), ("R", 1.0, 1), ("T", 1.0, 1),
         ("Y", 1.0, 2), ("U", 1.0, 2), ("I", 1.0, 2), ("O", 1.0, 2), ("P", 1.0, 2), ("[", 1.0, 2),
         ("]", 1.0, 2), ("\\", 1.5, 2), ("7", 1.0, 3), ("8", 1.0, 3), ("9", 1.0, 3), ("+", 1.0, 3)],
        [("Caps", 1.75, 1), ("A", 1.0, 1), ("S", 1.0, 1), ("D", 1.0, 1), ("F", 1.0, 1), ("G", 1.0, 1),
         ("H", 1.0, 2), ("J", 1.0, 2), ("K", 1.0, 2), ("L", 1.0, 2), (";", 1.0, 2), ("'", 1.0, 2),
         ("Enter", 2.25, 2), ("4", 1.0, 3), ("5", 1.0, 3), ("6", 1.0, 3), ("", 1.0, 3)],
        [("Shift", 2.25, 1), ("Z", 1.0, 1), ("X", 1.0, 1), ("C", 1.0, 1), ("V", 1.0, 1), ("B", 1.0, 2),
         ("N", 1.0, 2), ("M", 1.0, 2), (",", 1.0, 2), (".", 1.0, 2), ("/", 1.0, 2), ("Shift", 1.75, 2),
         ("▲", 1.0, 3), ("1", 1.0, 3), ("2", 1.0, 3), ("3", 1.0, 3), ("Ent", 1.0, 3)],
        [("Ctrl", 1.25, 1), ("Fn", 1.0, 1), ("Win", 1.0, 1), ("Alt", 1.25, 1), ("Space", 5.5, 2),
         ("Alt", 1.0, 2), ("Ctrl", 1.0, 2), ("◄", 1.0, 3), ("▼", 1.0, 3), ("►", 1.0, 3),
         ("0", 2.0, 3), (".", 1.0, 3)],
    ]

    def draw_keyboard():
        kb_canvas.delete("all")
        unit = 41.2
        gap = 4
        y = 10
        row_h = 28

        cur_z = selected_zone.get()
        zone_bounds = {1: (8, 263), 2: (265, 570), 3: (572, 820)}
        for zi, (zx0, zx1) in zone_bounds.items():
            if cur_z in (0, zi):
                draw_rounded_rect(
                    kb_canvas, zx0, 5, zx1, 200, r=8,
                    outline=ACCENT if cur_z == zi else "#1e2430",
                    width=1,
                    fill="#101218",
                    tags=(f"zone_{zi}",),
                )

        for r_idx, row in enumerate(ROWS):
            x = 13
            rh = 22 if r_idx == 0 else row_h
            for label, w_u, z_id in row:
                kw = w_u * unit - gap
                if label == "":
                    x += w_u * unit
                    continue
                col_hex = zone_colors[z_id]
                fill_c = mix_hex(col_hex, 0.28)
                draw_rounded_rect(
                    kb_canvas, x, y, x + kw, y + rh, r=5,
                    fill=fill_c,
                    outline=col_hex,
                    width=1,
                    tags=(f"zone_{z_id}",),
                )
                kb_canvas.create_text(
                    x + kw / 2, y + rh / 2,
                    text=label,
                    fill="#e5e7eb",
                    font=("Sans", 7, "bold"),
                    tags=(f"zone_{z_id}",),
                )
                x += w_u * unit
            y += rh + 4

    def select_zone(z_idx: int):
        selected_zone.set(z_idx)
        names = {0: "Tüm Klavye", 1: "Sol Bölge", 2: "Orta Bölge", 3: "Sağ Bölge"}
        zone_title_lbl.config(text=f"Bölge: {names[z_idx]}  (Bölge seçmek için klavye üzerine tıklayın)")
        for zi, b in zone_pills.items():
            b.set_style(ACCENT if zi == z_idx else CARD, "white" if zi == z_idx else MUTED)
        ref_col = zone_colors[1 if z_idx == 0 else z_idx]
        r, g, b = hex_to_rgb(ref_col)
        sync_inputs(r, g, b)
        draw_keyboard()

    for z in (1, 2, 3):
        kb_canvas.tag_bind(f"zone_{z}", "<Button-1>", lambda e, zi=z: select_zone(zi))

    # --- Bottom Controls ---
    controls = tk.Frame(root, bg=BG, padx=24, pady=6)
    controls.pack(fill="both", expand=True)

    left_col = tk.Frame(controls, bg=PANEL, highlightbackground=BORDER, highlightthickness=1, padx=18, pady=16)
    left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))

    right_col = tk.Frame(controls, bg=PANEL, highlightbackground=BORDER, highlightthickness=1, padx=18, pady=16)
    right_col.pack(side="right", fill="both", expand=True, padx=(10, 0))

    # --- Left Column: Spectrum + RGB/HEX + Circle Swatches ---
    tk.Label(left_col, text="Renk Seçimi", font=("Sans", 10, "bold"), bg=PANEL, fg=TEXT).pack(anchor="w", pady=(0, 10))

    spec_w, spec_h = 366, 26
    spec_canvas = tk.Canvas(left_col, width=spec_w, height=spec_h, bg=PANEL, highlightthickness=1, highlightbackground=BORDER, cursor="hand2")
    spec_canvas.pack(anchor="w", pady=(0, 12))

    for px in range(spec_w):
        hue = px / spec_w
        rf, gf, bf = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
        c_hex = rgb_to_hex(int(rf * 255), int(gf * 255), int(bf * 255))
        spec_canvas.create_line(px, 0, px, spec_h, fill=c_hex)

    def apply_color_to_selection(hex_col: str):
        z = selected_zone.get()
        if z == 0:
            for zi in (1, 2, 3):
                zone_colors[zi] = hex_col
        else:
            zone_colors[z] = hex_col
        r, g, b = hex_to_rgb(hex_col)
        sync_inputs(r, g, b)
        draw_keyboard()

    def on_spectrum_click(event):
        px = max(0, min(spec_w - 1, event.x))
        hue = px / spec_w
        rf, gf, bf = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
        apply_color_to_selection(rgb_to_hex(int(rf * 255), int(gf * 255), int(bf * 255)))

    spec_canvas.bind("<Button-1>", on_spectrum_click)
    spec_canvas.bind("<B1-Motion>", on_spectrum_click)

    rgb_row = tk.Frame(left_col, bg=PANEL)
    rgb_row.pack(fill="x", pady=(0, 14))

    r_var, g_var, b_var, hex_var = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()

    def sync_inputs(r: int, g: int, b: int):
        r_var.set(str(r))
        g_var.set(str(g))
        b_var.set(str(b))
        hex_var.set(rgb_to_hex(r, g, b).upper())
        preview_box.config(bg=rgb_to_hex(r, g, b))

    preview_box = tk.Frame(rgb_row, width=26, height=24, bg="#00b4ff", highlightbackground=BORDER, highlightthickness=1)
    preview_box.pack(side="left", padx=(0, 10))

    for lbl, var in [("R", r_var), ("G", g_var), ("B", b_var)]:
        tk.Label(rgb_row, text=lbl, font=("Sans", 8, "bold"), bg=PANEL, fg=MUTED).pack(side="left", padx=(0, 3))
        e = tk.Entry(rgb_row, textvariable=var, width=4, bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat", justify="center")
        e.pack(side="left", padx=(0, 8), ipady=3)

    tk.Label(rgb_row, text="HEX", font=("Sans", 8, "bold"), bg=PANEL, fg=MUTED).pack(side="left", padx=(4, 3))
    hex_entry = tk.Entry(rgb_row, textvariable=hex_var, width=8, bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat", justify="center")
    hex_entry.pack(side="left", ipady=3)

    def on_hex_enter(_event=None):
        val = hex_var.get().strip()
        if not val.startswith("#"):
            val = "#" + val
        if len(val) == 7:
            try:
                hex_to_rgb(val)
                apply_color_to_selection(val.lower())
            except ValueError:
                pass

    hex_entry.bind("<Return>", on_hex_enter)

    swatch_canvas = tk.Canvas(left_col, width=366, height=34, bg=PANEL, highlightthickness=0)
    swatch_canvas.pack(anchor="w")
    PRESETS = ["#ef4444", "#f97316", "#eab308", "#22c55e", "#06b6d4", "#3b82f6", "#8b5cf6", "#ec4899", "#ffffff"]
    for idx, col in enumerate(PRESETS):
        cx = 16 + idx * 40
        cy = 17
        oval = swatch_canvas.create_oval(cx - 13, cy - 13, cx + 13, cy + 13, fill=col, outline=BORDER, width=1)
        swatch_canvas.tag_bind(oval, "<Button-1>", lambda _e, c=col: apply_color_to_selection(c))

    # --- Right Column: Effects + Brightness + Apply ---
    tk.Label(right_col, text="Aydınlatma Efekti", font=("Sans", 10, "bold"), bg=PANEL, fg=TEXT).pack(anchor="w", pady=(0, 10))

    eff_grid = tk.Frame(right_col, bg=PANEL)
    eff_grid.pack(fill="x", pady=(0, 14))

    MODES = [
        (1, "Sabit"), (3, "Nefes"), (5, "Dalga"), (7, "Gökkuşağı"),
        (6, "Rastgele"), (4, "Kalp"), (2, "Yanıp Sön"), (0, "Kapalı"),
    ]
    mode_btns = {}

    def select_mode(m_val: int):
        selected_mode.set(m_val)
        for val, b in mode_btns.items():
            b.set_style(ACCENT if val == m_val else CARD, "white" if val == m_val else MUTED)

    for idx, (val, label) in enumerate(MODES):
        b = RoundedButton(
            eff_grid, label, width=86, height=32, radius=10,
            command=lambda v=val: select_mode(v)
        )
        b.grid(row=idx // 4, column=idx % 4, padx=(0, 6), pady=(0, 8))
        mode_btns[val] = b

    select_mode(1)

    br_row = tk.Frame(right_col, bg=PANEL)
    br_row.pack(fill="x", pady=(4, 0))
    tk.Label(br_row, text="Parlaklık:", font=("Sans", 9, "bold"), bg=PANEL, fg=MUTED).pack(side="left", padx=(0, 8))

    br_btns = {}

    def select_bright(b_val: int):
        selected_bright.set(b_val)
        for val, b in br_btns.items():
            b.set_style(ACCENT if val == b_val else CARD, "white" if val == b_val else MUTED)

    for val, label in [(0, "Kapalı"), (1, "Orta"), (2, "Yüksek")]:
        b = RoundedButton(
            br_row, label, width=56, height=28, radius=9,
            font=("Sans", 8, "bold"), command=lambda v=val: select_bright(v)
        )
        b.pack(side="left", padx=(0, 5))
        br_btns[val] = b

    select_bright(2)

    def on_apply():
        try:
            z = selected_zone.get()
            m = selected_mode.get()
            br = selected_bright.get()
            if z == 0:
                if zone_colors[1] == zone_colors[2] == zone_colors[3]:
                    r, g, b = hex_to_rgb(zone_colors[1])
                    apply_rgb(0, m, br, r, g, b)
                else:
                    for zi in (1, 2, 3):
                        r, g, b = hex_to_rgb(zone_colors[zi])
                        apply_rgb(zi, m, br, r, g, b)
            else:
                r, g, b = hex_to_rgb(zone_colors[z])
                apply_rgb(z, m, br, r, g, b)
        except Exception as exc:
            messagebox.showerror("Hata", str(exc))

    RoundedButton(
        br_row, "Uygula", width=92, height=34, radius=12,
        bg_col="#f3f4f6", fg_col="#111215", font=("Sans", 10, "bold"),
        command=on_apply
    ).pack(side="right")

    # --- System Tray Integration ---
    tray_icon = None

    def show_window():
        root.after(0, lambda: (root.deiconify(), root.lift()))

    def quit_app():
        if tray_icon:
            tray_icon.stop()
        root.after(0, root.destroy)

    def setup_tray():
        nonlocal tray_icon
        try:
            import pystray
            from PIL import Image, ImageDraw

            if os.path.exists(LOGO_PATH):
                img = Image.open(LOGO_PATH).resize((64, 64))
            else:
                img = Image.new("RGB", (64, 64), "#111215")
                d = ImageDraw.Draw(img)
                d.rounded_rectangle([8, 8, 56, 56], radius=12, fill="#3b82f6")

            menu = pystray.Menu(
                pystray.MenuItem("Excalibur Keyboard Manager'ı Aç", lambda: show_window(), default=True),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Parlaklık: Yüksek", lambda: apply_rgb(0, 1, 2, *hex_to_rgb(zone_colors[1]))),
                pystray.MenuItem("Parlaklık: Orta", lambda: apply_rgb(0, 1, 1, *hex_to_rgb(zone_colors[1]))),
                pystray.MenuItem("Işıkları Kapat", lambda: apply_rgb(0, 0, 0, 0, 0, 0)),
                pystray.MenuItem("Gökkuşağı Modu", lambda: apply_rgb(0, 7, 2, 255, 255, 255)),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Çıkış", lambda: quit_app()),
            )
            tray_icon = pystray.Icon("excalibur-rgb", img, "Excalibur Keyboard Manager", menu)
            threading.Thread(target=tray_icon.run, daemon=True).start()
        except Exception:
            pass

    root.protocol("WM_DELETE_WINDOW", root.withdraw)
    setup_tray()
    select_zone(0)
    if start_minimized:
        root.withdraw()
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Excalibur G770 Keyboard RGB Controller")
    parser.add_argument("--minimized", action="store_true", help="Start minimized in system tray")
    parser.add_argument("--zone", type=int, default=0, choices=[0, 1, 2, 3], help="0=All, 1=Left, 2=Mid, 3=Right")
    parser.add_argument("--mode", type=int, default=1, choices=range(0, 8), help="0=Off, 1=Static, 2=Blink, 3=Fade, 4=Heartbeat, 5=Wave, 6=Random, 7=Rainbow")
    parser.add_argument("--brightness", type=int, default=2, choices=[0, 1, 2], help="0=Off, 1=Med, 2=High")
    parser.add_argument("--rgb", nargs=3, type=int, metavar=("R", "G", "B"), help="RGB values (0-255)")
    args = parser.parse_args()

    if args.rgb:
        apply_rgb(args.zone, args.mode, args.brightness, args.rgb[0], args.rgb[1], args.rgb[2])
        print(f"Applied: zone={args.zone} mode={args.mode} brightness={args.brightness} rgb={args.rgb}")
    else:
        run_gui(start_minimized=args.minimized)


if __name__ == "__main__":
    main()
