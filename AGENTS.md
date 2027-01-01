# AGENTS.md

Quick context for coding agents working on BabySmash.

## What this repo is
- BabySmash is a keyboard-smash game for babies/kids.
- Two frontends:
  - Windows WPF app: `BabySmash.csproj` (net10.0-windows)
  - Linux Avalonia app: `BabySmash.Linux/BabySmash.Linux.csproj` (net10.0)
- Shared assets live in `Shared/Resources/` and are embedded into both apps.

## Repo structure
- Windows WPF entry points: `App.xaml.cs`, `MainWindow.xaml.cs`, `Controller.cs`
- Linux Avalonia entry points: `BabySmash.Linux/Program.cs`, `BabySmash.Linux/App.axaml.cs`, `BabySmash.Linux/MainWindow.axaml.cs`
- Shapes:
  - Windows: `Shapes/`
  - Linux: `BabySmash.Linux/Shapes/`
- Animation helpers:
  - Windows: `Tweening/`
  - Linux: `BabySmash.Linux/Core/Animation/`

## How to run/build
- Windows:
  - `dotnet run`
  - `dotnet publish -c Release -r win-x64 --self-contained`
- Linux:
  - `dotnet run --project BabySmash.Linux`
  - `dotnet publish BabySmash.Linux -c Release -r linux-x64 --self-contained`

## Update flow
- Windows auto-update is handled by Updatum in `App.xaml.cs`.
- Updates are pulled from GitHub Releases for `shanselman/babysmash`.
- The update is checked before launch so a parent can handle it before the game starts.

## Important behavior
- Windows uses a low-level keyboard hook to block system keys in `App.xaml.cs`.
- Linux currently relies on Avalonia key events (no global hook).
- Webcam "silly selfie" shapes (Windows only): `CameraService.cs` uses the FlashCap NuGet package to keep a
  recent snapshot; `Shapes/CameraFunBrush.cs` decorates it with random props/sparkles for ~1 in 5 non-letter
  shapes. Settings: `CameraEnabled`, `CameraDeviceId`. Camera failures must never throw; they surface as
  "Camera error: ..." in the main-screen status label.
- Auto-update (Windows) uses Updatum in `App.xaml.cs`.

## Shared resources
- Sounds: `Shared/Resources/Sounds/*.wav`
- Localization: `Shared/Resources/Strings/*.json`
- Word list: `Shared/Resources/Words.txt`

## Parity notes
- Try to keep Windows and Linux behavior aligned where feasible:
  - shape generation, sounds, word detection, fade/clear, cursor behavior
- Localization on Windows uses JSON resources; Linux TTS uses language mapping.
- Known gap: webcam shapes are not implemented on Linux yet (FlashCap also supports V4L2, so it can be reused).

## Settings
- Windows: `Properties/Settings.settings` and `Properties/Settings.Designer.cs`
  - Stored per version (`%LOCALAPPDATA%\...\<version>\user.config`).
    `App.xaml.cs` calls `Settings.Default.Upgrade()` once per new version (`UpgradeRequired` setting) so
    settings survive updates. Keep that call before anything that saves settings.
- Linux: JSON settings via `BabySmash.Linux/Platform/LinuxSettingsService.cs` (~/.config/babysmash/settings.json)

## Where to look first
- Windows gameplay: `Controller.cs`, `MainWindow.xaml.cs`
- Linux gameplay: `BabySmash.Linux/MainWindow.axaml.cs`

## Definition of done
- Report the tested revision (including local changes), commands and observations. Mark build,
  behavior, hardware and release evidence separately: pass, fail, unverified or not applicable.
- Windows: `pwsh -NoProfile -File .\scripts\verify.ps1` builds Release and checks settings migration
  without starting the game. A build alone does not prove behavior. For Linux changes also build
  `dotnet build BabySmash.Linux/BabySmash.Linux.csproj -c Release` and check the affected behavior.
- For changes to Windows settings, startup or packaging, verify an installed upgrade from the
  previous release in a fresh Windows Sandbox. Never install or launch the keyboard-hook app on
  the active desktop for verification. See [the repo /verify skill](.github/skills/verify/SKILL.md)
  for the control case, evidence and how to report missing proof.
- Basic manual smoke checks:
  - Windows: shapes render, sounds/tts fire, options dialog opens, update check does not block launch, keyboard hook blocks system keys.
  - Linux: shapes render, sounds/tts fire (espeak/paplay installed), options dialog opens, multi-monitor windows appear.

## CI and versioning
- CI is defined in `.github/workflows/build.yml` (Build BabySmash).
- Runs on all branches and PRs; release jobs run only on tags `v*`.
- Versioning uses GitVersion in both Windows and Linux builds:
  - GitTools Actions setup/execute v5 require GitVersion.Tool 7.0.x and .NET 10.
  - Non-release Windows checks also calculate versions and consume the outputs.
  - SemVer from GitVersion is injected into `Version`, `AssemblyVersion`, and `FileVersion`.
  - GitVersion config (`GitVersion.yml`):
    - `calculation.mode: ContinuousDelivery`
    - `calculation.tag-prefix: v`
    - `output.assembly-versioning-scheme: MajorMinorPatch`
    - `main` branch increments `Patch` with no label
- Windows artifacts are code-signed via Azure Trusted Signing (exe and installer).
- Linux builds produce three artifact types:
  - `.deb` package (Debian/Ubuntu) via nfpm
  - `.rpm` package (Fedora/RHEL) via nfpm
  - Tarball with `babysmash`, desktop entry, icon, and README
- nfpm is pinned and source-built with an explicit Go toolchain and compile settings in `build.yml`.
  Only branch pushes save its exact-key binary cache; GitHub isolates branches from main/releases.
  PRs and releases only restore it. Invalid entries
  rebuild from source; an immutable bad entry needs a cache-key epoch bump to stop repeated rebuilds.
  `go version -m` proves the module version (`nfpm --version` can say `dev`). On Linux with Go and
  PyYAML, run `python3 scripts/verify-nfpm-cache.py --output /absolute/new/scratch` for cache regressions.
- Release is created via `softprops/action-gh-release` with all artifacts.

## Release packaging
- Windows artifacts are built as self-contained single-file (`BabySmash.csproj`).
- Linux artifacts are built as self-contained single-file (`BabySmash.Linux/BabySmash.Linux.csproj`).
- Installer is configured in `installer.iss` (Windows) and `nfpm.yaml` (Linux).
- nfpm configuration:
  - Defines package metadata, dependencies, and file locations
  - Post-install/post-remove scripts in `scripts/` update icon cache
  - Automatically declares dependencies: `espeak`, `pulseaudio-utils | alsa-utils`

## Contribution guardrails
- Avoid breaking kiosk-style behavior on Windows (keyboard hook).
- Keep Windows and Linux in functional parity where reasonable.
- Preserve embedded resources and their names; they are used at runtime by name.
- Avoid large dependency additions without a clear cross-platform plan.

## Constraints
- Keep changes minimal and test on both platforms when possible.
