# NevOS official website
**Freedom you can trust.**

Hosted on GitHub Pages at https://nevos.soroush-saki.com. Static HTML, CSS and JavaScript; no external fonts, tracking scripts or backend.

## Structure
Five primary pages: Home (logo), Discover, Support, About and Download. Technical documentation, development, community, security and infrastructure remain accessible through contextual links and the footer. Prior Experience and Ecosystem URLs remain available and point visitors to Discover.

## Maintenance
- Project information, ecosystem, roadmap, releases and mirrors: `data/project.json`.
- Shared navigation, content and page generation: `scripts/build.py`.
- CSS, theme and topic search: `assets/site.css`, `assets/site.js`.
- Nature imagery: original Nev Horizon wallpaper and generated editorial concept images (`workspace.webp`, `flow.webp`, `shadow.webp`, `flight.webp`). These are illustrative, not OS screenshots.
- DM Sans is distributed under SIL OFL; see `assets/OFL-DM-Sans.txt`.

Build and validate with Python 3 (no external packages):
```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8000
```
Commit source and built files together. Preserve `CNAME` and `.nojekyll`.

Releases remain empty until official ISO validation. Release records need version, architecture, size, channel, sha256, signature_url, notes_url and url; mirrors need name, region, status and url. Review release copy when publishing real artifacts. Do not present planned features, unverified claims, partners or mirrors as available.
