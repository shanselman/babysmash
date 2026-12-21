---
name: verify
description: Verify BabySmash changes, including Windows settings migration and installed upgrades, and report evidence by revision.
---

# Verify BabySmash

Use this repository's `/verify` in place of a personal default. Test the changed
behavior, not just compilation. Do not publish, sign or trigger a release.

## Fast Windows check

From the repo root on Windows x64 with PowerShell 7 and the .NET 10 SDK:

```powershell
pwsh -NoProfile -File .\scripts\verify.ps1
```

The non-tag Windows CI job uses `-NoBuild` immediately after its versioned
Release build. Don't use that switch with stale output. The script prints HEAD,
working tree state and the DLL hash. The probe loads that DLL without constructing
`App`. It uses the real .NET settings provider in a unique disposable app profile,
not the player's profile. It moves synthetic settings to an older version folder,
checks defaults before migration, invokes the production upgrade method, reloads
the saved values, then verifies a later edit is not overwritten on repeat.
This does **not** prove startup calls the method, or that installers share an identity.

For Linux changes, run `dotnet build BabySmash.Linux/BabySmash.Linux.csproj -c Release`
and exercise the changed behavior on Linux. Check both frontends for shared changes.

## Installed Windows upgrade

For settings, startup or packaging changes, use the previous public installer
and a candidate built from the revision under test. Record tags, source SHAs,
installer SHA-256s and signature status. Check published hashes against GitHub
release metadata. A released pair proves only those binaries, not a later checkout.

1. Start a **fresh offline Windows Sandbox**. Copy in both installers separately.
   All installs, launches, typing and config edits below are guest-only. Do not
   adopt another session's guest, use a real profile or launch the game on the host.
2. Install the older `BabySmash-Setup.exe` with `/VERYSILENT /SUPPRESSMSGBOXES /NORESTART`.
   Require exit 0. Check `FileVersion` and `ProductVersion` of
   `%LOCALAPPDATA%\BabySmash\BabySmash.exe`, launch it, wait for the game window,
   exit with Alt+F4 and wait for the process to stop.
3. Find the unique `%LOCALAPPDATA%\Scott_Hanselman\BabySmash_Path_*\<old-version>\user.config`.
   In `userSettings/BabySmash.Properties.Settings`, set or add `ClearAfter=17`,
   `ForceUppercase=False` and `Sounds=Laughter`. Use the existing XML format,
   e.g. `<setting name="ClearAfter" serializeAs="String"><value>17</value></setting>`.
   Save a copy and hash. Don't create a candidate config.
4. Install the candidate over the same path without uninstalling. Check exit 0,
   new EXE version and absence of a new config **before launch**. Launch it.
   Require a distinct sibling `<new-version>\user.config` containing all three
   values and `UpgradeRequired=False`; confirm the old file hash is unchanged.
   Focus the game and type `abdefghjkq`. Capture mixed case if observed (case
   is randomized when not forced; an all-caps sample alone is inconclusive).
5. Exit, change **only** the new file to `ClearAfter=29`, `ForceUppercase=True`,
   and relaunch with the old file still present. Require 29, True, Laughter and
   `UpgradeRequired=False`. Repeat the input and check for uppercase letters.
   Keep the three synthetic config snapshots and screenshots, then destroy your guest.

## Report

Give the revision and dirty state, platform, commands, expected vs observed
results, artifact paths and remaining gaps. Mark each row **pass**, **fail**,
**unverified** (include blocker and next check), or **not applicable** (why).

| Evidence | Scope |
| --- | --- |
| Build | Which targets compiled and which DLL was checked |
| Behavior | Headless control, migration and repeat; separately, actual UI observations |
| Hardware | Only devices actually exercised; saved sound/camera values do not prove playback/capture |
| Release | Exact installed version pair, signatures and config comparisons; offline install does not test Updatum |
