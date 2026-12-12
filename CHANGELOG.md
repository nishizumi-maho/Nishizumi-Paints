# Changelog

All notable user-facing changes to Nishizumi Paints are documented here.

## [7.5.1] - 2026-12-12

### Added

- **Career Mode AI (iRacing Career races)** section on the Random tab, after Step 1, with one choice for career AI drivers: **Off – iRacing's default paints**, **Random paints only**, **My collections first, random paints for the rest** or **Only my collections**. With **Only my collections**, drivers the collections can't cover keep iRacing's default paint.
- **Also give career drivers:** with **Helmets** and **Suits**, switches of their own. Before, career helmets and suits followed the AI boxes under **Random helmets** and **Random suits**.
- **Career Mode AI** box in Easy mode and a **Career Mode AI** page in the Quick Start, after the random paints page.
- **Run Quick Start again…** in **General → Interface mode** and in the Easy mode box.
- Session tab statuses **Collection**, **Kept · collection** and **Kept · random**, a colour legend under the driver list, **[Career AI]** after career AI names and **Career Mode** in the session summary.
- **What's new in Nishizumi Paints <version>** window, shown once after an update (not on a fresh install), with **Open Career settings**, **Full release notes** and **OK**. **What's new** in **General → Actions** opens it again.
- The update prompt shows the release's highlights under **What's new:** before you install.
- **Clear old driver paints before fetching** on the General tab (it was only in Easy mode).
- `NISHIZUMI_PAINTS_LOG_DIR` environment variable to put the log file in another folder.

### Changed

- Career AI no longer take paints from the general **Collection pool**; only **Career collections** are used for them. A general pool set to collections only no longer blocks random paints for career AI.
- The general **Collection pool** asks **When the collections can't cover a driver:** with **Give a random paint (public showroom, then your local pool)**, **Reuse a collection paint** or **Keep their current paint**, instead of two checkboxes. Your reuse choice is no longer lost when you switch.
- Random tab: **Step 1 • Who gets random paints?**, **Step 2 • Where do random paints come from?** with a line per choice, and Step 2 stays visible when only career AI get random paints. With **Local**, the showroom sources and the general Collection pool are greyed out and the tab says why.
- Renamed: **Keep each driver's paint for the whole career**, **Reuse collection paints when there are more drivers than paints**, **Open TP showroom**, **Browse TP collections**, **Open cache folder**, **Real drivers**, **Skip the rest**. The duplicate **RandomPool** button on the Random tab is gone.
- Easy and Advanced mode use the same labels: **Auto refresh paints**, **Delete live session paints when the session ends**, **Keep my own paint locally**.
- Session tab: **Override** is now **Fixed**, in its own raspberry colour instead of the Downloaded green. Collection paints are teal, kept career paints brown. **Assign current** shows as Fixed, and **Forget** labels a paint by what it is.
- **Favorite** and **Block** work on kept random career paints; **Forget** works on collection paints.
- Leaving a Career Mode race deletes the career AI files from the paint folder. They come back from the kept copies in the next race. A refresh of the same race keeps them.
- Texture reloads are grouped: each car reloads once its car paint, helmet and suit are in, or 8 seconds after its first file. One INFO line per pass sums them up; the per-car lines are debug.
- Collection passes log one line per collection and one summary line per kind (cars, helmets, suits) with the reason for any leftovers. Per-driver lines are debug. A collection paint that fails to download gets up to two other picks.
- Paint history keeps no copy when the new file has the same bytes as the old one.
- The Quick Start **Use this ID** button saves the ID.

### Fixed

- Career races no longer turn every row green: kept career paints were shown as Override in the Downloaded green, and old career files on AI IDs 9700+ were taken for fixed paints in later races. A file now shows as Fixed or Kept only while it is still the paint of the driver in that slot.
- One-time removal of the career AI files 7.5.0 left in the paint folder (AI IDs 9700–9999, only files identical to a kept career paint), so they no longer show up in ordinary AI races.
- Career races, which all report SessionID 0, are no longer taken for one session.
- A kept career paint whose cached copy is gone is replaced by the next race's paint.
- The log file is no longer trimmed and reset after each background service restart, and the unit tests no longer write to the real log.

### Upgrade

- 7.5.0 Career settings are converted on the first start and logged once. A general Collection pool list used by career AI in Online mode is copied to **Career collections**. See `docs/release-notes/7.5.1.md` for the full mapping and the old-to-new label table.

## [7.5.0] - 2026-12-11

### Added

- **Career Mode AI paints.** The app recognises an iRacing Career Mode race (AI roster `Career Roster`) and gives each career AI driver their own fixed paints. Every **Driver fixed paints** action on the Session tab works on career AI drivers: **Assign link...** (Trading Paints showroom), **Assign current**, **Random**, **Restore previous** and **Forget**. A paint assigned to a career driver comes back in every later race of that career, written to the driver's current `car_<id>.tga`, `helmet_<id>.tga` and `suit_<id>.tga`.
- **Assign file...** on the Session tab: use a `.tga` from disk as a driver's fixed car, helmet or suit paint. A spec map saved next to the paint as `car_spec_<name>.mip` or `<name>_spec.mip` is used with it.
- **Career Mode AI** settings on the Random tab: **Random paints** turns random fallback paints for career AI drivers on or off, separately from ordinary AI races, and **Keep each driver's paint** keeps the first random paint a career driver gets for the rest of the career. Both are on by default.
- **Career collections** (PRO and numbered paints in a collection are skipped, as in the general pool) in the same box: Trading Paints collection IDs or URLs used only for Career Mode AI drivers, before the general collection pool, showroom and local pool. **Repeat collection paints when they run out** (on by default) covers a field larger than the collection.

### Changed

- When a collection has fewer paints than the field and repeats are allowed, the least-used paints are repeated first, so every paint is worn about equally instead of a few paints landing on many cars. This applies to the general collection pool too.
- Collection paints that career drivers already keep count as used, so drivers new to the career get paints nobody else wears while the collection has unused paints.
- Career AI paints are stored by driver name and car, not by UserID. Ordinary AI races use the same 9700+ UserIDs, so a career paint never shows up in an ordinary AI race, and a paint follows its driver if iRacing renumbers the career roster.

### Checked

- The Lamborghini Temerario GT3 added in the December 2026 iRacing update is recognised by the Trading Paints car catalog, and its showroom paints download with their spec maps.

## [7.4.0] - 2026-11-02

First published as the pre-releases `v7.4.0-beta.1` and `v7.4.0-beta.2`; this is the final release, offered by the in-app updater.

### Added

- **TP Download** tab: browse any member's Trading Paints car paints, preview them (3-D render and TGA), view the paint for a day/night, team, series or league context, and download selected or all paints. Includes a Friends list with "download all friends' paints".
- Showroom link preview: drag or paste a Trading Paints showroom link onto the car preview to try it; your own car's paint is copied to the iRacing paint folder (Ctrl+R in the sim reloads it).
- Session tab preview of the selected driver's car, helmet and suit, using the driver's iRacing pattern, colours and number when they have no livery, with image export to `Pictures\iRacing`.
- Session tab: **Forbid TP / Allow TP**, **Copy to AI**, driver/team aliases, friends and paint theme tags (with clipboard import/export).
- League library for league decals (all drivers, per class, per driver) and per-driver league paints, applied automatically in sessions of that league.
- Warning decals by iRating and/or safety rating (off by default).
- Default spec maps per car, car thumbnails, a replay name template copied on the checkered flag, iRacing folder sizes and free space, and an option to pause OneDrive and Dropbox while the app runs (off by default).
- Log file with **View log** on the Logs tab; unhandled errors from the window and its background threads are written to it.
- Warning when the Trading Paints app is running at the same time, with **Close Trading Paints**, **Keep both** and **Don't ask again**.
- **iRacing SDK** section on the General tab: checks `irsdkEnableMem` and **Fix it** turns memory sharing on.
- Field status bar with **SOF**, **Drivers**, **without livery**, **Files** progress, a progress bar and **TP ready** / **SDK connected**.
- **Session conditions** panel on the Session tab, folded with **Hide** / **Show**.
- **Delete all downloaded paints…** on the General tab.
- **Tags & forbidden…** manager with **Tagged drivers**, **Theme files** and **Forbidden paints**.
- **League decal preview** and **Export PNGs…** in the league library.

### Fixed

- Decals now use the `car_decal_<id>.tga` name iRacing reads, and `decal_` files from earlier versions are renamed once at start-up, so decals show up in iRacing.
- Custom paint extensions, the team helmet slot and car-number matching now use the names iRacing and Trading Paints expect.
- Malformed session info from iRacing is cleaned before it is read, and the raw YAML is kept for support.
- AI rosters with duplicate names or numbers, or names Windows cannot use, are written to the log.
- Files written by league, warning decal and default spec map features are cleaned up with the session's paints.
- A fallback paint without a spec map no longer keeps the previous driver's spec map.
- A damaged or error-page download no longer replaces a good paint.
- Your own car paint is kept when session paints are cleared.
- The member ID is not changed while watching someone else's replay.
- Closing the app during a stuck download still runs the session cleanup.

### Changed

- Session paint downloads ask Trading Paints about the whole field in one request instead of one request per driver; fields larger than 64 drivers use a few requests.
- Paints for cars on track download first, garage cars next, and your own paints last.
- A download that fails on the main Trading Paints asset server is retried once on the alternate server.

## [7.3.6] - 2026-10-14

First published as the experimental pre-release `v7.3.6-experimental.1` on 2026-10-11. The final release adds the fixes listed first under **Fixed**.

### Changed

- `fetch.tradingpaints.gg` is now the first Trading Paints manifest host the app asks, and `dl.tradingpaints.com`, which has been failing its TLS handshake since 7.3.4, is only the backup. Every app start used to wait for that failure first.
- The online fallback settings **Lane mode**, **Manual max lanes**, **Process cars, helmets, and suits together online** and **Give timed-out online fallbacks one final online retry** now work. Each car model gets its own lane (Safe: one at a time, Manual: up to N, Session Total: all), helmets and suits run alongside or after the cars, failed downloads get one more online pick with the retry on, and the local pool covers the rest.
- A favorite random paint is used once per session, by the first driver who needs a fallback on that car, in the local pool, the online fallback and the Session tab's random buttons. It used to go to every driver.
- The mouse wheel scrolls the page instead of changing the number box, drop-down or slider under the pointer, unless that control was clicked first.
- The online fallback wastes fewer Trading Paints requests: a forced favorite no longer throws away the showroom paints already fetched for that car, the showroom page walk never asks for a page after an empty one and remembers a showroom's end for five minutes, a favorite that cannot be downloaded is not forced again for every later driver, and a car Trading Paints does not list re-downloads the car catalog at most every 15 minutes instead of every minute.
- During a Trading Paints outage, a host that keeps failing moves to the back, and a superspeedway track no longer costs 14 requests per driver.
- An existing AI roster spec map is checked at most once a day, and a failed automatic roster sync is retried after 10 minutes.
- Command line: `--temp-dir` is used, `--iracing-documents-dir` is the new name of `--paints-dir`, and the retired `--session-yaml`, `--watch` and `--iracing-sdk` are still accepted but do nothing.

### Fixed

- Fixed an empty paint download replacing the paint in place with an empty file.
- Fixed a web page from a Trading Paints host being read as "no paint" (or "no AI rosters") instead of trying again and moving to the backup host.
- Fixed the window freezing for good when an unlisted car showed up during the first car catalog download, and the catalog download freezing the window while it ran.
- Fixed clearing a session deleting a driver override marked to be kept.
- Fixed a damaged `settings.json` value (wrong type or a number too large) stopping the app from starting.
- Fixed two team driver swaps one poll apart never being handled.
- Fixed one error stopping the window's status refresh, and one missed reply during an update download closing the window.
- Fixed a failed automatic update download blocking automatic installs until the service restarted.

- Fixed a team download from the Teams tab sending every request to the broken backup host as well after the main host had answered, and **Download ALL team paints...** asking the backup again for every batch without paints for the team.
- Fixed closing the app after leaving a session deleting your own car, helmet, and suit even with **Keep my livery locally** on.
- With **Sync my livery from server** off, your own car and team files are no longer deleted by a driver swap in your team or **Force refresh current car/team**, painted over by the team-driver preload fallback, or replaced every 20 seconds by the iRacing UI previews, which now show as paused. With syncing on, a file the previews replace is kept in paint history first.
- AI roster cleanup no longer deletes folders of your own in `Documents\iRacing\airosters`, and an AI roster name from Trading Paints can no longer write outside that folder. **Clone active AI roster** reads only file names from the roster and no longer leaves a half-copied folder that blocks every retry.
- One locked or unwritable file, or a full disk, no longer crashes the background service in a loop that re-downloaded the whole grid. RandomPool copies are written under a temporary name, so a cut-short copy can no longer leave a broken `car.tga` in the pool, and a bad date in the driver overrides or random preferences file no longer fails every pass. Replay-pack restore and capture errors no longer crash the service or delete the live session's paints.
- Closing the app during a pass now cancels it, so the paints it already saved are cleaned up. Closing the console window, logging off or shutting down now stops the console-only service with its cleanup.
- Opening the app while a window was attached to the console-only service could start a second downloader on the same paint folder.
- In online fallback mode, a driver whose own paint is a Custom Number (`car_num_<id>.tga`) no longer gets a random car on top of it.
- A driver who only needs a random helmet or suit no longer uses up a RandomPool car set, and **Block** now works on a helmet or suit that came with a pool set.
- **Rebuild from current files** now puts each car into its own RandomPool bucket instead of the accessories bucket, where no car is ever picked.
- Random paints for the **Super Formula SF23** Honda and Toyota, which Trading Paints lists together but which use different templates, are only used when they are known to be for that car, and the RandomPool no longer files every SF23 paint under the Honda.
- A car override now replaces the whole paint, including the spec map, decal, custom number and `_ss` paint, and the cache of the previous override is deleted.
- In team sessions, a teammate driving your car is no longer taken for you, the team-driver preload no longer uses a superspeedway paint at other tracks, and preloads are found when Trading Paints spells the car folder differently.
- A live race with a replay pack is no longer taken for a saved replay, which left new drivers without paints.
- Fixed in-app updates never starting for a Windows user folder with an accented letter, and paths with `&`, `%`, or parentheses. A failed installer now reopens the old version, and that version is not installed automatically again for a day.
- A pre-release tag can no longer look newer than the final release with the same number, and the release digest is no longer read from a sibling asset such as `Setup.exe.zip`. An update check during an install no longer announces the update again, quitting during an update download no longer starts the installer, and a failed automatic download is offered again.
- Fixed **Reset app settings** and changing the iRacing Documents folder closing the app for good when it is installed in a folder with a space, such as the default `Programs\Nishizumi Paints`.
- Fixed every window close freezing for 5 seconds, a window that lost its console-only service starting its own service with outdated settings, and every settings change sending a GitHub update check.
- **Assign current** now works for a driver's own Trading Paints paint, and it and **Forget** run in the background. The Session tab no longer jumps back to the selected driver while scrolling or stutters while paints arrive.
- AI roster **Rebuild from current files**, **Clone** and **Randomize** no longer freeze the window, `roster.json` is written in one step, the roster and its "(local)" copy no longer swap by themselves, and **Randomize** no longer loses the old roster when a file is locked.
- Opening the app again no longer stops bringing the running window forward after another program connected to its local port, and the tray icon comes back after Explorer restarts.
- A team driver swap seen together with a car joining or leaving now downloads the team's paints again straight away, and **Refresh now** at that moment refreshes every driver.
- Paint history no longer loses entries when several files are saved at once, keeps one copy per save instead of one per retry, and removes the backups it no longer lists.
- A service restart that overlaps a slow stop no longer leaves two copies of the service running.
- A RandomPool trim by the car, helmet, or suit size limits alone now reports what it removed.
- An unreadable `settings.json` is kept as `settings.json.unreadable-<date>` instead of being overwritten with defaults.
- Turning the iRacing UI previews off during a session now removes their files after the session.
- A cancelled download no longer leaves a partial file, and a compressed paint can no longer expand past 256 MiB.
- Showroom links to a paint of a grouped car, such as **Dirt Sprint Cars**, can now be added to the RandomPool.

## [7.3.5] - 2026-10-10

First published as the experimental pre-release `v7.3.5-experimental.1`; the final release is the same code. A copy of 7.3.4 or older running console-only cannot check for updates, so it has to be updated once from the normal window or with the installer.

### Fixed

- Fixed the startup mode selector (normal window or console only) coming back even after choosing a mode with **Remember this choice** ticked. When the app was already running, for example in the tray after starting with Windows, opening it again showed the selector before noticing the running copy, and that running copy then wrote its older settings back over the choice the next time any setting was saved, including settings it saves by itself. The choice is now saved on its own without touching other settings, and a running copy never writes an older startup mode back.
- Opening the app while it is already running now brings the running copy forward straight away instead of showing the startup selector again. Holding `Shift` while opening it still shows the selector.
- Starting with Windows never stops at the startup selector: it uses the saved mode, or the normal window when none is saved.
- `settings.json` is now replaced in one step when it is saved, and a read that happens while another copy of the app is saving is tried again, so a running copy and a new launch can no longer see a half-written file and fall back to default settings.
- After an update installs, the app reopens in the mode it was running in instead of stopping at the startup selector.

### Added

- The console-only (headless) mode now checks for updates on its own, like the window does: shortly after starting and then every 6 hours, following **Check for updates automatically**. A failed check, for example while the network is still coming up after sign-in, is retried after 15 minutes.
- A new version is announced in the console and with a Windows notification. Clicking the notification downloads the installer, verifies its SHA-256 digest, installs it, and starts the console mode again on the new version. With **Install updates automatically** on, the headless service does all of that by itself.
- The headless control server accepts `check_updates` and `install_update`, and its `status` answer reports `update_state`, `update_message`, `latest_release_tag`, and `update_available`.

### Changed

- **Remember this choice** in the startup selector is now ticked by default.
- A window attached to a running headless service leaves updates to that service: installing an update from the window hands it to the service and closes the window, and the window also closes if the service shuts down to install an update, instead of starting a second downloader that would hold the installer up.

## [7.3.4] - 2026-09-26

### Fixed

- Fixed every paint in a Practice session being deleted and downloaded again each time a driver joined. A driver joining while paints were still downloading cancelled the whole pass, removed the paints already saved, and restarted from zero for everyone; on a busy server this could repeat several times in a row. Now a driver joining or leaving never interrupts the running pass: it finishes, and then only the new driver's paints are fetched. The pass is still cancelled when the session itself or its Trading Paints context changes, or when the session ends.
- A fixed paint applied from the Session tab is no longer rejected because a driver joined between opening the menu and applying it.
- Fixed a crash in the legacy showroom helmet and suit sync when it was cancelled while waiting for the Trading Paints request cooldown.
- Fixed **Randomize active AI roster** on the AI tab doing nothing except writing an error, because the feature behind it was missing. It now reads the active AI roster you already synced, gives every driver a random car paint (with its spec map), helmet, and suit from your RandomPool and AI livery folder, and saves the result as a new local roster named `<roster> (random)`. Your favorite and blocked random paints are respected, and paints only repeat once every one for that car has been used. Select the new roster in iRacing and recreate the AI race to see it.
- Clicking **Randomize active AI roster** again replaces the `(random)` roster with new picks, including while that roster is the one selected in iRacing. The original Trading Paints roster is never changed. If the RandomPool has nothing for the roster's cars, the previous `(random)` roster is kept and the log says so; a driver whose car has no RandomPool paint keeps the original roster paint.
- Fixed a team car losing its paint for up to a minute in team races. When a driver swap was detected while another team's post-swap refresh was due, the swapped car's paints were removed but only the other team was downloaded again, so the car stayed on the iRacing default until its own refresh came round. Around a pit window, with many teams swapping, this took close to a minute. A new swap is now always handled first, and the waiting refresh runs right after.
- Fixed three historic iRacing vehicles being left out of the automatic Trading Paints showroom catalog. The live catalog now resolves all 188 currently published template vehicles, including grouped vehicle families whose showroom and template names use different words or abbreviations. Future cars still refresh from the live Trading Paints catalogs automatically; no Nishizumi Paints update or hand-edited car list is required.

### Changed

- When one of the two Trading Paints manifest hosts cannot be reached (for example a TLS handshake failure), the app now goes straight to the other host instead of retrying the broken one for every driver, and tries the working host first for the next 10 minutes. This applies to normal live-session, Team, and Team all-paints manifest lookups. If contextual lookups cannot complete, ordinary driver paints also fall back to Trading Paints' per-member manifest endpoint. The manifest stage of a 55-driver session was spending about 15 seconds on this before the first paint could start downloading.
- The public showroom online fallback is much faster. Showroom list pages are kept for 15 minutes for the whole app instead of for one pass, and the lists a pass needs are fetched in parallel before it starts instead of one at a time. A driver who joins a running session now gets their random car, helmet, and suit in about 1.5 seconds instead of about 13, and a field of 8 drivers needing all three went from about 63 seconds to about 28.
- iRacing texture reloads are now grouped per car for one second instead of 0.2 seconds, so a car whose paint, spec, helmet, and suit arrive a moment apart is reloaded once instead of up to four times. Each reload is a small hitch in the sim.

## [7.3.3] - 2026-08-13

### Fixed

- Fixed options being cut off below the bottom of the window. Every tab now scrolls when its content does not fit, so the settings added in the last releases stay reachable on smaller windows and screens. A scrollbar only appears while a tab really is too big, and the mouse wheel scrolls the tab under the pointer.
- The window now opens at a size that fits the screen instead of always asking for 1440x760, and it can be resized down to 960x560 (was 1220x620), because nothing is lost off-screen anymore.

### Changed

- The Session driver list asks for 12 rows instead of 18. It still grows to fill the tab, so nothing changes on a normal window; it only means the list gives room back before the Session tab starts scrolling.

## [7.3.2] - 2026-08-13

### Added

- Added in-app updates. When a newer release is found, Nishizumi Paints can download the installer itself, verify it, run it silently and reopen on the new version, instead of only pointing you at the GitHub release page.
- Added an **Install updates automatically** preference (off by default) on the General tab. With it off, the update notice now offers *install now*, *open the release page*, or *not now*; with it on, a verified update is installed without asking.
- Added an **Install update** button next to **Check updates**.

### Security

- A downloaded installer is only executed after its SHA-256 matches the digest published with the release, the download URL and every redirect hop stay on GitHub's own release hosts over HTTPS, the asset filename is a plain `.exe`, and the size stays under 400 MB. If any check fails the file is deleted and the release page is opened instead.

### Notes

- Automatic installation requires the packaged Windows `.exe`. Source checkouts and the headless service still only report that an update exists.

## [7.3.1] - 2026-08-12

### Fixed

- Fixed the automatic car catalog loading zero cars after Trading Paints redesigned the car templates page. The page no longer carries the vehicle ID, so the catalog is now rebuilt by combining the template list (which supplies the iRacing paint folder) with the showroom vehicle index (which supplies the vehicle ID and the category). This restores the public showroom fallback, collections, Member ID tools, Team tools, and the car selectors. Normal session downloads were never affected, because those use the paint folder iRacing and Trading Paints give.
- Vehicles are now filed under their real Oval, Road, or Driver category instead of always being labelled Road, so the showroom links the app builds point at the right page.
- The car catalog is now saved to disk and reused when Trading Paints cannot be reached or changes its page layout again, instead of the app starting with no catalog at all.
- Failures to install an iRacing UI preview file are now written to the log with the reason instead of being silently discarded.

## [7.3.0] - 2026-08-11

### Added

- Added an always-on **iRacing UI car previews** system. Your own Trading Paints car, custom number, spec map, decal, helmet, and suit files are kept in the iRacing paint folder at all times, so the 3D car viewer in the iRacing UI (`My Content > Cars`) always renders your livery instead of the default one.
- Added a durable local mirror of your own paints in `%APPDATA%\Nishizumi-Paints\UiPreviewCache`, so the previews are restored instantly after every session cleanup, even with no internet connection.
- Added automatic iRacing customer ID detection for the previews, using the live session, the Trading Paints member ID, the AI roster member ID, a confirmed Trading Paints login, and the ID remembered from previous runs, plus a manual override field.
- Added an "iRacing UI car previews" panel to the General tab and the Easy screen with a live status line, a configurable re-check interval, and a `Sync previews now` button.
- Added a read-only check of the iRacing `app.ini` `hideCarNum` graphics option so the app can explain why a Custom Number paint is not showing in the preview.
- Added the `--no-ui-previews` command line switch and the `sync_ui_previews` headless control command.

### Changed

- Session cleanup no longer removes the paint files that back the iRacing UI previews, and it re-installs them immediately after each cleanup pass.
- Preview files are refreshed from Trading Paints on a timer (30 minutes by default) and only re-downloaded when the manifest URL actually changes.
- Paints removed from your Trading Paints account stop being previewed, and the matching files are cleaned up from the iRacing paint folder.
- Turning the previews off removes only the preview files the app itself installed, leaving hand-made or third-party paints untouched.

### Fixed

- Fixed inconsistent iRacing UI car previews: they no longer depend on having just finished a live session with `Keep my livery locally` enabled.

## [7.2.0] - 2026-06-20

### Added

- Replaced the bundled/user-edited showroom car mapping with automatic car identification from the live Trading Paints template catalog.
- The iRacing SDK now contributes the active car name and directory, while Trading Paints manifests validate directories seen in real sessions.
- Unknown iRacing directories can be learned automatically by matching the SDK car name to the live Trading Paints vehicle catalog.

### Changed

- New cars no longer require a Nishizumi Paints update, seed-file change, JSON edit, or mapping-review dialog.
- Removed the bundled `data/tp_showroom_mapping.seed.json` resource from source and release builds.

## [7.1.3] - 2026-06-07

### Fixed

- Added a visible update notice to the headless controller UI so newer releases are surfaced even when the app is running without the full live interface.

## [7.1.2] - 2026-06-07

### Fixed

- Fixed Team-session driver-swap refreshes so active-driver updates no longer cancel the whole paint pipeline, and confirmed swaps only reapply paints for changed Team targets instead of clearing and redownloading the whole session.

## [7.1.1] - 2026-05-16

### Fixed

- Fixed Trading Paints downloads for cars whose iRacing paint directory is nested, such as `mx5\mx52016`, while preserving path traversal checks.

## [7.1.0] - 2026-05-13

### Stable Release

- Fixed manual Showroom collection downloads to import every downloadable public collection paint into the Local RandomPool instead of discarding public Pro-owned or stamped-number paints with the online-fallback eligibility filter.
- Fixed the Session table `Random` action so Local mode uses the Local RandomPool when Online fallback is disabled.
- Simplified first-run iRacing Documents handling: Quick Start asks for a folder only when automatic detection fails, and General hides manual path controls behind `Customize iRacing Documents folder`.
- Trimmed Quick Start so the normal flow finishes on the iRacing ID for AI collections step, and shortened the selected iRacing ID summary text.
- Fixed Session row camera switching so selecting a driver from the Session table always switches iRacing to the Chase camera for that car.

## [7.0.0] - 2026-05-08

### Stable Release

This release consolidates the 6.5-to-7.0 work into one public release.

- Added Team-session personal paint fallback: when a team car, suit, or helmet is missing, Nishizumi Paints can use the current in-car driver's matching personal item before random fallback.
- Added per-item Team fallback controls for car, suit, and helmet, plus preloading of Team drivers' personal paints so driver swaps can reuse cached files faster.
- Added confirmed Team driver-swap handling with post-swap refresh retries, stale-file cleanup, and clearer Team Event logs.
- Added richer Session diagnostics: compact non-Team layout, Team-only current-driver/swap/refresh columns, and per-item tooltips explaining Team paint, driver paint, random fallback, or iRacing default.
- Added Session actions for random fallback management: Favorite, Block, Restore previous, Forget, Open TP, and Force refresh current car/team.
- Added paint-history snapshots before overwrites and Restore previous for car, helmet, and suit.
- Added random-paint favorites and blocklist support for public showroom and Local RandomPool sources.
- Added auto repair for failed direct Trading Paints downloads: retry, partial-file cleanup, and one final online fallback pass before local fallback.
- Added multi-select in the Session driver table so compatible fixed-paint actions can be applied to all selected drivers.
- Added double-click camera switching from the Session table through the iRacing SDK camera broadcast.
- Tightened the Random tab layout by removing extra explanatory text under Step 2 and Step 3 and moving the showroom and local pool controls higher.
- Changed new or missing configs to protect the local user by default: random paints are not applied to the local user, and random paints in Team events remain disabled unless enabled.
- Removed the stale local AI roster prefill startup path while keeping AI random fallback and local AI roster live-update behavior.
- Fixed Restore previous after random fixed overrides so override memory is cleared, restored history paints return to normal Session status, and only affected cars receive texture reloads.
- Fixed Team driver-personal restores so they register as `driver_paint`, not `override`.
- Fixed Forget so Team targets without a real Team Trading Paints asset can restore the prior driver-personal paint from history.
- Fixed repeated Team-driver preload retries for unavailable personal assets with a short per-session cooldown.
- Prevented duplicate manual random and restore jobs from launching for the same selected driver item.

## [6.5] - 2026-04-29

### Stable Release

- First stable release since 6.0, collecting the showroom source, Team, Member ID, car dropdown, all-paints folder export, and 6.4.2 dropdown UX fixes.
- Confirmed **Recycle downloaded TP car paints into the local random pool** defaults to off for new or missing config values while preserving explicit user opt-ins.

## [6.4.2] - 2026-04-29

### Fixed

- Fixed Showroom car dropdowns so selecting a car closes the menu instead of reopening it.
- Fixed Showroom car dropdowns to show the full car list when browsing and only filter the list while typing.
- Reduced dropdown height and shortened inline suggestions so the Car, Member ID, and Teams car selectors stay readable.
- Moved Member ID and Teams all-paints downloads into a separate **Download everything** area so the one-click full download is clearer.

## [6.4.1] - 2026-04-29

### Changed

- Reworked the Showroom car download tab so users choose a Trading Paints car directly instead of typing a TP car ID or slug.
- Added the same click-to-open searchable car dropdown to Showroom car, Member ID, and Teams downloads.
- Reduced the car field width and added live suggestions below each car selector while typing.
- Manual random car downloads keep using the selected Showroom source pool and randomly fetch from any enabled source.

## [6.4] - 2026-04-29

### Added

- Added **Showroom > Member ID** for downloading a member's car, helmet, and suit paints by Member ID and selected car.
- Added one-click all-paints downloads for Member ID targets, saving all returned cars plus helmet and suit into an organized member folder.
- Added one-click all-paints downloads for Teams, scanning mapped Trading Paints cars in manifest batches and saving found cars plus helmet and suit into an organized team folder.
- Added editable car dropdowns for Member ID and Teams so users can pick a Trading Paints car from the bundled mapping instead of typing IDs or directories.

## [6.3.3] - 2026-04-29

### Changed

- New and migrated default showroom source settings now enable all four sources: **Trending**, **Newest**, **Most favorited**, and **Most raced (ever)**.
- Empty showroom source selections are normalized back to all four sources instead of only **Trending**.

## [6.3.2] - 2026-04-29

### Changed

- Reverted the 6.3.1 interactive **Showroom > Teams** redesign.
- Simplified **Showroom > Teams** so users only type the required Team ID and car value.
- Team downloads now keep the optional manifest context internal instead of showing member ID and car number fields in the Teams box.

## [6.3.0] - 2026-04-29

### Added

- Added Advanced mode controls for choosing which public Trading Paints showroom sources random fallback can use:
  - Trending
  - Newest
  - Most favorited
  - Most raced (ever)
- Multiple selected showroom sources are mixed randomly per fallback attempt.

### Changed

- Random showroom fallback still defaults to **Trending** for existing and new users.
- Public showroom logs now include the source used for each random fallback paint.

## [6.2.0] - 2026-04-25

### Added

- Added a **Teams** mode to the Showroom tab for manual Trading Paints team paint downloads by Team ID and car.
- Added a no-login team manifest fallback that tries session-aware Trading Paints payload variants and reports which route returned matching team assets.
- Team downloads can save directly to the iRacing paint folder or to a one-time custom folder.

### Changed

- Team paint imports now preserve the normal iRacing team filenames: `car_team_{team_id}.tga`, `helmet_team_{team_id}.tga`, and `suit_team_{team_id}.tga`.
- Updated the release metadata, installer reference, and Trading Paints notes for the 6.2.0 workflow.

### Privacy

- Documented that the manual team downloader sends only the entered Team ID and car directory plus minimal synthetic context to Trading Paints manifest endpoints.
- Confirmed the team flow does not require or store Trading Paints login cookies, passwords, or tokens.

## [6.0.0] - 2026-04-18

### Added

- Added a Windows installer with in-place upgrade support for existing installs.
- Added an **Easy mode** that keeps the interface focused on the essential monitoring and random fallback controls.
- Added an interface mode selector to Quick Start so users can choose between **Easy mode** and **Advanced mode** on first launch.
- Added the iRacing member ID prompt to Quick Start for AI workflows.
- Added tray icon behavior with:
  - right-click menu entries for **Open app** and **Exit**
  - double-click restore for the main window
- Added the **Keep running in background on close** control to Easy mode and linked it to the same underlying setting used by Advanced mode.
- Added a **Do not apply random paints to myself** option for Advanced mode.
- Added manual public showroom download tools for:
  - direct TP car ID downloads
  - direct showroom link downloads
  - whole collection downloads

### Changed

- Promoted the browserless/public-showroom architecture to the main 6.0.0 release path.
- Standard online fallback now uses direct public showroom downloads instead of depending on the embedded browser flow.
- **Session Total** no longer applies a hard cap. It now runs uncapped against the current session totals.
- The old protective Session Total cap behavior was moved into the new default **Safe** mode.
- Online fallback defaults were refreshed so cars, helmets, and suits are processed together by default.
- Legacy settings migration now enables the restored online-together fallback behavior automatically for older configs.
- **Random helmets** and **Random suits** default to enabled.
- **Recycle downloaded TP paints into the local random pool** now defaults to disabled.
- Advanced mode now labels autostart as **Start with Windows**.
- Public showroom copy and labels were simplified across the Random and Showroom flows.
- The local random pool panel was moved to the Random tab where it sits next to the public showroom tools.
- The app’s no-browser release script is now `Nishizumi_Paintsv6_nobrowser.py`.

### Fixed

- Fixed repeated startup delays between random online fallback downloads.
- Fixed random session actions so a newly selected random paint triggers an iRacing texture reload immediately.
- Fixed several cases where the Session tab could keep stale state across session changes.
- Fixed stale cleanup/log noise when a session briefly disappeared during transitions.
- Fixed fallback sourcing so public showroom helmets and suits are used properly online.
- Fixed public showroom fallback so spec maps are downloaded by default when available.
- Fixed **Open TP** links for fallback helmets and suits.
- Fixed **Forget** behavior:
  - when removing an override, the app can restore the driver’s original Trading Paints asset when one exists
  - when removing a remembered fallback, it simply stops persisting that choice for later
- Fixed the showroom mapping seed for **BMW M2 CSR**.
- Fixed the installer/app autostart interaction so installer defaults do not get silently re-enabled on first run.
- Fixed the embedded-browser UI regression that referenced `tk.Text` without the local tkinter alias.

### Performance

- Removed the artificial pacing between online fallback downloads.
- Restored the high-parallelism **Session Total** mode for users who want maximum throughput.
- Kept **Safe** as the default recommended mode for more controlled concurrency.

### UX

- Simplified the public showroom messaging in Random step 3.
- Reduced unnecessary spacing in the Random tab showroom area.
- Reduced the slug field width in the Showroom tools.
- Improved the showroom mapping review wording so the vehicle matching prompt is easier to understand.
- Delayed the review prompt for first-time users until after Quick Start completes.
- Surfaced the core random fallback controls in Easy mode so basic users can still configure real-driver and AI fallback behavior quickly.

### Packaging

- Updated the no-browser build and installer scripts to target the 6.0.0 script name.
- Refreshed the installer defaults so **Start Nishizumi Paints when I sign in** is checked by default.

### Documentation

- Reworked the repository for a release-first layout.
- Replaced the large all-in-one README with a shorter installation-focused landing page.
- Added a full wiki/manual structure in English for the app’s tabs, workflows, and maintenance.
- Added repository security and automation documentation files.

## [5.0.0] - 2026-04-14

### Added

- Added per-driver fixed paint controls in the **Session** tab for **Car**, **Helmet**, and **Suit**.
- Added **Open TP**, **Assign link...**, **Assign current**, **Random**, and **Forget** actions for the selected session driver.
- Added **Assign current** so a user can keep the paint already visible on a driver, including a random online fallback paint that turned out to be worth keeping.
- Added Trading Paints **collection pool** support in the Online section.
- Added collection ID/URL management with **Add**, **Remove selected**, **Clear list**, **Collections**, **Cache**, and **Clean cache...** actions.
- Added collection cache cleanup by collection ID/URL, with a guarded all-cache cleanup path when the prompt is left blank.
- Added full showroom URL tracking for openable fallback, collection, and override paints.
- Added on-the-fly Session tab action updates as each driver's car, helmet, or suit becomes available.
- Added showroom mapping tools in the **Logs** tab: scan, review pending cars, open editable JSON, reset user mapping, open mapping folder, and open bundled seed.
- Added automatic TP showroom mapping startup scans to detect missing, mapped, and car mappings the app cannot use.
- Added same-session roster refresh handling that fetches only newly joined targets instead of reprocessing the whole session.

### Changed

- Online fallback now uses the built-in protected fast path automatically.
- Older user-facing Trading Paints speed-mode choices were removed from the setup flow and cannot be re-enabled by stale config values.
- Showroom total-page detection is now always enabled for online fallback.
- Public showroom fallback now uses the real detected page count as its random-page universe.
- **Open TP** now opens full Trading Paints showroom URLs with slugs, avoiding short `/showroom/view/{id}` links that can 404.
- **Open TP** stays disabled for real downloaded paints that only have a driver/profile context instead of a useful showroom paint URL.
- Collection fallback now runs before the normal public showroom when collection IDs are configured.
- If configured collections cannot cover a target, the normal public showroom can cover it when the collection fallback checkbox is enabled.
- Collection sources are no longer reused in the same session once they have already been assigned.
- Collection source usage is remembered across same-session roster updates, preventing repeats when new drivers join later.
- Session rows keep separate status for car, suit, and helmet instead of hiding everything behind one broad state.
- Fixed driver paints now remain marked as **override** instead of being downgraded to **downloaded** after normal session downloads finish.

### Fixed

- Fixed fixed-paint assignments losing their override status after the session download/save pass completed.
- Fixed **Open TP** not being clickable for valid random, fallback, collection, or assigned paints.
- Fixed random/collection Trading Paints links opening in a form that could return 404.
- Fixed collection fallback repeating the same few compatible paints in one session.
- Fixed collection fallback repeating paints again after a same-session roster update.
- Fixed collection exhaustion behavior so the app can continue to normal online fallback instead of recycling already-used collection sources.
- Fixed stale collection cache entries remaining configured after collection IDs are removed.
