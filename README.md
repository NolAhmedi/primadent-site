# PrimaDent website

Static Albanian/English site. No database, plugins or third-party scripts.

```sh
python3 build.py          # builds dist/
python3 -m unittest       # checks links, images and redirects
python3 -m http.server -d dist 8000
```

Edit clinic details, services and team in `content.py`, then rebuild.
Fonts (Bodoni Moda, Figtree; SIL Open Font License) are self-hosted in `src/fonts`.

## Before going live (clinic must confirm)

- [ ] Address: the old site shows both Arbëri and Ulpiana. This uses Arbëri.
- [ ] Opening hours, including what happens on holidays.
- [ ] All three phone numbers, and that `+383 44 127 778` has WhatsApp.
- [ ] Who reads `info@primadent-ks.com` and WhatsApp, and how fast they reply.
- [ ] Team list, titles, biographies, and consent to use every photo (including the group photo).
- [ ] CEREC, 3D CBCT, Digital Smile Design and nitrous sedation are still offered.
- [ ] Interior photos still show the current premises (taken from the old site, 2020).
- [ ] The patient shown in the treatment photo has consented.
- [ ] Services, implant brands and aftercare text, reviewed by a dentist.
- [ ] Short biographies for the three dentists who have none.
- [ ] Albanian and English wording, reviewed by a native speaker.
- [ ] Privacy page, reviewed against Kosovo Law 06/L-082.
- [ ] Rights to the photos (EXIF credits a photographer on some).

## Deploying

Use Cloudflare Pages or Netlify: build command `python3 build.py`, output `dist`.
Both apply `_redirects` and `_headers`; GitHub Pages applies neither.

When switching the domain, change only the web (A/CNAME) records. Leave MX and
other mail records alone, or clinic email will stop. Keep a full backup of the
WordPress site, and keep it running until the new one is verified.

## Not included

Online booking with a live calendar, a content editor, and before/after cases
(these need written patient consent).
