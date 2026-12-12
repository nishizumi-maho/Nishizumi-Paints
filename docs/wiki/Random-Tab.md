# Random Tab

The Random tab defines random paint policy. It decides who gets random paints, what Career Mode AI drivers get, which source the app uses, and how collections and the local pool are managed.

In 7.5.1 the page reads from top to bottom:

1. **Step 1 • Who gets random paints?**
2. **Career Mode AI (iRacing Career races)**
3. **Step 2 • Where do random paints come from?**
4. **Step 3 • Showroom, collection pool and local pool**: the public showroom sources, the general Collection pool and the Local random paints pool.

## Step 1: Who gets random paints?

This step answers two separate questions:

1. should the app randomize cars, helmets, and suits at all?
2. should that happen for real drivers, AI drivers, or both?

The current layout keeps those scopes separate for:

- random cars
- random helmets
- random suits

This matters because a user might want:

- random cars for AI only
- random helmets for everyone
- no random suits at all

Easy mode exposes the essential version of this step directly so the user does not have to open the full Random tab just to control the basics.

The **AI** boxes in Step 1 are for ordinary AI races. Career Mode AI drivers have their own section, described next.

Other tabs change who gets random paints too:

- General: **Do not apply random paints in team events** and **Do not apply random paints to myself**.
- AI: the **Do not download random AI cars/helmets/suits** boxes in **Random paints on TP collection rosters** for Trading Paints collection rosters.
- A local AI roster turns random AI paints off for that roster, so its paints stay stable.

## Career Mode AI (iRacing Career races)

This full-width section sits right after Step 1. It asks **What should Career AI drivers get?** and decides what AI drivers in iRacing Career races get:

- **Off – iRacing's default paints**
- **Random paints only**
- **My collections first, random paints for the rest**
- **Only my collections**: drivers the collections can't cover keep iRacing's default paint. PRO and numbered paints are skipped.

The section also holds:

- **Also give career drivers:** with **Helmets** and **Suits**, separate from the AI boxes in Step 1
- **Career collections (Trading Paints IDs or URLs):**, with **Browse TP collections** and **Check collections**; it is used only by the two collection choices
- **Reuse collection paints when there are more drivers than paints**, also only for the two collection choices
- **Keep each driver's paint for the whole career**, greyed out when the choice is Off
- a hint: to give one driver a specific paint, use Session tab → Driver fixed paints

Career collections work with both Online and Local. The full behaviour is on the [Career Mode AI](Career-Mode-AI) page.

## Step 2: Where do random paints come from?

Step 2 has two choices, each with a one-line description:

- **Online (recommended)**: the Trading Paints public showroom, with your local pool as backup.
- **Local**: only paints already in your local random pool.

Step 2 stays visible when only Career Mode AI get random paints, because career drivers use the same source.

When you switch to Local, the app asks **Switch back to Online (recommended)?**; choosing Yes returns to Online.

The detailed source behavior is handled by Step 3, the General tab worker and lane options, and whether the RandomPool or collection pool already contains usable assets.

## Random paints and collections

There are two collection lists:

| | General **Collection pool** (Step 3) | **Career collections** (Career Mode AI section) |
| --- | --- | --- |
| Used for | Real drivers and ordinary AI | Career Mode AI only |
| Works with | Online only | Online and Local |
| Drivers the collections can't cover | Your choice under **When the collections can't cover a driver:** | Random paints or iRacing's default paint, depending on the career choice |

For each list you pick one of three behaviours:

| You want | General Collection pool | Career Mode AI |
| --- | --- | --- |
| Random paints only | Leave the list empty | **Random paints only** |
| Collections first, then random paints | **Give a random paint (public showroom, then your local pool)** | **My collections first, random paints for the rest** |
| Collections only | **Reuse a collection paint** or **Keep their current paint** | **Only my collections** |

Collection paints are never reused automatically. In the general pool, choose **Reuse a collection paint**. For career collections, turn on **Reuse collection paints when there are more drivers than paints**. With reuse, a car model the collections have no paint for still gets no collection paint.

Removing a collection from the general list also deletes its cached paints, unless the career list still uses it.

## Favorites and blocklist

Random paints now keep a local preference file for sources you explicitly mark from the Session tab.

- `Favorite` makes that source the first pick the next time the same item type is randomized. It is used once per session: later drivers in the same session get other paints.
- `Block` removes that source from future random choices.
- Car preferences are scoped to the car directory.
- Helmet and suit preferences are scoped by item type.

The preference system applies to public showroom random choices and to the Local RandomPool. A blocked source is skipped even if it is present in the local pool.

## Step 3 • Showroom, collection pool and local pool

Step 3 groups the supporting systems together:

- **Showroom sources (Online only)**: the public showroom sources (Trending, Newest, Most favorited, Most raced) with **Open TP showroom**
- **Collection pool (Online only, not used for Career Mode AI)**: the general collection pool
- **Local random paints pool (used by Local, and as the Online backup)**

A sentence at the top says whether online random paints are on, and why not when they are off: Step 2 is Local, or nothing is ticked in Step 1.

The showroom sources and the general Collection pool work only with **Online**. When Step 2 is **Local**, they are greyed out and the tab says why. Career collections still work with Local.

### Collection pool

List Trading Paints collection IDs or URLs here and press **Add**. The app tries these paints first for real drivers and ordinary AI, before the public showroom. Then answer **When the collections can't cover a driver:**

- **Give a random paint (public showroom, then your local pool)**: collections first, then random paints.
- **Reuse a collection paint**: collections only. Collection paints are reused when they run out. Drivers whose car model the collections lack keep their current paint.
- **Keep their current paint**: collections only. Each collection paint is used once; drivers the collections can't cover keep their current paint.

Other buttons: **Remove selected**, **Clear list**, **Browse TP collections** (opens the Trading Paints site), **Open cache folder** and **Clean cache...**. The summary under the list describes the current setup in plain words.

Career AI never use this list. They use the career collections in the Career Mode AI section.

## Local random paints pool (used by Local, and as the Online backup)

The local random paints pool is the app’s reusable local cache of fallback assets.

It now lives here instead of the General tab because it is fundamentally a fallback-system feature, not a generic app setting.

Main controls include:

- enabling or disabling recycling of downloaded session paints into the pool
- total pool size
- per-category caps for cars, helmets, and suits
- opening or cleaning the pool
- rebuilding the pool from current files

### Important default

`Recycle downloaded TP car paints into the local random pool` is now off by default.

That means:

- manual showroom imports still remain in the pool
- manual collection imports still remain in the pool
- but normal live-session paints downloaded during monitoring are deleted after the session instead of being archived into the pool

## Easy mode explanation

In Easy mode, the text around the random paint controls is intentionally simpler. The intent is to tell the user, clearly, that the app can assign a random paint to a driver who does not have a usable Trading Paints paint, using Online or Local mode according to the selected source.

A summary line in Easy mode shows the current source (Online or Local) and how many collections are used, and points to Advanced → Random for changes. The Easy mode box also has **Run Quick Start again…**, and the **Random paints** box has a small **Career Mode AI** box with the same four choices, **Career collections (Trading Paints IDs or URLs):** and **Keep each driver's paint for the whole career**.
