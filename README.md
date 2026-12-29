# Asphyxia-UI

A dark, neon-lit custom interface for **WoW Forever**: unit frames (Morph, Norm, Eclipse, Dark Matter), action bars, StarVault (bags and bank), Aftershock (damage and healing meter), Raid Control and skinned Blizzard windows.

- **Website:** https://asphyxia-ui.com
- **Download:** [Latest Asphyxia-UI installer](https://asphyxia-ui.com/#download)
- **Comic appearance:** Asphyxia-UI: Supernova, an optional comic-book style with original artwork.
- **Community and support:** the Asphyxia-UI Discord (link on the website)

## Install
1. Close WoW Forever.
2. Back up your `Interface/AddOns` and `WTF` folders.
3. Extract `Asphyxia-UI.zip` and place the `Asphyxia-UI` folder in `Interface/AddOns`, replacing any older copy. Keep `WTF` to preserve your settings.
4. Enable Asphyxia-UI in the addon list and log in.

## License
Asphyxia-UI is © 2026 Asphyxia (Rez I.) and is free, community-friendly software. Full terms: [LICENSE](LICENSE).

- **You may** use, modify and share Asphyxia-UI, original or modified, free of charge: plugins, edits and your own UI packs are welcome.
- **You must** keep the LICENSE file, credit "based on Asphyxia-UI by Asphyxia (Rez I.)", give modified versions their own name and mark them as unofficial, and share them under the same license.
- **You may not** make money from Asphyxia-UI or work based on it (selling, paywalls, subscriptions, donations, tips, sponsorships or ads tied to it) without written permission.

Third-party libraries, fonts and media keep their own licenses, listed in [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt). Both files are also included in every download.

## Credits and thanks

**Asphyxia**: Author, Creator, Design & Development

### People and inspiration
- **Tukz**: TukUI introduced Asphyxia to addon development.
- **Hydra**: Introduced Asphyxia to Lua. Original AsphyxiaUI: Dual Spec Switcher, slide-in/out animations, and DataBars.
- **Elv22**: ElvUI introduced Asphyxia to addon development.
- **Safturento**: Helped develop layout ideas.
- **Smelly**: Suggested the mana bar offset.
- **Eclípsé**: Designed the [original AsphyxiaUI action-bar toggle system](https://github.com/Asphyxia/Tukui/blob/3c8e581abc23fc8bcd7aa8668affe30e6204be5d/Tukui/modules/actionbars/Toggle.lua#L1-L5), which inspired the current presets’ hover tabs.
- **Munglunch**: Creator of Supervillain UI, whose comic-book vision pioneered visually transformative UI design and inspired Asphyxia-UI: Supernova.
- **Simpy**: UI design inspiration.
- **Jiberish**: UI design inspiration.
- **Eltruism**: UI design inspiration.
- **Ekst and the ElvUI team**: Acknowledged for their work on WoW UI addons.
- **Library and media authors**: the authors of the included shared libraries, fonts, textures and other credited assets, whose individual notices and terms remain applicable.
- **Vulgar**: For playtesting Asphyxia-UI, suggesting features, providing feedback on improvements, and helping squash bugs.

Inspiration acknowledgments recognize creative influence; they do not imply endorsement or collaboration.

## This repository
Source for asphyxia-ui.com and the public download release.

- `index.html`: the whole site (no build step)
- `img/`: banner and unit-frame showcase images
- `site.json` and `admin/`: site settings, editable at asphyxia-ui.com/admin
- `build.json` records the public installer version, addon commit, update time and download. Each new validated addon update gets the next numbered alpha. A retry reuses the release for that commit. Publishing a beta requires an explicit release change.
- `LICENSE` and `THIRD-PARTY-NOTICES.txt`: kept in sync with the addon by its build pipeline

Served by GitHub Pages from the `main` branch.
