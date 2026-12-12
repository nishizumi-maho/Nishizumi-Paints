# Session and Download Pipeline

This page describes the main runtime pipeline from session detection to applied paints.

## 1. Startup and monitoring

The app starts the monitor service, acquires the single-instance lock, and begins watching the iRacing SDK.

At this point it can also:

- update the tray state
- check for updates
- trigger AI roster sync
- refresh the live Trading Paints car identity catalog

## 2. Session detection

When the SDK exposes a usable session, the app builds an internal `Session` object containing:

- session ID
- local user and team identity
- users and AI entries
- series and league context
- car directories
- car display names and iRacing car IDs
- superspeedway state

## 3. Manifest stage

For each session user, the app attempts to resolve normal Trading Paints assets through:

1. session-aware manifest lookup when possible
2. single-user manifest fallback when needed

This stage decides which normal TP files already exist for the session before fallback even starts.

Every Trading Paints manifest lookup shares the same two-host failover pool: regular live-session drivers, Team paint lookups, and Team all-paints scans. `fetch.tradingpaints.gg` is the primary host and `dl.tradingpaints.com` the backup (the backup has been failing its TLS handshake since 7.3.4, so from 7.3.6 it is no longer asked first). When one host cannot be reached at all (TLS handshake failure, DNS, refused connection, or connect timeout), the app moves straight to the other host instead of spending its retries, and tries the working host first for the next 10 minutes. HTTP errors and slow answers still get the normal retries.

Manifest directories are recorded as runtime validation. Their `<carid>` fields are paint asset IDs and are not used as vehicle MIDs.

For Team sessions, team assets are preferred per item. If the team has no car, helmet, or suit for the active car, the matching General-tab option can retarget the current in-car driver's personal asset for that same item to the team file path.

The app also starts an experimental preload pass for Team sessions. It caches personal car, suit, and helmet files for team drivers exposed by the iRacing session data, then reuses that cache before making a fresh fallback download.

The session fingerprint includes the active driver's iRacing ID. In Team sessions, a driver swap in the same team car is first treated as a candidate, then confirmed on a follow-up read before the app clears and reapplies that team's files. Confirmed swaps also schedule short refresh retries at 5, 12, and 20 seconds so late Trading Paints or iRacing updates can still be picked up. When that happens, the log records the old and new driver and the Session tab updates the last-swap column.

### Drivers joining or leaving

A driver joining or leaving does not restart the pipeline. If the roster changes while a pass is running, the pass finishes for the drivers it started with, and the next pass fetches only the drivers that joined (`Session roster changed inside the same session ...: +N target(s)`). Paints already applied stay in place.

The running pass is cancelled only when the session itself changes (a new session or subsession ID) or when its Trading Paints context changes (team racing, time of day, series, league, custom numbers, track, superspeedway), or when the session ends.

## 4. Download stage

Resolved download items are queued and fetched using the configured worker mode.

This includes:

- car
- car spec
- car decal
- helmet
- suit

The download stage writes into temp files first.

## 5. Save stage

After download, the app:

- extracts bz2 payloads when needed
- saves files into the correct iRacing paths
- applies team naming when relevant
- writes superspeedway variants when required

## 6. Texture reload

Once files are in place, the app uses the iRacing SDK texture reload path, one car at a time. Reloads are debounced per car for one second, so a car whose paint, spec, helmet, and suit land a moment apart is reloaded once instead of once per file. Reloads can also be delayed if the SDK says reload is not currently safe.

From 7.5.1, during a session pass the reloads are grouped per car: a car reloads once it has its car paint, helmet and suit, after the usual settle time, or 8 seconds after its first file if one of them never comes. A spec map or decal alone does not complete the group. Files that arrive after the car's reload start a new group. The per-car reload lines are debug logging; one line per pass sums them up: `Texture reloads this pass: N car(s), M reload(s).`

## 7. Fallback resolution

Only after the normal TP stage is known does the app decide which drivers still need fallback.

Fallback can then come from:

- public showroom online fallback
- local RandomPool
- collection-backed local cache

## 8. Session-row updates

As saves and fallback actions happen, the app updates:

- row asset state
- overall row status
- per-item source, such as Team paint, Driver paint, Random, or iRacing default
- current driver
- last detected team driver swap
- last refresh time
- per-item hover reasons explaining the chosen source
- Trading Paints source metadata
- monitor counters and summaries

This is what keeps the Session tab and Logs tab synchronized with the actual pipeline.

## 9. Cleanup and archival

At session end, the app can:

- remove temporary session files
- optionally recycle live-session paints into the RandomPool
- preserve the local user’s livery when configured
- clear session-only state so the next session starts cleanly
- remove old Team-driver preload cache files

## 10. Why the pipeline matters

Most user-visible bugs map to one of these stages. That is why the documentation and logs are organized around:

- manifest
- download
- save
- reload
- fallback
- cleanup
