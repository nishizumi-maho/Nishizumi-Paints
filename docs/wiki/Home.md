# Nishizumi Paints Wiki

This folder is the versioned source of the Nishizumi Paints manual. It is written to stand on its own inside the repository and can also be mirrored to a GitHub wiki later.

Nishizumi Paints is a Windows desktop companion for iRacing. It watches live sessions, downloads normal Trading Paints liveries, fills gaps with configurable random fallback sources, manages AI rosters, and keeps the whole workflow usable for both casual and advanced users.

Version 7.0 consolidates the work since 6.5 into one public release: Team-session driver personal fallback, smarter Team driver-swap handling, Session table multi-select actions, double-click camera switching, random favorites/blocklist, paint-history restore, and a cleaner Random tab layout.

## What the app does

- monitors the iRacing SDK and reacts to session changes
- keeps your own paints visible in the iRacing UI 3D car viewer at all times
- downloads real Trading Paints assets when they exist
- applies public-showroom fallback for cars, helmets, and suits when they do not
- keeps a local RandomPool for reusable fallback assets
- supports per-driver overrides and quick randomization from the Session tab
- supports multi-select Session actions for compatible driver operations
- can switch the in-game camera to a driver by double-clicking the Session row
- remembers random fallback favorites, blocked sources, and previous paint snapshots
- syncs AI rosters and AI livery assets
- gives iRacing Career Mode AI drivers random or collection paints and keeps them for the whole career
- runs in Easy mode, Advanced mode, tray/background mode, and headless mode

## Recommended reading order

1. [Installation and Updating](Installation-and-Updating)
2. [Quick Start Wizard](Quick-Start-Wizard)
3. [General Tab](General-Tab)
4. [iRacing UI Car Previews](iRacing-UI-Car-Previews)
5. [Session Tab](Session-Tab)
6. [Random Tab](Random-Tab)
7. [Showroom Tab](Showroom-Tab)
8. [Online Fallback System](Online-Fallback-System)
9. [Local RandomPool](Local-RandomPool)
10. [Showroom Mapping and Collections](Showroom-Mapping-and-Collections)
11. [AI Tab](AI-Tab)
12. [Career Mode AI](Career-Mode-AI)
13. [Background and Headless Modes](Background-and-Headless-Modes)
14. [Release 7.0](Release-7.0)
15. [Troubleshooting](Troubleshooting)

## Core concepts

### Normal Trading Paints downloads

If a driver already has a usable Trading Paints paint for the current car and session, Nishizumi Paints downloads it through the normal manifest flow and installs it into the iRacing paint folder.

### Public online fallback

If a driver does not have a usable Trading Paints paint, the app can fetch a public showroom paint directly. This is the main no-browser online fallback path, including cars, helmets, and suits.

### RandomPool

The RandomPool is the local reusable fallback cache. It can be filled manually from the Showroom tab, from collection imports, or from optional recycling of session paints.

### Collection pool

The app can also cache paints from Trading Paints collections. This is useful for curated themed sets that should be reused locally without relying on a live session fetch. The general Collection pool works only with Online. In the Random tab you choose what happens when the collections can't cover a driver: **Give a random paint (public showroom, then your local pool)**, **Reuse a collection paint**, or **Keep their current paint**. Collection paints are reused only when you choose **Reuse a collection paint**; it is not automatic.

### Career Mode AI

In iRacing Career races, the AI drivers can get random paints, paints from your own career collections, or both. Each driver can keep the first paint for the whole career. Career AI use only their own career collections, never the general Collection pool. See [Career Mode AI](Career-Mode-AI).

### Per-driver memory

The Session tab can remember fixed overrides for a driver. It can also forget them. Forgetting now restores a driver back to the real Trading Paints paint if the driver had one and only clears fallback memory when the driver did not.

### Paint history and restore

Before overwriting a car, helmet, or suit, the app stores a local history snapshot. `Restore previous` copies that snapshot back, clears fixed-override metadata, updates the Session table source state, and reloads only affected cars.

### Team driver fallback

In Team sessions, the app tries the Team paint first. If the Team item is missing, it can use the current driver's personal car, helmet, or suit before random fallback. Driver swaps are confirmed before repainting, and the app retries briefly afterward to catch late iRacing or Trading Paints updates.

## User-interface modes

### Easy mode

Easy mode keeps only the basic screen visible:

- current status
- startup/background behavior
- basic random paint controls
- the Career Mode AI choice
- the minimum options needed for a new or casual user
- **Run Quick Start again…** to go through the setup wizard again

### Advanced mode

Advanced mode exposes the full tab set:

- Session
- General
- AI
- Random
- Showroom
- Logs

You can switch between Easy mode and Advanced mode at any time from inside the app.

### Window size and scrolling

Every tab is a scrollable page. A tab that fits the window looks and behaves exactly like a fixed one, and panels that stretch to the bottom of the window still stretch. A tab that does not fit shows a scrollbar, so no option is ever cut off below the window. The mouse wheel scrolls the tab under the pointer, `Shift` and the wheel scroll sideways, and lists with their own scrollbar keep the wheel while the pointer is over them.

The window opens at 1440x760, or smaller when the screen cannot fit that, and can be resized down to 960x560.

## Architecture references

For code-oriented documentation, also read:

- [Architecture Overview](Architecture-Overview)
- [Runtime Paths and Files](Runtime-Paths-and-Files)
- [Session and Download Pipeline](Session-and-Download-Pipeline)
- [Source Code Map](Source-Code-Map)
- [`trading_paints_unofficial_api_sdk.md`](../../trading_paints_unofficial_api_sdk.md)
