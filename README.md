# The Elements 3D

Tom Lehrer's "The Elements" (1959) played across a 3D periodic table. As each element is sung, its tile lights up, its atom builds above it with the right numbers of protons, neutrons and electrons in each shell, and its real visible emission lines appear. After the song, Explore mode lets you click any element for its full details, colour the table by six properties, or slide the temperature from 0 to 6000 K.

It installs as an app (PWA) and plays offline once loaded.

## Layout

| Path | What it is |
| --- | --- |
| `src/app.html` | The one source page (also what the claude.ai artifact publishes) |
| `src/elements.json` | Data for all 118 elements |
| `src/cues.json` | Time of each sung element, from forced alignment of the recording |
| `src/the-elements.mp3` | The recording the cues were aligned to |
| `icons/`, `screenshots/` | App icons and the screenshots shown in install dialogs |
| `vendor/` | Three.js r147 and the Figtree font, so the build needs no network |
| `tools/build.py` | Builds `docs/` (the installable app) and `dist/The Elements 3D.html` (offline single file) |
| `docs/` | The built app. Serve this folder. |

## Build

```
python3 tools/build.py
```

Edit `src/app.html`, then rebuild. Each build gives the service worker a new cache name, so installed copies pick up the change and show a "new version is ready" notice.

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
- Emission lines: NIST Handbook of Basic Atomic Spectroscopic Data, strongest lines between 380 and 780 nm, neutral atom unless marked.
- Three.js r147 (MIT, `vendor/three/LICENSE`). Figtree font (SIL Open Font License).
- Song: words and music by Tom Lehrer, who released his songs, and the performing and recording rights to them, into the public domain in 2020 and 2022. The recording is the track from *The Remains of Tom Lehrer* (2000).
