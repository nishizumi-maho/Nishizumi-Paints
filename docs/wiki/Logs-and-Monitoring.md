# Logs and Monitoring

The Logs tab is the runtime explanation panel. If the Session tab tells you what happened to a driver, the Logs tab tells you why.

## What it shows

- the rolling activity log
- session start and session end summaries
- manifest, download, and save progress
- online fallback lane behavior
- public showroom fetch details
- RandomPool archival decisions
- AI roster sync results
- update-check results

## Why the log matters

The app has several stages that can all succeed or fail for different reasons:

- manifest resolution
- direct downloads
- save and extraction
- texture reload
- public fallback
- local fallback
- cleanup and recycling

The log is the fastest place to see which stage actually failed.

## Throughput monitoring

The app also keeps transfer statistics such as:

- requested workers
- peak active workers
- stage duration
- average file time
- throughput
- effective parallelism

These numbers are useful when tuning worker mode or checking whether `Session Total` is actually helping.

## Typical log patterns

Examples of useful patterns:

- `Processing session ...`
- `Manifest progress ...`
- `Download progress ...`
- `Save progress ...`
- `Texture reloads this pass: N car(s), M reload(s).`
- `Trading Paints public showroom pool fetched ...`
- `Collection pool: collection <id> has N paint(s): ...` and `Collection pool: cars 24/24 (10 cached, 14 downloaded).`
- `Career collections: ...`, the same lines for the Career Mode AI collections
- `Career Mode session (...): career AI paints: ...`
- `Session summary ...`

Since 7.5.1 the log is shorter. Collection passes write one summary line per kind (cars, helmets, suits) instead of one line per driver, and the per-car texture reload lines are debug logging. With verbose (debug) logging, the per-driver and per-car lines are still written.

The log file is `%APPDATA%\Nishizumi-Paints\logs\nishizumi-paints.log`, or the folder in the `NISHIZUMI_PAINTS_LOG_DIR` environment variable when it is set.

When investigating a problem, match the row in the Session tab with the corresponding log lines here.
