# Career Mode AI

iRacing's Career Mode races you against AI drivers with names such as Jay Scullin or Lauren Russo. iRacing gives them its default paints. Nishizumi Paints can give each career driver a car, helmet and suit paint, and keep them for the whole career.

Career Mode AI paints were added in 7.5.0. Version 7.5.1 replaced the career switches with one clear choice.

## What it is

- The app knows a race is a Career Mode race when iRacing reports the AI roster as `Career Roster`. The Session tab then shows **Career Mode** in the session summary and **[Career AI]** after each career driver's name.
- Career AI drivers use the same driver IDs as ordinary AI races (9700 and up). So career paints are stored by driver name and car, not by ID.
- A career paint never shows up in an ordinary AI race, and an ordinary AI paint never shows up in a career race.
- If iRacing renumbers the career roster between events, each paint stays with its driver.

## Choosing where the paints come from

The setting is in **Random → Career Mode AI (iRacing Career races)**, right after Step 1. It asks **What should Career AI drivers get?** Easy mode and the Quick Start show the same choice.

| Choice | What career AI drivers get |
| --- | --- |
| **Off – iRacing's default paints** | No new paints. A driver who already has a kept or fixed paint still gets it. |
| **Random paints only** | A random paint from the Step 2 source. Career collections are not used. |
| **My collections first, random paints for the rest** | A paint from your career collections. Drivers the collections can't cover get a random paint. |
| **Only my collections** | A paint from your career collections. Drivers the collections can't cover keep iRacing's default paint. |

The default for a new install is **Random paints only**.

Random paints come from the source picked in **Step 2 • Where do random paints come from?**:

- **Online (recommended)**: the Trading Paints public showroom, then your local pool.
- **Local**: only your local pool.

Step 2 stays visible when only the career choice is on, because career drivers use it too.

## Career collections

Paste one or more Trading Paints collection IDs or URLs into **Career collections (Trading Paints IDs or URLs):** in the same section. Use **Browse TP collections** to find collections on the Trading Paints site, and **Check collections** to test the list.

- Career collections are used only for career AI drivers. Real drivers and ordinary AI races use the general **Collection pool** in Step 3.
- Career AI never take paints from the general Collection pool. A general pool set to collections only does not block random paints for career AI either.
- Career collections work with both **Online** and **Local** in Step 2. The general Collection pool works only with Online.
- With a collection choice and an empty list, **My collections first...** gives random paints only, and **Only my collections** gives no paints.
- Only paints that Trading Paints lets anyone download are used. Paints marked PRO, and paints with their own number painted on, are skipped. A collection of real-series liveries may have only a few usable paints for your car.
- A driver whose car paint can't come from the collections gets no collection helmet or suit either. With **My collections first...**, that driver gets a random car, helmet and suit instead.
- When a collection paint fails to download, the app tries up to two other paints from the collections.

### More drivers than paints

**Reuse collection paints when there are more drivers than paints** decides what happens when the collections have fewer usable paints for a car than there are drivers in it:

- **On:** the least-used paints are reused first, so every paint is worn about equally. For example, 24 drivers on a 10-paint collection wear each paint two or three times.
- **Off:** each paint is used once. The drivers left over get a random paint (**My collections first...**) or keep iRacing's default paint (**Only my collections**).

Reuse cannot help a car the collections have no paint for. Those drivers follow the same rule as the drivers left over.

## Keep each driver's paint for the whole career

With **Keep each driver's paint for the whole career** on (the default), the first paint a career driver gets stays with them in every later race of that career. It works for random and collection paints. A driver who joins the career later gets a collection paint nobody else in the career wears, as long as the collections have one left.

With it off, career drivers get a new paint every race. The box is greyed out when the choice is **Off**.

To change a kept paint, use **Random** or **Assign...** on the Session tab. **Forget** lets the driver get a new paint in the next race.

## Helmets and suits

Under **Also give career drivers:**, the **Helmets** and **Suits** switches decide whether career drivers get helmets and suits, from the collections or as random paints.

The AI boxes under **Random helmets** and **Random suits** in Step 1 are for ordinary AI races only. Until 7.5.0 they also decided career helmets and suits; the update copies their values into the new career switches.

## Giving one driver a specific paint

Select one or more career AI drivers on the **Session** tab, then use **Driver fixed paints** for the car, helmet or suit:

- **Assign link...** uses a Trading Paints showroom paint.
- **Assign file...** uses a `.tga` file from your computer. If a spec map sits next to it as `car_spec_<name>.mip` or `<name>_spec.mip`, it is used too.
- **Assign current** keeps the paint the driver has now.
- **Random** picks a new paint from the public showroom or your local pool.
- **Restore previous** and **Forget** undo a choice.

A paint you assign comes back in every later race of that career, and shows as **Fixed**. In Easy mode, switch to Advanced → Session to reach these buttons.

## Session tab colours

| Status | Colour | Meaning |
| --- | --- | --- |
| ★ Kept · collection | brown | Kept from an earlier race of this career. First picked from a collection. |
| ★ Kept · random | brown | Kept from an earlier race of this career. First picked as a random paint. |
| ◆ Fixed | raspberry | A paint you set on the Session tab. Used every time until you use **Forget**. |
| ▣ Collection | teal | A paint from your collections in this race. |
| ↺ Random online / ↺ Random local | purple / amber | A random paint from the public showroom or from your local pool. |

In the race where a paint is first picked, the row shows where it came from (**Collection** or **Random**). From the next race on, it shows **Kept**. The full legend is on the [Session Tab](Session-Tab) page.

## Files and cleanup

- When you leave a Career Mode race, the app deletes the career AI files from the iRacing paint folder. Your own files and the fixed paints of real drivers stay.
- In the next race, kept and fixed career paints are copied back from the app's cache in `%APPDATA%\Nishizumi-Paints\DriverOverrides`.
- A refresh of the same race keeps the files. In the next race, only the drivers who are no longer in the field lose their files.
- Career races all report SessionID 0. The app still tells one race from the next.
- 7.5.0 left career AI files in the paint folder, where they showed up on ordinary AI drivers with the same IDs. On its first start, 7.5.1 removes them once: only files for AI IDs 9700–9999 with exactly the same bytes as a kept career paint. Nothing else is touched. See [Runtime Paths and Files](Runtime-Paths-and-Files) for the marker file.

## Easy mode and Quick Start

- Easy mode has a small **Career Mode AI** box with the four choices, **Career collections (Trading Paints IDs or URLs):** and **Keep each driver's paint for the whole career**. Reuse and **Also give career drivers:** (**Helmets** and **Suits**) are on the Random tab in Advanced mode only.
- The Quick Start has a **Career Mode AI** page after the random paints page and before the iRacing ID page. Users who finished the wizard before can open it again with **Run Quick Start again…** in **General → Interface mode** or in the Easy mode box.

## Upgrading from 7.5.0

On the first start, 7.5.1 converts the 7.5.0 settings and writes one log line that starts with `Career Mode AI settings updated for 7.5.1`.

| 7.5.0 settings | 7.5.1 choice |
| --- | --- |
| **Random paints** off | **Off – iRacing's default paints** |
| **Random paints** on, no career collections | **Random paints only** |
| **Random paints** on, career collections set | **My collections first, random paints for the rest** |
| **Random paints** on, no career collections, a general Collection pool list, Step 2 **Online** | The general list is copied to the career collections |

In 7.5.0, career AI took paints from the general Collection pool in that last case. 7.5.1 keeps career AI out of the general pool, so the list moves with them:

- If **Use normal public showroom when selected collections cannot cover a target** was on, the choice becomes **My collections first, random paints for the rest**, with reuse off.
- If it was off, the choice becomes **Only my collections**, and reuse follows the old **Repeat paints from the selected collections only after they run out** box.
- The general list stays as it is, and the cached paints of both lists are kept.

The old-to-new label table is in the [7.5.1 release notes](../release-notes/7.5.1.md#renamed-labels).

## Troubleshooting

See [Troubleshooting](Troubleshooting), especially:

- **Every row turned green**
- **Career drivers did not get collection paints**
