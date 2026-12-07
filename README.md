# The Elements 3D

Tom Lehrer's "The Elements" (1959) played across a 3D periodic table. As each element is sung, its tile lights up, its atom builds above it with the right numbers of protons, neutrons and electrons in each shell, and its real visible emission lines appear. After the song, Explore mode lets you click any element for its full details, colour the table by six properties, or slide the temperature from 0 to 6000 K.

It installs as an app (PWA) and plays offline once loaded.

There are two views. **Showcase** (the default) follows the layout of Google DeepMind's Gemini demo: the atom in the middle, details on either side, and a glass 3D table along the bottom that lights up as the song goes. **Original** is the first version: a full-screen 3D table that the camera flies across as the song is sung. The ORIGINAL / Showcase button in the header switches between them without stopping the music, and the app remembers which one you used last. Add `#original` to the address to open straight into it.

In Showcase, the switch under the element's name draws the atom either **Stylised** (glass lobes and rings, like the Gemini demo) or as **Real orbitals**. Real orbitals shows each occupied orbital as a cloud of places its electron is likely to be found, coloured by type (s blue, p warm, d violet, f green). The shapes are hydrogen-like orbitals; their sizes come from Slater's screening rules and are to scale with each other, so inner shells really are that small. The nucleus dot is enlarged, and heavy atoms' relativistic effects are left out. Press O to switch.

On a phone, tap the periodic table to zoom it to a readable size: drag to pan, tap a tile to inspect it, and while the song plays it follows the element being sung.

## Layout

| Path | What it is |
| --- | --- |
| `src/app.html` | The Showcase page (also what the claude.ai artifact publishes) |
| `src/original.html` | The Original view, which the Showcase page opens on top of itself and shares its audio with |
| `src/elements.json` | Data for all 118 elements |
| `src/cues.json` | Time of each sung element, from forced alignment of the recording |
| `src/the-elements.mp3` | The recording the cues were aligned to |
| `icons/`, `screenshots/` | App icons and the screenshots shown in install dialogs |
| `vendor/` | Three.js r147 and the Figtree font, so the build needs no network |
| `tools/build.py` | Builds `docs/` (the installable app) and `dist/The Elements 3D.html` (offline single file, both views included) |
| `docs/` | The built app. Serve this folder. |

## Build

```
python3 tools/build.py
```

Edit `src/app.html` or `src/original.html`, then rebuild. Each build gives the service worker a new cache name, so installed copies pick up the change and show a "new version is ready" notice.

## Run locally

```
cd docs && python3 -m http.server 8000
```

Then open http://localhost:8000. Installing and offline play need HTTPS or `localhost`; opening `index.html` straight from disk won't register the service worker.

## Publish on GitHub Pages

1. Push this repository to GitHub. Pages on a free account needs a public repository.
2. Settings → Pages → Build and deployment → Source: **Deploy from a branch** → Branch: `main`, folder: `/docs` → Save.
3. After a minute the app is at `https://<user>.github.io/<repo>/`. Open it and use the Install button.

## Installing

- **Chrome, Edge, Android:** the Install button opens the browser's install prompt. If the prompt isn't ready yet, it shows where the browser's own Install option is.
- **iPhone and iPad:** Share → Add to Home Screen.
- **Mac Safari:** File → Add to Dock.
- **Firefox on desktop** can't install web apps; the page still works in the browser.

## Sources and licences

- Element properties: [mendeleev](https://github.com/lmmentel/mendeleev) (MIT).
- Emission lines: NIST Handbook of Basic Atomic Spectroscopic Data, strongest lines between 380 and 780 nm, neutral atom unless marked. Audited on 6 December 2026 against the Handbook's strong-line tables: all 843 lines match a listed line at the stated wavelength and ionisation stage, and every element includes its strongest visible line. The lists for C, Al, P, S, Kr and Bi were refilled with their strongest lines at that point. Astatine has no visible lines in the Handbook, and nothing past einsteinium is covered.
- Three.js r147 (MIT, `vendor/three/LICENSE`). Figtree font (SIL Open Font License).
- Song: words and music by Tom Lehrer, who released his songs, and the performing and recording rights to them, into the public domain in 2020 and 2022. The recording is the track from *The Remains of Tom Lehrer* (2000).
