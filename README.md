# Nishizumi Paints

<img width="524" height="524" alt="Nishizumi Paints icon" src="https://github.com/user-attachments/assets/b3a5d4a8-3808-4696-8503-26c416f86f33" />

Nishizumi Paints is a Windows desktop companion for iRacing. It watches live sessions, downloads Trading Paints liveries, fills missing car, helmet, and suit assets from online or local fallback sources, and gives you manual control over individual drivers from the Session table.

Car identification is automatic: the app combines the iRacing SDK, Trading Paints manifests, and the live Trading Paints template catalog. New cars do not require a bundled mapping update or a user-edited JSON file.

[Download the latest release](https://github.com/nishizumi-maho/Nishizumi-Paints/releases/latest) · [Read the manual](./docs/wiki/Home.md) · [View the changelog](./CHANGELOG.md) · [Security policy](./SECURITY.md)

## Requirements

- Windows 10 or Windows 11
- iRacing
- Internet access for Trading Paints and public showroom downloads

## Install or update

1. Download the latest `NishizumiPaints-Setup-*.exe` from [Releases](https://github.com/nishizumi-maho/Nishizumi-Paints/releases/latest).
2. Run the installer.
3. Keep startup/background options enabled if you want monitoring to continue from the tray.
4. Finish the Quick Start wizard after first launch.

Upgrades use the same app ID and install path, so a newer installer can be run over an existing installation.

From 7.3.2 the installed app can update itself: when a newer release is found it offers to download and install it, and the **Install updates automatically** preference on the General tab does it without asking. The downloaded installer is only executed after its SHA-256 matches the digest published with the release and the download stayed on GitHub's release hosts; otherwise the release page is opened instead. Automatic installation needs the packaged `.exe` — source checkouts only report that an update exists.

From 7.5.1 the update prompt lists the highlights of the new release under **What's new:** before you install it. After an update, a short **What's new** window opens the first time the app window is shown on the new version. The **What's new** button on the General tab opens it again at any time.

## What's new in 7.5.1

- **Career Mode AI choices**: a new section on the Random tab decides what career AI drivers get: **Off – iRacing's default paints**, **Random paints only**, **My collections first, random paints for the rest**, or **Only my collections**. Career helmets and suits have their own switches, and career AI no longer use the general Collection pool.
- **Easy mode and Quick Start**: both now have the Career Mode AI choice. **Run Quick Start again…** opens the wizard again from the General tab or the Easy mode box.
- **Session tab colours**: new **Collection**, **Kept** and **Fixed** (was Override) statuses, each with its own colour, plus a colour legend. Career races no longer turn every row green.
- **Career cleanup**: career AI files leave the paint folder when you leave a career race, and the files 7.5.0 left behind are removed once.
- **Cleaner log and fewer texture reloads**, one per car in most passes.
- **What's new**: the update prompt shows the release highlights, and a short **What's new** window opens once after an update. Open it again from the General tab.

Your 7.5.0 settings are converted automatically. The [7.5.1 release notes](./docs/release-notes/7.5.1.md) list what changed, including a table of renamed labels.

## What's new in 7.5.0

- **Career Mode AI paints**: give each iRacing Career Mode AI driver a fixed car, helmet and suit from a Trading Paints showroom link, a `.tga` file on disk (**Assign file...**), the current paint, or a random pick. The paint comes back in every later race of that career and never shows up in ordinary AI races.
- **Career Mode AI** settings on the Random tab turn random paints for career AI drivers on or off, can keep each driver's first random paint for the whole career, and take **Career collections**: Trading Paints collections used only for career drivers, spread evenly when the collection is smaller than the field.

## What's new in 7.4.0

- **TP Download** tab: browse and download any Trading Paints member's car paints without being in a session, with 3-D and TGA previews, day/night/team/series/league context, selected/all downloads and a Friends list.
- **Showroom link preview**: drag or paste a Trading Paints showroom link onto the car preview to try the paint on your own car; it is copied to the iRacing paint folder and can be reloaded in the sim with `Ctrl+R`.
- **Session previews and tools**: preview the selected driver's car, helmet and suit, export images, and use **Forbid TP / Allow TP**, **Copy to AI**, aliases, friends and paint tags.
- **League and broadcast tools**: league decal library, per-driver league paints and warning decals by iRating and/or safety rating.
- **Faster downloads**: the field is requested in batches instead of one request per driver, cars on track download first, and failed downloads retry on the backup server.
- **Diagnostics and recovery**: **View log** with 31-day/10 MB retention, tracebacks for unhandled errors, a Trading Paints coexistence warning, an iRacing SDK check, safer session YAML handling and AI roster validation.
- The 7.3 scrolling and iRacing UI preview work, 7.2 automatic car identification, and the 7.1 Team fallback, RandomPool, collection and camera-switching improvements remain included.

## iRacing UI car previews

The iRacing UI renders the 3D car viewer from `Documents\iRacing\paint\<car>\car_<customer id>.tga` and the matching number, spec, decal, helmet, and suit files. Nishizumi Paints keeps those files present and current whenever iRacing is idle, and never touches them while a session is being processed.

Read the [iRacing UI Car Previews](./docs/wiki/iRacing-UI-Car-Previews.md) page for the customer ID resolution order, the refresh behavior, and troubleshooting.


## Session table quick guide

- Select one driver to manage that driver's car, helmet, or suit.
- Use `Ctrl+click` to toggle multiple drivers, or `Shift+click` to select a range.
- Compatible Session actions apply to every selected driver that can use that action.
- Double-click a driver row to switch the in-game iRacing camera to that driver's car using Chase.
- Use `Random` to fetch a new random fallback result for the selected item.
- Use `Favorite` or `Block` when the selected item came from a random fallback source.
- Use `Restore previous` to put back the last saved local paint-history snapshot.
- Use `Forget` to clear a fixed paint and return to the real Trading Paints or restored history source when available.

The colour of each car, helmet and suit cell tells you where the paint came from. The same legend is shown under the driver list:

| Status | Colour | Meaning |
| --- | --- | --- |
| ✓ Downloaded / ✓ Team paint / ↳ Driver paint | green | The driver's or team's own Trading Paints paint. |
| ◆ Fixed | raspberry | A paint you set for this driver on the Session tab. Used every time until you use `Forget`. |
| ★ Kept · collection / ★ Kept · random | brown | A Career Mode paint kept from an earlier race of this career. |
| ▣ Collection | teal | A paint from your collections in this race. |
| ↺ Random online | purple | A random paint from the Trading Paints public showroom. |
| ↺ Random local | amber | A random paint from your local pool. |
| ▶ Replay pack | slate | Restored from a replay pack. |
| ↓ Downloading | blue | Being downloaded or saved now. |
| ✕ Missing | red | No paint applied yet. |
| ○ iRacing default | grey | iRacing's default paint. |

Career AI drivers have **[Career AI]** after their name.

## Random paints quick guide

1. In **Step 1 • Who gets random paints?**, choose which targets can receive random paints: cars, helmets, suits, real drivers, and AI.
2. In **Career Mode AI (iRacing Career races)**, choose what career AI drivers get:
   - **Off – iRacing's default paints**
   - **Random paints only**
   - **My collections first, random paints for the rest**
   - **Only my collections**: drivers the collections can't cover keep iRacing's default paint. PRO and numbered paints are skipped.

   Paste your Trading Paints collection IDs or URLs into **Career collections (Trading Paints IDs or URLs):**. Career collections work with both Online and Local. Under **Also give career drivers:**, **Helmets** and **Suits** are on the Random tab only.
3. In **Step 2 • Where do random paints come from?**, choose **Online (recommended)** (public showroom, then your local pool) or **Local** (only your local pool).
4. In **Step 3 • Showroom, collection pool and local pool**, choose the public showroom sources, manage the **Local random paints pool** and, with Online, the general **Collection pool**. When you list collections there, choose what happens when the collections can't cover a driver:
   - **Give a random paint (public showroom, then your local pool)**
   - **Reuse a collection paint**
   - **Keep their current paint**

The Local random paints pool can be filled from manual Showroom imports, collections, or optional recycling of downloaded session car paints. More detail: [Random Tab](./docs/wiki/Random-Tab.md) and [Career Mode AI](./docs/wiki/Career-Mode-AI.md).

## Team session quick guide

The recommended 7.1 Team fallback order is:

1. Team paint for the item.
2. Current driver's personal paint for the same item, if the matching General-tab fallback option is enabled.
3. Random fallback, if the target is eligible.
4. iRacing default.

The Team driver-personal fallback options are split by car, suit, and helmet. Preloading is enabled by default so driver swaps can apply cached personal paints faster.

## Showroom tools

Open **Showroom** when you want to pre-fill paints manually instead of waiting for a live session fallback.

- **Car** downloads random public non-PRO paints for a car discovered from the live Trading Paints catalog.
- **Member ID** downloads a known member's car, helmet, and suit paints.
- **Teams** downloads known Team paints.
- **Showroom links** accepts one or more Trading Paints paint links.
- **Collection** imports usable public paints from a Trading Paints collection.

## TP Download tab

Open **TP Download** to browse a Trading Paints member's paints without a live session. Enter or confirm the member ID, press **Refresh**, select a car, then use the **Car** and **TGA** tabs to preview it. The context controls (day/night, team, series, league and custom numbers) show the paint Trading Paints would serve for that situation. **Download selected** or **Download all** copies the paints to `Documents\iRacing\paint` or a folder you choose. The **Friends** list can download every friend's paints in one click.

## Privacy notes

The normal 7.1 online fallback path is browserless and does not require a Trading Paints login, password, cookie, token, or browser profile. Runtime data such as settings, paint history, RandomPool files, collection caches, and local iRacing paint folders should stay local and should not be committed.

## Run from source

```powershell
python .\Nishizumi_Paintsv6_nobrowser.py
```

## Build from source

```powershell
.\scripts\build_nobrowser_dir.bat
.\scripts\build_installer.bat
```

## Documentation

The full manual is versioned in [`docs/wiki`](./docs/wiki/Home.md). It covers installation, every tab, runtime behavior, online fallback, RandomPool, collections, AI flows, tray/headless operation, troubleshooting, privacy, and the source-code layout.

## Support

Please use GitHub Issues for bug reports and feature requests.
