# BabySmash!

A game for babies who like to bang on the keyboard.

As babies or children smash on the keyboard, colored shapes, letters and numbers appear on the screen and are spoken aloud to help with letter and number recognition.

**Download the latest release:** [GitHub Releases](https://github.com/shanselman/babysmash/releases)

## Features

- 🎨 Colorful shapes with happy faces (Circle, Heart, Hexagon, Star, Triangle, and more)
- 🔤 Letters and numbers with text-to-speech
- 🔊 Fun sounds and giggles
- 🖥️ Multi-monitor support
- 🔒 Locks out system keys on Windows to prevent accidental exits
- 🔄 **Auto-updates** via GitHub Releases (Windows)
- 🐧 **Linux support** via Avalonia
- 🍎 **macOS support** via Avalonia

## Downloads

| Platform | Download | Notes |
|----------|----------|-------|
| **Windows** | `winget install Hanselman.BabySmash` | Windows Package Manager |
| **Windows** | [BabySmash-Setup.exe](https://github.com/shanselman/babysmash/releases/latest/download/BabySmash-Setup.exe) | Installer with auto-updates |
| **Windows** | [BabySmash-win-x64.zip](https://github.com/shanselman/babysmash/releases/latest/download/BabySmash-win-x64.zip) | Portable version |
| **Debian/Ubuntu** | [.deb package](https://github.com/shanselman/babysmash/releases/latest) | Easy install with package manager |
| **Fedora/RHEL** | [.rpm package](https://github.com/shanselman/babysmash/releases/latest) | Easy install with package manager |
| **Linux** | [BabySmash-linux-x64.tar.gz](https://github.com/shanselman/babysmash/releases/latest/download/BabySmash-linux-x64.tar.gz) | Manual installation |

---

## Windows

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Any key | Display shapes/letters! |
| `Ctrl+Shift+Alt+O` | Options dialog |
| `Alt+F4` | Exit |

### Requirements

- Windows 10 or later (64-bit)
- No .NET installation required (self-contained)

### Touchpad Gestures

BabySmash blocks most keyboard shortcuts, but **Windows touchpad gestures** (like three-finger swipe for Task View) are handled at the OS level and cannot be blocked by applications.

**To prevent accidental exits via touchpad:**

1. Open **Windows Settings** → **Bluetooth & devices** → **Touchpad**
2. Under **Three-finger gestures**, set "Swipes" to **Nothing**
3. Optionally disable four-finger gestures too

---

## macOS

### Installation

BabySmash for macOS is currently build-validated and source-only: CI builds app bundles as build artifacts on every release tag, but there is no public release download until Developer ID signing and notarization are configured.

Build and run from source:

```bash
dotnet publish BabySmash.Linux/BabySmash.Linux.csproj -c Release -r osx-arm64 --self-contained
```

(Substitute `osx-x64` for Intel Macs.)

It uses the built-in `/usr/bin/say` for text-to-speech and `/usr/bin/afplay` for sound playback.

BabySmash uses borderless, per-display windows on macOS, but it does not globally block system shortcuts such as Command+Tab, Mission Control, or Command+Q.

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Any key | Display shapes/letters! |
| `Alt+O` | Options dialog |
| `Escape` | Exit |

### Requirements

- macOS 14 or later
- Apple Silicon (`osx-arm64`) or Intel (`osx-x64`)
- .NET 10 SDK (for building from source)

---

## Linux

### Installation

#### Option 1: Package Manager (Recommended)

**Debian/Ubuntu:**

Download the `babysmash_<version>_amd64.deb` asset from the
[latest release](https://github.com/shanselman/babysmash/releases/latest).
Open a terminal in the directory containing the downloaded package, then run:

```bash
sudo dpkg -i babysmash_*_amd64.deb
sudo apt-get install -f  # Install dependencies if needed
```

**Fedora/RHEL/CentOS:**

Download the `babysmash-<version>-<release>.x86_64.rpm` asset from the
[latest release](https://github.com/shanselman/babysmash/releases/latest).
Open a terminal in the directory containing the downloaded package, then run:

```bash
sudo rpm -i babysmash-*.x86_64.rpm
# or on Fedora:
sudo dnf install babysmash-*.x86_64.rpm
```

After installation, BabySmash will appear in your application menu under Games!

To run from terminal:
```bash
babysmash
```

#### Option 2: Manual Installation (Tarball)

1. Download and extract:
   ```bash
   tar -xzf BabySmash-linux-x64.tar.gz
   ```

2. Install dependencies:
   ```bash
   # For text-to-speech
   sudo apt install espeak
   
   # For audio (one of these)
   sudo apt install pulseaudio-utils  # for paplay
   # or
   sudo apt install alsa-utils        # for aplay
   ```

3. Run:
   ```bash
   ./babysmash
   ```

### Add to Application Menu (Manual Install Only)

If you used the tarball (manual installation), you can optionally add BabySmash to your desktop's app launcher:

```bash
# Copy executable to a permanent location
sudo cp babysmash /usr/local/bin/

# Install the icon
sudo cp babysmash.png /usr/share/icons/hicolor/256x256/apps/

# Install desktop entry
cp babysmash.desktop ~/.local/share/applications/

# Update icon cache
gtk-update-icon-cache /usr/share/icons/hicolor/ 2>/dev/null || true
```

**Note:** This is automatically done when using .deb or .rpm packages!

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Any key | Display shapes/letters! |
| `Alt+O` | Options dialog |
| `Escape` | Exit |

### Requirements

- 64-bit Linux (x64)
- `espeak` for text-to-speech
- `paplay` or `aplay` for audio
- No .NET installation required (self-contained)

**Note:** Dependencies are automatically installed when using .deb or .rpm packages!

---

## Localization / Language Support

BabySmash automatically uses your **keyboard language** for:

1. **Text-to-speech voice** - Shapes and colors are spoken in your language
2. **Shape/color names** - Translated to your locale (if available)
3. **Word order** - "Red Circle" (English) vs "Círculo Vermelho" (Portuguese)

**Supported locales:** English (en), German (de), Spanish (es), French (fr), Greek (el), Latvian (lv), Portuguese (pt-BR, pt-PT), Russian (ru)

### Adding a New Language

Create a JSON file in `Shared/Resources/Strings/` named `{locale}.json` (e.g., `ja-JP.json` for Japanese):

```json
{
  "ColorShapeFormat": "{0} {1}",
  "Circle": "丸",
  "Red": "赤",
  ...
}
```

- Use `"{0} {1}"` for color-first languages (English: "Red Circle")
- Use `"{1} {0}"` for shape-first languages (Portuguese: "Círculo Vermelho")

---

## Building from Source

Requires [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0)

```bash
git clone https://github.com/shanselman/babysmash.git
cd babysmash

# Windows
dotnet run

# Linux/macOS Avalonia frontend
dotnet run --project BabySmash.Linux
```

### Publish Executables

```bash
# Windows
dotnet publish -c Release -r win-x64 --self-contained

# Linux
dotnet publish BabySmash.Linux -c Release -r linux-x64 --self-contained

# macOS
dotnet publish BabySmash.Linux -c Release -r osx-arm64 --self-contained
dotnet publish BabySmash.Linux -c Release -r osx-x64 --self-contained
```

---

## History

Originally developed by [Scott Hanselman](https://www.hanselman.com), based on AlphaBaby.

- **v1-v2**: Original .NET Framework 3.5 version
- **v3.0**: Migrated to .NET 10, single-file deployment
- **v4.0**: Linux support via Avalonia, shared resources, auto-updates
- **v5.0**: macOS support via Avalonia

> **Looking for the original code?** The legacy .NET Framework 3.5 version is preserved in the [legacy-dotnet35](https://github.com/shanselman/babysmash/tree/legacy-dotnet35) branch.

## License

See [LICENSE](LICENSE)
