# General Tab

The General tab is the advanced-mode control panel for app-wide behavior. It does not hold the RandomPool panel anymore; that moved to the Random tab so fallback configuration is grouped together.

## Main areas

- interface mode
- startup and background behavior
- cleanup and self-protection options
- iRacing UI car previews
- general download worker mode
- online fallback lane behavior
- automatic iRacing Documents detection with optional custom folder override

## Interface mode

This section lets the user switch between:

- Easy mode
- Advanced mode

Changing modes does not reset configuration. It only changes what the UI exposes.

**Run Quick Start again…** opens the [Quick Start Wizard](Quick-Start-Wizard) again. The Easy mode box has the same button.

## Startup and background

The main startup controls are:

- `Start with Windows`
- `Start minimized`
- `Keep running in background on close`
- `Auto refresh paints`
- `Check for updates automatically`
- `Install updates automatically`

Easy mode also exposes the essential startup/background controls directly, with the same labels, and the same underlying config values are shared with this tab.

## Updates and What's new

With **Check for updates automatically** on, the app looks for a new release on GitHub. When it finds one, the update prompt shows:

- your version and the new version
- **What's new:** with up to six short points from the **Highlights** of the new release notes
- the question whether to install now, open the release page, or wait

With **Install updates automatically** on, the app installs a verified update without asking.

After an update, the first time the main window is shown on the new version, a small **What's new in Nishizumi Paints <version>** window lists the main changes of every version since the one you had, newest first. If the app started minimized or with Windows, the window waits until you open the main window. It has:

- **Open Career settings**: shown when 7.5.1 is in the list; goes to the Career Mode AI section (the Random tab, or the Easy page in Easy mode)
- **Full release notes**: opens the release page on GitHub
- **OK**

The window opens once per version. A fresh install does not show it. Settings from 7.5.0 or older count as 7.5.0, so people who update from them see the 7.5.1 list.

The **What's new** button in **Actions** opens the window for the current version at any time.

The What's new window belongs to the app window; the headless service never shows it. See [Background and Headless Modes](Background-and-Headless-Modes) for how it updates.

### For maintainers: the Highlights section

The update prompt reads the highlights from the GitHub release body, which is `docs/release-notes/<version>.md`. Every release note must contain a `## Highlights` section, after the release title:

- 4 to 6 bullets, each starting with `- `
- plain English, at most about 110 characters each; longer bullets are cut
- no nested bullets; links and bold text are shown as plain text
- the next heading ends the section

The app takes the bullets under the first heading named `Highlights` or `What's new`. Without one, it takes the first bullet list in the notes, which may not be what you want. The What's new window after an update uses its own short list in the app (`WHATS_NEW` in `Nishizumi_Paintsv6_nobrowser.py`), so add an entry there for every release too. See [Build and Release](Build-and-Release).

## Session protection and self behavior

This area controls how the app treats the local user and live-session paint cleanup. Depending on the current build, it can include settings such as:

- **Keep my own paint locally**
- **Update my own paints**
- **Delete live session paints when the session ends**
- **Clear old driver paints before fetching**
- do not apply random paints in team events
- do not apply random paints to myself
- use driver personal car when team car is missing
- use driver personal suit when team suit is missing
- use driver personal helmet when team helmet is missing
- preload team drivers' personal paints

The self-protection options are important when the user wants fallback for everybody else but never wants the app to replace their own visible car with a random result.

The team-driver options are enabled by default. In Team sessions, the app tries the team's car, helmet, and suit first. If one item is missing for the team, the matching per-item option allows the app to use the personal paint for the driver currently in the car. When the active driver changes, the app refreshes the team target for the new driver. If neither the team nor that driver has the item, the normal random fallback rules apply; if random paints in team events are disabled, iRacing keeps its default item.

The preload option is also enabled by default. When a Team session is detected, the app caches personal paints for team drivers exposed by the iRacing session data. That cache can be applied immediately if one of those drivers later becomes the active driver in the team car.

In 7.0, Team driver swaps are treated conservatively: the app confirms a detected active-driver change before clearing and reapplying files, then schedules short follow-up refreshes so late iRacing or Trading Paints data can still be applied.

## iRacing UI car previews

This panel keeps your own Trading Paints assets in the iRacing paint folder at all times, so the 3D car viewer in the iRacing UI (`My Content > Cars`) always renders your livery instead of the default one.

It exposes:

- `Always show my paints in the iRacing UI car previews`, on by default
- `Re-check Trading Paints every N minutes`, default 30
- an optional `iRacing customer ID` override, empty means automatic detection
- `Sync previews now`
- a live status line with the car count, the resolved customer ID, and the last check time

The Easy screen shows a compact version of the same panel.

Session cleanup can no longer delete these files, and they are re-installed immediately after each cleanup pass. See [iRacing UI Car Previews](iRacing-UI-Car-Previews) for the full behavior, the customer ID resolution order, and troubleshooting.

## Download worker mode

This section controls the main manifest, download, and save worker counts for the session pipeline.

### Safe

Safe mode is the default recommended option. It uses adaptive workers with protective caps chosen by the app.

### Manual

Manual mode exposes fixed manifest, download, and save worker counts from `1` to `100`.

### Session Total

Session Total is the fastest aggressive mode. It removes the protective session cap and uses the current session size to drive worker parallelism as far as the runtime pipeline allows.

Use it when absolute throughput matters more than caution.

## Online fallback lanes

This section is separate from the main worker mode. It controls how many car models the online fallback works on at the same time. A lane is one car model (car directory): the drivers of that car are handled one after the other inside it.

### Safe

One car model at a time.

### Manual

Up to the configured number of car models at once.

### Session Total

Every car model in the session at once. This is the fastest lane mode. In a single-make race there is only one car model, so every mode behaves the same.

## Online accessory behavior

The section also holds two online-fallback toggles:

- **Process cars, helmets, and suits together online**: helmets and suits are fetched while the car lanes run, instead of after them.
- **Give a timed-out online random paint one more online try before using the local pool**: a car, helmet, or suit whose download failed gets one more online try after the lanes finish. Only what is still missing after that comes from the local pool.

Before 7.3.6 these four settings were saved but not used: the online fallback handled one driver at a time.

Those settings work together with the Random tab. The Random tab decides who is eligible for fallback; the General tab decides how aggressively the online engine runs.

## Advanced folder settings

The app detects the iRacing Documents folder automatically. Most users do not need to choose a path manually.

Enable `Customize iRacing Documents folder` only when automatic detection points at the wrong folder or cannot find the folder. Manual selection affects:

- live-session paint output
- AI roster syncing
- replay-pack features
- any local file operations that depend on the standard iRacing folder layout