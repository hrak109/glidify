<div align="center">

<img src="assets/icons/128x128.png" alt="Glidify Logo" width="84" height="84" />

# Glidify for Windows 11

### *Apple Magic Trackpad Kinetic Glide Scrolling for Windows 11*

Transform choppy mouse wheel notches and rigid trackpad movements into silky-smooth, fluid inertia glides with viscous exponential decay physics, a zero-lag 64-bit Win32 input hook, and a native Windows 11 Fluent Dark interface.

[![Platform](https://img.shields.io/badge/Platform-Windows%2011%20(x64)-0078D4?style=for-the-badge&logo=windows11&logoColor=white)](https://github.com/hrak109/glidify/releases/latest)
[![Latest Release](https://img.shields.io/github/v/release/hrak109/glidify?style=for-the-badge&label=Download&color=38bdf8)](https://github.com/hrak109/glidify/releases/latest)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)
[![Haistellar](https://img.shields.io/badge/By-Haistellar-6366f1?style=for-the-badge)](https://haistellar.com/products/glidify)

</div>

---

## 📥 Download & Install (Windows 11)

### Option 1: Windows 11 Installer *(Recommended)*
1. Go to the **[Latest Release](https://github.com/hrak109/glidify/releases/latest)**.
2. Download the latest Windows installer (**`Glidify-Setup-*.exe`**).
3. Double-click the installer and follow the setup wizard:
   - Installs **per-user** into `%LOCALAPPDATA%\Programs\Glidify` — **no administrator privileges required**.
   - Adds a **Start Menu** shortcut (and optional **Desktop** shortcut).
   - Optional **Launch Glidify automatically when Windows starts** (enabled by default; can be toggled anytime inside Glidify settings).
   - Cleanly removable anytime from **Windows Settings → Apps → Installed apps → Glidify**.

> **Windows SmartScreen Notice:** Because this free open-source release is not signed with a paid EV code-signing certificate, Windows may show *"Windows protected your PC"*. Click **More info** → **Run anyway** to proceed. You can verify the download hash against `SHA256SUMS.txt` attached to every release.

### Option 2: Portable Package (`Glidify-Portable-*.zip`)
1. Download **`Glidify-Portable-*.zip`** from the **[Latest Release](https://github.com/hrak109/glidify/releases/latest)**.
2. Extract the ZIP to a folder and double-click `Glidify.exe` (keep the `_internal` folder alongside it).
3. Settings are saved automatically to `%APPDATA%\Glidify\settings.json`.

### Option 3: Run from Python Source
1. Ensure **Python 3.10+** is installed with **Add Python to PATH** enabled.
2. Clone this repository and launch:
   ```powershell
   git clone https://github.com/hrak109/glidify.git
   cd glidify
   run_glidify.bat
   ```
   Or manually:
   ```powershell
   pip install -r requirements.txt
   python launcher.py
   ```

---

## 🚀 Quick Usage Guide

- **1-Click Presets:** Open Glidify and pick from *Apple Magic Glide*, *Deep Coasting Glide*, *Snappy Mac*, or *Direct Minimal* — changes apply instantly.
- **Live Scroll Playground:** Test your scroll curve, step size, friction, and touchpad momentum directly inside the app before closing the window.
- **System Tray Controls:** Closing the window minimizes Glidify silently to the system tray. Right-click the tray icon to open **Settings & Tuning**, **Toggle Active**, or **Exit Glidify**.
- **Modifier Shortcuts:**
  - Hold **`Ctrl`** to bypass smoothing for instant native browser/editor zoom.
  - Hold **`Alt`** for double scroll acceleration when flying through long files.
- **App Blacklist:** Add games or CAD apps (e.g., `cs2.exe`, `valorant.exe`, `Overwatch.exe`, `ApexLegends.exe`) so Glidify automatically bypasses input smoothing whenever they are in the foreground.
- **Settings File:** Stored in `%APPDATA%\Glidify\settings.json`.

---

## ✨ Features

- **Apple Magic Trackpad Kinetic Glide (`appleGlide`):** Viscous exponential decay and multi-page flick inertia deliver smooth coasting deceleration without abrupt stops.
- **Precision Touchpad & Mouse Tuning:** Includes a jitter deadzone filter, post-release momentum multiplier, and independent natural scroll direction inversion for touchpads vs. mouse wheels.
- **Ultra-Low Latency Win32 Input Hook (`WH_MOUSE_LL`):** Zero-delay bypass for mouse moves and clicks, with 200Hz–250Hz sub-pixel dispatch and 1ms multimedia timer accuracy (`timeBeginPeriod(1)`).
- **Native Fluent Dark GUI:** Self-contained desktop interface with live telemetry counters — no browser, no local web server, and no port conflicts.
- **Start with Windows Integration:** Registers and unregisters cleanly under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`.

---

## ❓ Troubleshooting & FAQ

- **Windows Defender SmartScreen says "Unknown Publisher"**: Click **More info** → **Run anyway**. You can verify the file hash against `SHA256SUMS.txt` on the release page with PowerShell: `Get-FileHash .\Glidify-Setup-*.exe -Algorithm SHA256`.
- **Smooth scrolling doesn't work inside Task Manager or Administrator terminals**: This is expected Windows security behavior (UIPI). Non-elevated apps cannot inject mouse events into elevated windows. Running Glidify as Administrator allows it to intercept those windows if needed.
- **How do I reset my settings?** Click **Reset to Recommended Defaults** inside the **General** tab, or delete `%APPDATA%\Glidify\settings.json`.
- **How do I uninstall?** Go to **Windows Settings → Apps → Installed apps → Glidify → Uninstall** (automatically stops running instances and cleans up the Startup entry).

---

## 🛠️ Building from Source

```powershell
# On Windows 11 with Python 3.10+ (and optional Inno Setup 6)
build_exe_windows.bat
```

- Portable folder output: `dist\Glidify\Glidify.exe` (with `_internal\`)
- Windows 11 Setup installer output (when Inno Setup 6 is installed): `dist-installer\Glidify-Setup-v<version>.exe`
- *Note:* `scripts/sign_app.ps1` is an optional local self-signing helper for your own development machine; self-signed certificates are only trusted on the machine that installs them.

Official releases are automatically built on `windows-latest` and published via [GitHub Actions](.github/workflows/release.yml) whenever a `v*.*.*` tag is pushed.

---

## 📁 Project Structure

```text
glidify/
├── core/
│   ├── autostart.py            # HKCU Windows Startup registry helper
│   ├── config.py               # Settings persistence (%APPDATA%\Glidify\settings.json)
│   ├── hook.py                 # 64-bit WH_MOUSE_LL hook & SendInput dispatcher
│   └── physics.py              # Apple Magic Trackpad kinetic glide physics engine
├── assets/icons/               # App & system tray icons (.ico, .png, .svg)
├── gui.py                      # Native Windows 11 Fluent Dark desktop interface
├── launcher.py                 # Entry point & system tray manager
├── installer/
│   └── glidify_setup.iss       # Inno Setup Windows 11 per-user installer script
├── scripts/
│   └── sign_app.ps1            # Optional local self-signing helper
├── .github/workflows/
│   └── release.yml             # Automated Windows build & GitHub Release workflow
├── glidify.spec                # PyInstaller standalone executable specification
├── build_exe_windows.bat       # Local Windows .exe + installer builder
├── run_glidify.bat             # Run directly from Python source
├── requirements.txt            # Python dependencies
└── LICENSE                     # MIT License
```

---

## 📄 License

Licensed under the [MIT License](LICENSE) — © 2026 [Haistellar](https://haistellar.com).
