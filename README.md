# EDMC Megapack

Five plugins for [Elite Dangerous Market Connector](https://github.com/EDCD/EDMarketConnector) in one download. They share one look and follow your EDMC colors.

**[Download the Megapack](https://github.com/Duceowen/EDMC-Megapack/releases/latest/download/EDMC-Megapack.zip)**

![All five plugins in one EDMC window](docs/megapack.png)

| Plugin | What it does |
|---|---|
| **[Docking Bay UI](https://github.com/Duceowen/Docking_Bay_UI)** | Rearrange the EDMC window: drag, hide, go side by side, and get a commander panel |
| **[Beep Beep](https://github.com/Duceowen/beep-beep-gui)** | Plays a sound when commanders show up near you, and remembers who you have met |
| **[Side-Kick](https://github.com/Duceowen/SIDE-Kick)** | Plots routes inside EDMC and copies each next system for you |
| **[Salty](https://github.com/Duceowen/Salty)** | Your in-game chat, in EDMC or its own window |
| **[Kill Spots](https://github.com/Duceowen/Kill-Spots)** | PvP hunting: which systems other players are flying to |

## Install

You need [EDMC](https://github.com/EDCD/EDMarketConnector/releases/latest) first.

1. **[Download the zip](https://github.com/Duceowen/EDMC-Megapack/releases/latest/download/EDMC-Megapack.zip)** and open it.
2. In EDMC, go to **File > Settings > Plugins** and click **Open** to see your plugins folder.
3. Drag the five folders from the zip into it. Leave out any you don't want.
4. Restart EDMC.

**Already have some of these?** First make sure your folders have the same names as in the zip. Otherwise EDMC loads that plugin twice. Then let the new files replace the old ones. Your settings, sounds and commander list stay.

## First five minutes

1. **Edit layout** at the bottom of the window: drag the plugins where you want them. Turn on **Side by side** and the **Enhanced commander panel** there to match the picture.
2. **Beep Beep > Options**: set the volume and pick your sounds.
3. **Side-Kick**: type a destination and press **Plot route**. It reads your ship by itself.
4. **Kill Spots**: it scans when EDMC starts. Click a system to copy its name.

On-screen messages from Beep Beep and Salty also need [Modern Overlay](https://github.com/SweetJonnySauce/EDMCModernOverlay). Everything else works without it.

## Good to know

- The zip is rebuilt every day with the newest version of each plugin.
- **Linux**: every new pack is [tested in EDMC on Linux](https://github.com/Duceowen/EDMC-Megapack/actions/workflows/build.yml) before it goes up. Side-Kick needs `xclip` to copy systems, and Beep Beep needs a sound player such as `paplay` or `ffplay`.
- Something broken? Open an issue on that plugin's own page, linked in the table.
- Pictures use made-up commanders.

## Licenses

Each plugin keeps its own license, and the file is in its folder.

| Plugin | License | Thanks to |
|---|---|---|
| Docking Bay UI | GPL v2 or later | |
| Beep Beep | GPL v3 or later | [Rhaged](https://github.com/rhagedx86/beep-beep-gui), the original author ([Ko-fi](https://ko-fi.com/rhaged)) |
| Side-Kick | MIT | [GalaxyGPS](https://github.com/Fenris159/EDMC_GalaxyGPS), which grew out of [SpanshRouter](https://github.com/CMDR-Kiel42/EDMC_SpanshRouter) |
| Salty | MIT | Vithigar's [Communicator](https://github.com/Xjph/ObservatoryCore) |
| Kill Spots | MIT | |

Fan project, not affiliated with Frontier Developments.
