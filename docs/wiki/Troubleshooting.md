# Troubleshooting

## Some options are cut off at the bottom of the window

They are not cut off anymore. Every tab scrolls when its content is taller than the window, so scroll the tab down with the scrollbar on its right side or with the mouse wheel.

If the wheel does not move the page, the pointer is over a list that scrolls on its own, such as the driver table, the activity log, or the collection list. Move the pointer over an empty part of the tab and the page scrolls again.

Making the window bigger, or maximizing it, removes the scrollbar as soon as everything fits.

## My paint does not show in the iRacing UI 3D car viewer

Open `General > iRacing UI car previews` and read the status line first. The most common causes are:

- the feature is turned off
- no iRacing customer ID is known yet, so nothing can be installed
- Trading Paints was unreachable on the last check
- the paint is not the active one in your Trading Paints `My Paints` section
- your paint is a Custom Number paint and `Hide car numbers` is off in `iRacing Settings > Graphics`

Press `Sync previews now` to force a fresh manifest read. The full behavior and a symptom table are on the [iRacing UI Car Previews](iRacing-UI-Car-Previews) page.

## The Session tab looks stale after a session change

Check the Logs tab for:

- `No active valid session detected`
- `Processing session ...`
- repeated reconnect or clear cycles

If the app is connected to the iRacing SDK and still does not rebuild the Session tab, capture the corresponding log window and report the exact sequence.

## A driver got fallback even though they should have a normal Trading Paints paint

Check whether:

- the manifest stage found matching files
- the user was filtered out by directory or team rules
- the normal asset was unavailable
- the row had a remembered override or fallback memory

The Session tab row and the Logs tab together usually explain this.

## A public showroom fallback was skipped

Common reasons:

- the mapping is missing for that car
- the candidate was numbered
- the candidate was marked PRO
- the direct asset URL returned `401`, `403`, or `404`
- the session was cancelled before the lane finished

## The app did not reuse the pool content I expected

Check:

- whether the RandomPool actually contains compatible files for that car or accessory
- whether recycling of live session paints is enabled
- whether the content only exists in the collection pool instead of the RandomPool
- whether a more preferred online path succeeded first

## A manual Random action did not visibly apply

Check for:

- a successful download
- a successful save
- a triggered texture reload
- stale row metadata pointing at the old source

The no-browser work specifically tightened this path, so if it still fails, the logs around the manual random request are the key evidence.

## Helmets or suits are not getting online fallback

Verify:

- random helmets or random suits are enabled for the correct target scope
- online fallback is enabled
- the accessory stages were actually queued in the logs
- the `process all together` setting did not hide the accessory stage timing in a way you misread

## Every row turned green

In 7.5.0 a Career Mode race could turn every row of the Session tab green with the status **Override**. Two things caused it:

- paints kept for the career were labelled Override, in the same green as Downloaded
- career files left on AI IDs 9700 and up were taken for fixed paints in later races, including ordinary AI races

Since 7.5.1:

- **Fixed** (was Override) has its own raspberry colour, kept career paints show as **Kept** in brown, and collection paints as **Collection** in teal. The two-row legend under the driver list explains each colour.
- A paint shows as Fixed or Kept only while it is still the paint of the driver in that slot.
- Career AI files are deleted from the paint folder when you leave a career race, and the files 7.5.0 left there are removed once on the first start of 7.5.1.

If rows are still green, hover a cell. Green now means a real Trading Paints paint (**Downloaded**, **Team paint** or **Driver paint**).

## Career drivers did not get collection paints

Check, in **Random → Career Mode AI (iRacing Career races)**:

- the choice is **My collections first, random paints for the rest** or **Only my collections**; with **Random paints only**, career collections are not used
- your collection IDs or URLs are in **Career collections (Trading Paints IDs or URLs):**; career AI never use the general **Collection pool**
- the **Helmets** and **Suits** boxes under **Also give career drivers:** are on, if helmets or suits are missing
- the race is a Career Mode race: the Session tab shows **Career Mode** in the summary and **[Career AI]** after the names

Then check the collections themselves:

- paints marked PRO, and paints with their own number painted on, are skipped
- a collection may have no usable paint for your car; the log line `collection ... has N paint(s)` and the summary line for cars show this
- a driver whose car paint can't come from the collections gets no collection helmet or suit either
- with **Reuse collection paints when there are more drivers than paints** off, each paint is used once

With **Only my collections**, the drivers the collections can't cover keep **iRacing's default paint**. This is expected. Choose **My collections first, random paints for the rest** to give them random paints, or turn on reuse.

A driver who already has a **Kept** or **Fixed** paint keeps it. Use **Forget** on the Session tab to let them get a new paint in the next race.

## AI roster sync does not produce usable content

Check:

- the AI member ID
- whether the collection list loaded
- whether the roster JSON had a valid `drivers` list
- whether the resulting roster was written to the iRacing `airosters` folder

## The tray icon does not behave as expected

Check the General settings for:

- Start with Windows
- Start minimized
- Keep running in background on close

If background-on-close is disabled, closing the main window will terminate the app instead of hiding it to the tray.
