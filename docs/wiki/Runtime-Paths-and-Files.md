# Runtime Paths and Files

This page documents where the app stores its runtime data and how that differs from repository files and installed binaries.

## Repository-side bundled files

The repository now keeps bundled resources in dedicated folders:

- `assets/icons/`
- `docs/wiki/`
- `archive/`
- `scripts/`

These are source-controlled files.

## Installed application files

The Windows installer places the app under:

- `%LocalAppData%\Programs\Nishizumi Paints`

That folder is for the executable and bundled runtime files, not for user-generated data.

## Main config path

The app stores the main config at:

- `%APPDATA%\NishizumiPaints\settings.json`

That file contains the saved `AppConfig` state, including UI mode, startup settings, fallback choices, worker preferences, and path overrides.

## Automatic car identity

Car identity is loaded from the live Trading Paints template catalog and cached in memory. There is no bundled showroom seed and no AppData mapping JSON.

## Additional AppData files

Examples of other runtime files include:

- `%APPDATA%\NishizumiPaints\.nishizumi_tp_recent_schemes.json`
- `%APPDATA%\NishizumiPaints\.nishizumi_driver_paint_overrides.json`
- `%APPDATA%\NishizumiPaints\.nishizumi_random_paint_preferences.json`
- `%APPDATA%\NishizumiPaints\.nishizumi_tp_login_status.json`
- `%APPDATA%\NishizumiPaints\.nishizumi_ui_preview_state.json`

These are state files, not repository assets.

### Driver fixed and kept paints

`.nishizumi_driver_paint_overrides.json` lists the fixed paints set on the Session tab and the paints kept for Career Mode AI drivers.

- An entry for a real driver or an ordinary AI driver is keyed by user ID.
- An entry for a Career Mode AI driver has the scope `career:<name>`, so it is stored by driver name and car instead of by ID. Ordinary AI races use the same 9700+ IDs, so a career paint never shows up in them.
- The entry's `source` tells how the paint was set: `career_random` or `career_collection` for a paint kept automatically, other values for a paint you set on the Session tab. The Session tab shows the first two as **Kept** and the others as **Fixed**.

The paint files themselves are cached in `%APPDATA%\Nishizumi-Paints\DriverOverrides`, so a fixed or kept paint can be copied back to the iRacing paint folder in every later session:

- `DriverOverrides\<kind>\<user id>\<car folder or driver>\<scheme>\` for real drivers and ordinary AI
- `DriverOverrides\<kind>\career_<name>\<car folder or driver>\<scheme>\` for Career Mode AI drivers

`<kind>` is `car`, `helmet` or `suit`. A car folder holds `car.tga`, plus `car_spec.mip` and `decal.tga` when the paint has them. A helmet or suit folder holds `helmet.tga` or `suit.tga`.

### Career AI cleanup marker

- `%APPDATA%\Nishizumi-Paints\career-ai-leftovers-cleaned.marker`

7.5.1 removes the career AI files that 7.5.0 left in the iRacing paint folder, once per paint folder. It deletes only files for AI IDs 9700–9999 with exactly the same bytes as a cached career paint in `DriverOverrides`. The marker is a small JSON file that lists the paint folders already done. Delete it to run the cleanup again on the next start.

### Log file

The log file is `%APPDATA%\Nishizumi-Paints\logs\nishizumi-paints.log`. Set the environment variable `NISHIZUMI_PAINTS_LOG_DIR` to a folder path to write the log there instead. The unit tests use it to keep their logs out of your real log.

## iRacing UI preview mirror

The always-on iRacing UI car previews keep a durable copy of your own Trading Paints assets in:

- `%APPDATA%\Nishizumi-Paints\UiPreviewCache\<iRacing customer id>`

The layout inside that folder mirrors the iRacing paint folder, so `ferrari296gt3\car_<customer id>.tga` in the mirror maps to the same relative path under `{Documents}\iRacing\paint`. Mirrors for customer IDs that are no longer in use are pruned automatically.

The matching index, including the resolved customer ID and the installed-file signatures, lives in `%APPDATA%\NishizumiPaints\.nishizumi_ui_preview_state.json`.

## Random and collection caches

Local fallback content uses different folders:

- `%APPDATA%\Nishizumi-Paints\RandomPool`
- `%APPDATA%\Nishizumi-Paints\CollectionPool`
- `%APPDATA%\Nishizumi-Paints\AiLiveries`
- `%APPDATA%\Nishizumi-Paints\DriverOverrides`
- `%APPDATA%\Nishizumi-Paints\PaintHistory`

`CollectionPool` is shared by the general Collection pool and the career collections. Removing a collection from one list deletes its cached paints only when the other list does not use it either. `PaintHistory` keeps no copy when a new file has the same bytes as the old one.

Notice that some runtime folders use `Nishizumi-Paints` while the settings path uses `NishizumiPaints`. That is part of the current historical path layout preserved by the app.

## iRacing-side output

The app writes active live-session files into the iRacing Documents tree, especially:

- `{Documents}\iRacing\paint`
- `{Documents}\iRacing\airosters`

These are the files iRacing actually consumes.

## Temp folders

The app also uses temporary folders for:

- session downloads
- showroom staging
- collection staging
- replay-pack work

Those are not intended to be committed or packaged.
