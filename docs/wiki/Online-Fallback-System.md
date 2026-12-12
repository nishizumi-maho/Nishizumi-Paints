# Online Fallback System

The online fallback system is the part of Nishizumi Paints that fills missing liveries from public Trading Paints showroom data when a driver does not already have a usable normal Trading Paints paint.

## Main design

The current release is centered on a public no-browser path:

- no embedded browser is required for the normal fallback flow
- no Trading Paints login is required for the normal public path
- public cars, helmets, and suits are all supported

The app still contains legacy authenticated showroom logic, but the public direct-download path is the primary architecture now.

## Decision order

At a high level, the app tries to resolve a driver like this:

1. normal Trading Paints manifest result if one exists, and fixed or kept paints from the Session tab
2. in a Career Mode race only: the career collections for career AI drivers, when the Career Mode AI choice is **My collections first, random paints for the rest** or **Only my collections** (Online and Local)
3. the general collection pool when collection IDs are configured (Online only; never for career AI)
4. public online fallback if enabled and the driver is eligible
5. local RandomPool fallback if the online path cannot provide a usable result

With Local selected in Random Step 2, steps 3 and 4 are skipped and step 5 is the random source.

Career AI drivers get steps 4 and 5 only with **Random paints only** or **My collections first, random paints for the rest**. With **Only my collections**, the drivers the career collections can't cover keep iRacing's default paint. See [Career Mode AI](Career-Mode-AI).

That is why the Random tab, General tab, and Showroom tab all affect the final outcome even though the live work happens automatically.

## Collection pool behavior

When collection IDs are configured and Random Step 2 is Online, the app tries those curated paints before the normal public showroom. The Random tab asks **When the collections can't cover a driver:**

- **Give a random paint (public showroom, then your local pool)**: the collection pool is a preferred first pass, and the public showroom and then the local pool cover any target the curated pool misses.
- **Reuse a collection paint**: collections only. When the unused collection paints run out, the least-used ones are reused within the same session. Drivers whose car model the collections lack keep their current paint.
- **Keep their current paint**: collections only. Each collection paint is used once, and drivers the collections can't cover keep their current paint.

Collection paints are reused only with **Reuse a collection paint**. Turning off random paints from the showroom does not reuse them by itself.

A general pool set to collections only does not stop random paints for career AI. Their own Career Mode AI choice decides.

The log has one line per collection with its paint count, and one summary line each for cars, helmets and suits, with the reason for any drivers left over. When a collection paint fails to download, the app tries up to two other paints from the collections.

## Public showroom cars

For cars, the online fallback needs a mapping from the iRacing directory to the Trading Paints showroom vehicle. Once that exists, the app:

1. loads one or more showroom JSON pages
2. filters out unusable candidates
3. chooses a candidate while trying to avoid duplicates
4. downloads the public compressed car asset
5. also attempts the public spec map by default
6. saves the result
7. triggers iRacing texture reload

## Public showroom helmets and suits

Accessories use fixed Trading Paints driver categories:

- `Driver / 118 / Helmets`
- `Driver / 119 / Suits`

That means the app does not need a per-car mapping just to find public helmet and suit pools.

## Showroom list cache

Each Trading Paints showroom list page (`showroom.php`) takes a few seconds to answer, and every fallback pick needs one for its pool and source (Trending, Newest, Most favorited, Most raced).

- When a fallback pass starts, the app works out which pools the pass needs (each car model that is missing paints, plus helmets and suits) and fetches the first page of each pool for every enabled source in parallel. The log line `Trading Paints public showroom lists ready: N list(s) for M pool(s) in X s` marks the end of that step.
- Fetched pages are kept for 15 minutes for the whole app, not only for one pass. A driver who joins a running session is covered from pages already in memory, so their fallback usually takes about a second instead of one showroom request per item.
- Empty or failed answers are never cached, and the usual duplicate and recent-history rules still apply on top of the cached pages. When the cached pages run out of unused paints, the app samples another page as before.

## Lane modes

The lane settings in the General tab control how many car models (car directories) are processed online at the same time. Inside one lane the drivers of that car are handled one after the other, so two drivers sharing a target are never filled twice.

### Safe

Safe mode runs one car lane at a time. It is slower, but it sends the fewest requests to Trading Paints at once.

### Manual

Manual mode runs up to the user-selected lane count.

### Session Total

Session Total runs one lane per car model with no extra cap. It is the fastest mode.

The log line `Trading Paints public showroom fallback: N car group(s) in M lane(s)` shows what a pass used.

## Process cars, helmets, and suits together

When the advanced `process all together` option is enabled, the helmet stage and the suit stage run at the same time as the car lanes.

When it is disabled, the order becomes:

1. cars
2. helmets
3. suits

## Retry policy

Each car, helmet, or suit gets up to four online picks: when a picked paint cannot be downloaded, another one is picked. With the final retry option on, a paint that still failed to download gets one more online pick after every lane has finished. A pool with nothing left to pick is not retried. Only what is still missing after that comes from the local RandomPool.

## Spec maps

Public online car fallback now attempts the spec map by default. If the showroom MIP URL is available, the app downloads it without needing a separate manual step.

## Repetition control

The app tries to avoid reusing the same public scheme repeatedly by tracking:

- already-used sources in the current pass
- recent schemes by directory
- already-assigned fallback choices

The goal is to reduce visible repetition within the same session and across consecutive random requests.

## Favorites and blocked sources

From the Session tab, a random fallback source can be marked as a favorite or blocked.

- a favorite is used once per session: the first driver who needs a random paint of that type (and, for cars, that car) gets it, and every later driver in the session gets another paint
- blocked sources are skipped by both public showroom fallback and Local RandomPool fallback
- car preferences are scoped to the car directory
- helmet and suit preferences are scoped by item type

These preferences are local runtime data and are not required for normal installation.

## Paint history and repair

Before a manual random or fixed override replaces a paint file, the app stores a local history snapshot. `Restore previous` copies that snapshot back and reloads only affected cars.

If a direct Trading Paints download fails, the app retries normally, cleans partial files when needed, and can attempt one final online fallback pass before using the local pool.

## Unavailable public assets

The app treats `401`, `403`, and `404` as unavailable public assets and logs that explicitly. That is why a showroom page can look valid while an actual direct asset URL is still skipped.

## Relationship to the RandomPool

If online fallback is enabled but the public path fails or runs out of usable options, the app can fall back to the local RandomPool immediately afterward.

That is why a driver may still receive a usable fallback paint even when the public showroom stage logged a skip or timeout.
