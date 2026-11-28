# Deployment readiness checklist

## Executive summary
- Final hardening/polish work is complete on `develop`.
- No production deployment and no merge into `main` has been performed.
- The site is ready for review; confirm the production hostname before deploying.

## Changed files and commits
- `nfc_website/settings.py` — tightened `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`; `eb4cab5`.
- `catalog/forms.py`, `catalog/static/catalog/js/catalog.js`, `catalog/templates/catalog/includes/navbar.html`, `catalog/templates/catalog/includes/footer.html` — accessibility polish; `06a8df1`.
- `catalog/static/catalog/images/` — compressed largest homepage assets and removed unused legacy images; `710e3ee`.
- `catalog/migrations/0005_alter_category_options_alter_contactmessage_options_and_more.py` — state-only migration; `d6fb5d2`.
- `DEPLOY_CHECKLIST.md` — this file; final commit to follow.

Earlier completed work on this branch includes the Phase 5 page/SEO/contact/admin/error-page changes and the homepage category tile fix ending at `4fd239f`.

## Verification performed
- `python manage.py check` — clean.
- `DEBUG=False python manage.py check --deploy` — clean.
- `python manage.py makemigrations --check --dry-run` — `No changes detected`.
- Full suite: 72 tests passed.
- Migration `0005` showed `-- (no-op)` for all four operations in `sqlmigrate`; applied successfully to a copy of the local database before tests.
- `collectstatic --noinput` into a temporary directory with manifest storage: 185 files copied, 761 post-processed.
- Browser journey at `360px` and `1440px`: home, category, product, search, contact, quote submit, contact submit — all passed.
- Accessibility audit across home, list, category, search, detail, about, contact, privacy, terms, and browser 404: one `h1` per page, no heading skips, no missing labels or alt text, skip link present, no inline styles, lightbox focus trap works.
- Token contrast checks pass AA. Automated contrast flags are false positives caused by transparent/gradient backgrounds.
- Homepage network weight reduced from `1172 KB` to `982 KB`.

## Issues found and fixed
- Stale dev server served pre-polish HTML; restarted from current code and re-ran audits.
- Honeypot field had no accessible name; added `aria-label="Leave this field empty"`.
- Catalog card stagger used runtime inline styles; replaced with `.is-visible` class.
- Navbar/footer logos lacked dimensions; added `height` attributes.
- Oversized product images and legacy unreferenced images bloated static assets; compressed/removed them.

## Deployment readiness
- Ready for review on `develop`.
- Confirm whether production is `django-nfc.onrender.com`, `nfcindustrial.com`, or both. Current settings allow both named hosts plus dynamic `RENDER_EXTERNAL_HOSTNAME`.
- Set production `DEBUG=False`, `SECRET_KEY`, `DATABASE_URL`, and email settings in the deployment environment.
- Do not merge into `main` or deploy until the hostname is confirmed and review is complete.

## Preview URLs
- Local home: `http://127.0.0.1:8123/`
- Products: `http://127.0.0.1:8123/products/`
- Stop cocks category: `http://127.0.0.1:8123/category/stop-cocks/`
- Product detail: `http://127.0.0.1:8123/product/15mm-rb-bip-tap-hu/`
- Contact: `http://127.0.0.1:8123/contact/`
- Search: `http://127.0.0.1:8123/search/?q=tap`

## Final commit message
- `docs: add deployment readiness checklist`

## Final status
- Complete on `develop`; not merged, not deployed; awaiting user review.
