# NevOS official website
**Freedom you can trust.**

Published through GitHub Pages at https://nevos.soroush-saki.com. The site uses static HTML, CSS and JavaScript with no runtime framework, external fonts or backend.

## Maintenance
- Project contact, roadmap, ecosystem data, releases and mirrors: `data/project.json`.
- Page content and reusable navigation/footer: `scripts/build.py`.
- Styling and browser preferences/navigation: `assets/site.css`, `assets/site.js`.
- Existing nature-inspired visual identity and DM Sans assets: `assets/`.

Rebuild the checked-in pages with Python 3 (standard library only), then preview:
```sh
python3 scripts/build.py
python3 -m http.server 8000
```
Open http://localhost:8000. Commit the generated HTML, sitemap and updated source together. Keep the existing `CNAME` and `.nojekyll`.

The release list is intentionally empty until a verified public ISO is ready. Each release record requires `version`, `architecture`, `size`, `channel`, `sha256`, `signature_url`, `notes_url` and `url`. Mirrors require `name`, `region`, `status` and `url`. Review download/archive notes and other release-related copy when the first public version is published. Do not add unverified partners, download URLs, availability or security claims.

DM Sans is distributed under the SIL Open Font License; see `assets/OFL-DM-Sans.txt`.
