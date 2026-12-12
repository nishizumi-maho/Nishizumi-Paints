# Session Tab

The Session tab is the live monitor view. It is where the active session becomes concrete: drivers appear, assets are tracked, overrides can be applied, and fallback decisions can be inspected per target.

## What it shows

- the current session identity
- detected users and AI entries
- car, helmet, and suit state per row
- whether a paint came from Trading Paints, your collections, a random paint, a kept career paint, or a fixed paint
- in Team sessions, the current driver, last confirmed driver swap, and last refresh time
- row-level actions such as randomize, fix, forget, or open the Trading Paints source

Outside Team sessions the table hides the Team-only swap column and labels the driver column as `Driver`. When a Team target is detected, the table expands to show `Current driver`, `Last swap`, and `Last refresh`.

Hover the `Car`, `Suit`, or `Helmet` cells to see the reason for that source, for example Team paint, current-driver personal paint, a collection paint, a random paint, a kept career paint, or iRacing default.

In a Career Mode race, the session summary says **Career Mode** and each career AI driver has **[Career AI]** after their name.

## Status colours

Each car, helmet and suit cell shows where its paint came from. The row takes the colour of its most important status. A colour legend under the driver list, shown in two rows, explains the colours.

| Status | Colour | Meaning |
| --- | --- | --- |
| ✓ Downloaded, ✓ Team paint, ↳ Driver paint | green | The driver's or team's own Trading Paints paint. In a Team session, Driver paint can also be the current driver's personal paint used for a missing team item. The legend calls these **Trading Paints**. |
| ◆ Fixed | raspberry | A paint you set for this driver on the Session tab. It is used every time until you use **Forget**. Called **Override** before 7.5.1. |
| ★ Kept · collection | brown | A Career Mode paint kept from an earlier race of this career, first picked from a collection. |
| ★ Kept · random | brown | A Career Mode paint kept from an earlier race of this career, first picked as a random paint. The legend shows both Kept statuses as **Kept (career)**. |
| ▣ Collection | teal | A paint from your collections (the general Collection pool or the career collections) in this race. |
| ↺ Random online | purple | A random paint from the Trading Paints public showroom. |
| ↺ Random local | amber | A random paint from your local pool. |
| ▶ Replay pack | slate | Restored from a replay pack. |
| ↓ Downloading | blue | Being downloaded or saved now. |
| … Queued | grey | Waiting to be processed. |
| ✕ Missing | red | No paint applied yet. |
| ○ iRacing default | grey | iRacing's default paint. The legend calls this **iRacing's default paint**. |

The status line above the table counts each status, and **Files** counts every finished status, including Collection, Kept and Fixed.

A paint shows as **Fixed** or **Kept** only while it is still the paint of the driver now in that slot. An old file on a reused AI ID, for example a career paint in an ordinary AI race, no longer shows as Fixed.

In the race where a career paint is first picked, the cell shows where it came from (**Collection**, **Random online** or **Random local**). From the next race of that career on, it shows **Kept**.

## Session refresh behavior

The app rebuilds this view as the iRacing SDK changes. The tab is intended to follow session transitions correctly instead of staying stuck on the previous session state.

That matters because the Session tab is also the user-facing explanation of what the download pipeline decided for each driver.

In Team sessions, driver swaps are confirmed before the app clears and reapplies team files. After a confirmed swap, the app also retries the same team target briefly so late Trading Paints or iRacing updates can still be picked up without restarting the app.

## Main actions

### Selecting drivers

The Session table supports normal single selection and multi-selection.

- click a row to select one driver
- `Ctrl+click` toggles individual drivers
- `Shift+click` selects a range

When multiple drivers are selected, compatible actions apply to every selected row that can use that action. Rows that are not compatible with the selected action are skipped.

### Camera switch

Double-click a Session row to ask iRacing to switch the in-game camera to that driver's car. The app uses the iRacing SDK camera broadcast and selects the Chase camera for the target car.

### Driver fixed paints

You can force a specific paint, helmet, or suit for a single driver. That fixed paint is remembered and beats random paints until it is cleared. It shows as **Fixed** in the table.

The **Driver fixed paints** block has the same buttons for the car, the helmet and the suit, and the **Assign file...** buttons line up in all three:

- **Assign link...** uses a Trading Paints showroom paint.
- **Assign file...** uses a `.tga` file from your computer. If a spec map sits next to it as `car_spec_<name>.mip` or `<name>_spec.mip`, it is used too.
- **Assign current** keeps the paint the driver has now, and shows it as **Fixed**.

For Career Mode AI drivers, a fixed paint is stored by driver name and car (the `career:<name>` scope), so it comes back in every later race of that career and never shows up in an ordinary AI race. See [Career Mode AI](Career-Mode-AI).

Easy mode hides this tab. Switch to Advanced mode to use these buttons.

### Random

You can ask the app to fetch a new random result for one driver. The current build is expected to:

- honor the Random tab source mode, using the Local RandomPool when Local mode is selected
- download the new result
- save it into the correct iRacing target path
- trigger texture reload for that car
- update the row metadata so `Open TP` points at the new source

### Favorite and Block

When the selected row is using a random fallback source, the Session tab can mark that source as a favorite or block it.

Favorites are preferred in later random fallback passes. Blocked sources are excluded from later public showroom and Local RandomPool choices.

With multiple rows selected, Favorite and Block apply to each selected row that currently has a compatible random fallback source.

Favorite and Block also work on **Kept · random** career paints, because they were random picks.

### Restore previous

Before the app overwrites a paint file, it stores a local history snapshot. `Restore previous` copies the latest snapshot back for the selected row and item type, clears any fixed override for that item, registers the restored source in the current session, and triggers texture reload only for affected cars.

Restored random override history is registered as normal paint history instead of staying marked as an override in the Session table.

### Forget

Forget is now meant to behave like this:

- if the driver had a fixed paint but also has a real Trading Paints paint, the app returns the driver to that real Trading Paints paint and reapplies it
- if the driver was only using a random or collection paint, the app simply stops remembering that paint for future use
- for a **Kept** career paint, the driver gets a new paint in the next race of the career
- after Forget, the cell shows the paint as what it is, for example **Collection** or **Random local**, instead of Downloaded

### Open TP

When the row has a known Trading Paints source, `Open TP` should open the correct showroom or profile page. This includes fallback helmets and suits as well as cars.

## Typical reasons to use this tab

- verify whether a driver got a real Trading Paints paint or a fallback
- force a manual paint for a rival, teammate, or AI entry
- regenerate one driver without touching the whole session
- regenerate or restore several selected drivers in one action
- switch the iRacing camera to a row by double-clicking it
- inspect which assets were missing
- confirm that texture reload happened after a manual change

## Relationship to other tabs

- the General tab sets the worker and lane behavior
- the Random tab sets who is eligible for fallback
- the Showroom tab seeds manual pools
- the Logs tab explains why a row ended up in its final state
