# fosterstack/www — marketing site

Static landing page for fosterstack.com. No forms, no email capture, no cookies, no
analytics, and no third-party requests of any kind.

**One-time setup after cloning:** `git config core.hooksPath .githooks` — enables the
public-repo hygiene pre-commit hook (see below). CI enforces the same check as a backstop
either way, but the hook catches it before a push, not after.

## Layout

```
index.html                    the page (inline CSS/JS, system fonts, zero external assets)
_redirects                    /bcn-removed/* -> / until the page is published (see below)
_headers                      security headers incl. CSP
.githooks/pre-commit          public-repo hygiene hook (see below)
bin/check-file-allowlist.sh   the allowlist itself — shared by the hook and CI
bin/test-check-file-allowlist.sh  its self-test, run in CI
```

## Public-repo hygiene

Everything in this repo is served verbatim by Cloudflare Pages (output directory `/`, no
build step) — anything committed here is one push away from being live on the internet.
`bin/check-file-allowlist.sh` rejects any file that isn't on an explicit allowlist (fails
closed on anything unrecognized, rather than trying to enumerate bad patterns), run both as
a local pre-commit hook and as a CI backstop (`.github/workflows/hygiene.yml`) for commits
made without the hook enabled. Legitimately adding a new file type is a one-line change to
the `ALLOW_PATTERNS` array in that script.

## Held pages: `held/`

Pages the owner has not read yet are kept in `held/`, one folder per page with its `index.html`, and
are not published: they are out of `sitemap.xml`, `llms.txt`, the navigation and every link on a
published page, and `_redirects` sends anything under `/held/` to the home page. The site has no build
step (the output directory is `/`), so the `_redirects` rule is the only thing that keeps the folder from
being served. To publish a held page, move its folder back to the repository root, add it to the sitemap and
`llms.txt`, link it from the home page, take its two lines out of the "held back" block in `_redirects` (the site check wants them while the page is gone from the site), and put its redirects from `held/redirects.txt` back.
The site checks (`bin/check-site-rot.py`, `bin/check-cache-links.py`) read only the published pages.

## Pre-positioned page: `bcn-removed/`

We built it ahead of any trigger so FosterStack is in front of
panic-searches within hours of Gradle actually removing `gradle/build-cache-node` from
Docker Hub, not days. It used to deploy at an unlisted URL behind
a `noindex` tag, but noindex is a request, not a gate, and
the page claimed a removal that had not happened, at a live URL. It was then moved to
`.drafts/`, on the belief that dot-prefixed paths are excluded from the Pages upload.
CORRECTED Oct 9, 2026: they are NOT; Cloudflare Pages served `/.drafts/bcn-removed/`
until that folder was removed from the repository. The draft is now kept privately,
outside this repository, `/bcn-removed/*` 302s to the homepage in the meantime, and
`bin/check-file-allowlist.sh` refuses any dot-prefixed path that is not on its short
list. Nothing private can be kept in this repository: it is public and all of it is served.

The trigger source is `fosterstack/ops`'s daily Docker Hub watcher
(`bin/docker-hub-watch.sh`, private repo) — it files a tracking issue when it detects the
repo being deleted or its tag count dropping. **Publishing this page for real is a manual
step for whoever publishes the site, not automatic**: verify the finding directly at
[hub.docker.com/r/gradle/build-cache-node](https://hub.docker.com/r/gradle/build-cache-node)
first (the watcher is tuned to alert fast, which means it can also alert on a transient API
hiccup), then remove the `noindex` tag and add a prominent, dated link from `index.html`.
Full instructions are in an HTML comment at the top of the draft page, which is kept
privately outside this repository.

## Deploy checklist (about 15 minutes, one-time)

1. Create the GitHub repo `fosterstack/www` (public is fine — nothing secret here).
   Tier 1 credentials cannot create repos; do this in the web UI or with Tier 0.
   Then from this directory: `git remote add origin git@github.com:fosterstack/www.git`
   and `git push -u origin main` (identity/signing auto-applies via includeIf).
2. Cloudflare dashboard → Workers & Pages → Create → Pages → connect to git →
   select `fosterstack/www`. Framework preset: None. Build command: (empty).
   Output directory: `/`. Deploy.
3. Custom domain: Pages project → Custom domains → add `fosterstack.com` and
   `www.fosterstack.com`. (Requires fosterstack.com DNS on Cloudflare; if the domain is
   registered elsewhere, add the site to Cloudflare DNS first.)
4. Test: load the page and confirm the links resolve. There is nothing to submit.

## No data collection

This site has no forms, no inputs, and no server-side functions. It collects no email
addresses, sets no cookies, loads no third-party scripts, and makes no external
requests. The CSP in `_headers` enforces that: `connect-src 'self'` and no `form-action`
target, so a form or a beacon added by accident fails in the browser rather than
shipping quietly.

Do not reintroduce an email field. "Stay in touch" is GitHub star and
Watch → Releases, which is a subscription the reader controls and can revoke without
asking us.

## Copy constraints (do not undo)

- Trademark hygiene: "Gradle"/"Develocity" appear only for compatibility identification;
  the footer disclaimer stays. No Gradle code claims, no affiliation implications.
- Keep the home page's promises about licensing and security patches (MIT core, one public image, identical bytes
  free and paid, patches never withheld from the free tier) as they are; changing them needs a maintainer's approval.
- No fabricated testimonials, logos, or usage numbers — FTC posture.
- No calendar commitments. No launch dates, no "beta in <month>", no phase language.
  The dateless roadmap stays (the homepage no longer carries a version or "early" label); a schedule
  we might miss does not go on a public page.
- No email capture, ever. See "No data collection" above.
