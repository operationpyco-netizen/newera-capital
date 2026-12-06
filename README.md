# Newera Capital Enterprise LLC — website

Single-file static site: `index.html` (no build step, no external assets).

## Preview locally

```bash
cd /root/.buddy/work/newera-capital
python3 -m http.server 8080
# open http://127.0.0.1:8080 on the phone
```

Brand sheet: http://127.0.0.1:8080/brand.html

## Brand

- `assets/logo-mark.svg` — tile mark (app icon style)
- `assets/logo-mark-transparent.svg` — mark for dark backgrounds
- `assets/logo-mark-ink.svg` — mark for light backgrounds
- `assets/logo-lockup-dark.svg` / `logo-lockup-light.svg` — horizontal lockup
- `assets/favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`, `icon-512.png`
- `assets/og-image.jpg` — 1200×630 social share card

The mark: three ascending bars — two in paper, the tallest in red with a soft neon glow, crossed by
a rising line and a hot dot. Fire red `#ff3415` (glow `#ff8a5c`), ink `#0b0f14`, paper `#f4f1ea`. The site's accent
colour is the same red; text on red is ink, never paper. Serif for names, sans for labels.

## Photography

All photos are from Pexels (Pexels License: free for commercial use, no attribution required).

- `assets/la-skyline.webp` — Pexels #35291216
- `assets/boardroom.webp` — Pexels #2976970
- `assets/engineering.webp` — Pexels #3861951

Swap any of them by replacing the file with the same name and aspect (skyline 21:9, boardroom 3:2,
engineering 3:2), or ask and I'll redo the crops.

## Before going live, fill in

- Phone number (optional, add to header/contact)
- Registered city / country and any legal address you want shown
- Real service descriptions if they differ from the drafts
- Social links (LinkedIn etc.) in the footer

Do not add: fake client logos, invented statistics, testimonials you don't have, or office
addresses you don't occupy.

## Deploy

Free options, in order of least effort:

1. **GitHub Pages** — create a repo, push these files, Settings → Pages → deploy from `main` / root.
   Site lives at `https://<user>.github.io/<repo>/`.
2. **Netlify Drop** — drag the folder onto https://app.netlify.com/drop, connect a custom domain later.
3. **Cloudflare Pages** — connect the GitHub repo, no build command, output directory `/`.

Custom domain: buy one (e.g. neweracapital.com), point it at the host, and update the
`mailto:` address to a domain email if you set one up.
