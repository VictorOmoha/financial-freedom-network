# Financial Freedom Network

Lead-generation website for Financial Freedom Network (life insurance and annuities in North Carolina, Maryland and Texas). Built by Omoha Solutions.

Live: https://financial-freedom-network.vercel.app

## What it does

- Coverage calculator (life insurance need, final expense cost, retirement income gap) that leads into a quote
- 3-step quote form on every page, with consent checkbox, honeypot and rate limiting
- Product pages (IUL, Final Expense, Annuities) and state pages (NC, MD, TX) for search
- Every lead is emailed to the agent with a quality tag, the traffic source and campaign (UTM) details
- `/quote` landing page and a QR code (`marketing/`) for flyers and social bios

## Structure

```
build.py            Page generator. Writes every page into public/
site-config.js      Site settings (phone number)
styles.css, app.js  Source styles and scripts, copied into public/ by build.py
privacy-body.html   Privacy policy content
images/, fonts/     Photos, social share images and self-hosted fonts
api/lead.js         Vercel serverless function that validates and forwards leads
marketing/          QR code (PNG and SVG) pointing to /quote?utm_source=qr
public/             Built site (what Vercel serves)
vercel.json         Output directory, clean URLs and headers
```

## Design

Quiet and editorial: white, near-black and stone, with one rust accent. Headlines are Newsreader (light), labels are Instrument Sans, both self-hosted.

- Colors and type are the variables at the top of `styles.css`
- Photos do the work: `studio()` in `build.py` lights the cut-out portrait (`images/yemi-cutout.webp`) against a dark background
- Each product has a small drawing that shows how it works: `fig_iul`, `fig_fe`, `fig_ann`. The fine-line sunrise is `rays()`
- Motion uses transform and opacity only, with no scroll listeners, so scrolling stays smooth. Add `class="ws"` with `words()` to bring a heading in word by word, `class="rv"` to fade something up once, or `data-play` to replay a drawing each time it comes into view
- The black opening shows once per visit, on the home page only
- Visitors who ask for reduced motion get a still version of every page

## Build

```
python3 build.py
```

Then deploy the folder to Vercel with `public` as the output directory and no framework preset.

## Required environment variable

The lead recipient is not in the code. Set this in the Vercel project (Settings, Environment Variables):

```
LEAD_TO=<the agent's email address>
```

Without it, the lead function returns a generic error and no leads are delivered.

Leads are forwarded through FormSubmit. The first submission sends a one-time activation email to the `LEAD_TO` address, and that link must be clicked before leads arrive.

## Phone number

Put the number in `PHONE` inside `site-config.js`. While it is empty, every call button stays hidden. Run `build.py` afterwards so the number also goes into the search data, then redeploy.

## Adding the custom domain

1. Add the domain to the Vercel project (Settings, Domains) and update DNS as Vercel shows.
2. Set `SITE_URL` at the top of `build.py` (or as an environment variable) to the new address.
3. Run `build.py` so canonical links, the sitemap and social tags use the new domain.
4. Regenerate the QR code for the new address and redeploy.

## Campaign links

Add `?utm_source=facebook`, `instagram` or `qr` (plus `utm_medium` and `utm_campaign` if wanted) to any page link. The source shows up in each lead email.
