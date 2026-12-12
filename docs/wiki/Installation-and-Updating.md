# Installation and Updating

## Install from a release

1. Download the latest setup executable from the Releases page.
2. Run the installer.
3. Leave the startup option enabled if you want the app to launch when you sign in.
4. Leave the background option enabled inside the app if you want monitoring to continue when the main window is closed.
5. Finish the Quick Start wizard after first launch. It asks for the iRacing Documents folder only if automatic detection fails.

## What the installer does

The installer writes the application into:

- `%LocalAppData%\Programs\Nishizumi Paints`

It can also configure:

- a desktop shortcut
- a `Run` entry in `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`

The installer and the app now cooperate on the same autostart entry. That matters because:

- a new install can set the initial default
- a later change inside the app updates the same Windows startup slot
- upgrades do not create duplicate startup entries

## Upgrade an existing installation

The installer uses the same app ID and install path, so a newer setup executable can be installed over the existing version.

Typical flow:

1. download the new setup executable
2. run it
3. let it replace the app files in place
4. launch the updated build

User configuration, cached pools, mapping overrides, and other runtime data stay in the Roaming AppData config area, not in the install folder.

## Updating from inside the app

The installed app can check GitHub for a new release and install it. From 7.5.1:

- the update prompt shows the highlights of the new release under **What's new:** before you install
- after the update, a short **What's new** window opens once, the first time the main window is shown on the new version
- **What's new** on the General tab opens it again

See [General Tab](General-Tab#updates-and-whats-new) for the details.

## Updating from 7.5.0 to 7.5.1

7.5.1 converts the 7.5.0 Career Mode AI settings on the first start and writes one line about it to the log. If career AI used your general Collection pool list in Online mode, the list is copied to the career collections. On the first start it also removes, once, the career AI files that 7.5.0 left in the iRacing paint folder. See [Career Mode AI](Career-Mode-AI#upgrading-from-750) and the [7.5.1 release notes](../release-notes/7.5.1.md#upgrade-notes).

## Updating from 6.5 to 7.0

Version 7.0 is the consolidated public release after 6.5. Existing settings are reused. New or missing settings default to safer behavior:

- random paints are not applied to the local user unless enabled
- random paints in Team events remain disabled unless enabled
- Team current-driver fallback options are enabled by item type
- Team driver personal paint preloading is enabled

After updating, review the Random tab and General tab if you want more aggressive fallback behavior.

## Source run

```powershell
python .\Nishizumi_Paintsv6_nobrowser.py
```

## Source build

Build the onedir application:

```powershell
.\scripts\build_nobrowser_dir.bat
```

Build the installer:

```powershell
.\scripts\build_installer.bat
```

## Installed build versus source build

Installed builds are for normal users. Source builds are useful when:

- testing local code changes
- verifying the PyInstaller packaging
- preparing a new release
- debugging runtime-path issues

The release build ships the icon assets from `assets/`. Car identity is loaded automatically from the live Trading Paints template catalog, so releases no longer bundle a showroom mapping seed.
