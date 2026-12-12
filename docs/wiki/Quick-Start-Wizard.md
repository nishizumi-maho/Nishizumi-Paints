# Quick Start Wizard

The Quick Start wizard is the intended first-run path for the app. It is designed to get a new user into a safe working state without having to understand every advanced option first.

## What it configures

- Easy mode or Advanced mode
- iRacing Documents folder only when automatic detection fails
- AI member ID
- random paint scope for cars, helmets, and suits
- what Career Mode AI drivers get
- startup and background behavior
- default random paint source and safe worker defaults

## Pages

The pages come in this order. The footer shows `Step N of M`.

1. **Startup mode**: start minimized, keep running in the background.
2. **Interface mode**: Easy mode or Advanced mode.
3. **Choose the iRacing Documents folder**: only when automatic detection fails. You cannot go on until the folder is confirmed.
4. **Download worker mode**.
5. **Random paints** (called **Missing paint fallback** before 7.5.1): the same targets as Random Step 1, with **Where random paints come from:** set to **Online (recommended)** or **Local**.
6. **Career Mode AI**: what AI drivers in iRacing Career races get. The page explains that iRacing gives career AI its default paints, and that Nishizumi Paints can give each career driver a paint for the whole career. It has the same four choices as the Random tab (**Off – iRacing's default paints**, **Random paints only**, **My collections first, random paints for the rest**, **Only my collections**), **Career collections (Trading Paints IDs or URLs):** and **Keep each driver's paint for the whole career**.
7. **iRacing ID for AI collections**: the last page, so the button changes to `Finish`.

Most choices are saved as soon as you click them, because the wizard uses the same settings as the main window. The interface mode is applied when you finish. **Skip the rest** (was **Skip**) and closing the window both finish the wizard with what you have chosen so far.

## Run Quick Start again

The wizard opens by itself only on the first start. To go through it again, press **Run Quick Start again…**:

- in Advanced mode: **General → Interface mode**
- in Easy mode: the Easy mode box

Running it again does not reset your settings. It starts on your current interface mode, and finishing applies the interface mode chosen on its page. A re-run switches the online lanes to Safe only if you change from Advanced to Easy there; see [Safe defaults](#safe-defaults-applied-by-the-wizard).

## Easy mode versus Advanced mode

### Easy mode

Choose Easy mode when the goal is:

- quick setup
- minimal visual clutter
- safe defaults
- keeping only the most important monitoring, random paint and Career Mode AI controls visible

Easy mode still gives access to the core fallback behavior. The app does not become weaker; it simply hides most of the advanced panels.

### Advanced mode

Choose Advanced mode when the goal is:

- full control over live-session behavior
- detailed worker and lane settings
- collection pool configuration
- per-driver override management
- logs and diagnosis

You can switch between the two modes later from inside the app, so the wizard choice is not permanent.

## iRacing Documents detection

The wizard attempts to auto-detect the iRacing Documents folder. When detection succeeds, the wizard does not show a folder-selection page. It asks the user to choose manually only when the folder cannot be detected.

- live-session paint output
- AI rosters
- replay-pack features
- session cleanup

If the folder is wrong, the app can still run, but the saved paints will go to the wrong place. After setup, Advanced mode exposes `Customize iRacing Documents folder` in General for users who need a manual override.

## AI member ID

The app uses an iRacing member ID to discover AI-related collection content and to keep the AI tab ready immediately after setup. The wizard asks for that value up front so the user does not need to dig for it later. **Use this ID** saves it.

In the normal flow this is the final wizard page, so the action button changes to `Finish` here.

## Safe defaults applied by the wizard

The current flow defaults to:

- Start with Windows enabled
- Keep running in background on close enabled
- auto-refresh enabled
- public online fallback available
- random helmets enabled
- random suits enabled
- safe worker mode available for general downloading
- Career Mode AI: **Random paints only**, with **Keep each driver's paint for the whole career** on

When you finish the first run with **Easy mode** chosen, it also sets **Online fallback lanes** on the General tab to **Safe** (one car model at a time). On a re-run, this happens only if you switch from Advanced to Easy on the interface page. Choose Advanced mode, or change the lanes on the General tab later, if you want faster online random paints.

## Automatic car identity

Quick Start does not ask the user to review or edit car mappings. The live Trading Paints car catalog is refreshed automatically after setup.
