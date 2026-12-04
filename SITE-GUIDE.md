# How akpk.me works

A one-page guide to the website: where each part lives, how to change it,
and what to do if something breaks. No passwords or secret keys are stored here.

## Where everything lives

| Part | Service | Where to manage it |
|---|---|---|
| Website files and blog posts | GitHub | https://github.com/akpk-in/AKPK.me |
| Hosting (what visitors see) | Firebase, project `akpk-website` (free Spark plan) | https://console.firebase.google.com → AKPK-Website → Hosting |
| Domain `akpk.me` | GoDaddy | GoDaddy → My Products → akpk.me → DNS |
| Contact form | Web3Forms (messages go to the personal Gmail) | https://web3forms.com |
| Booking calendar | Google Calendar appointment schedule | https://calendar.google.com → Booking pages |
| Search listing | Google Search Console, domain property `akpk.me` | https://search.google.com/search-console |

Addresses: https://akpk.me (main), https://www.akpk.me, and the Firebase
backup address https://akpk-website.web.app all show the same site.

## How updates go live

Every change saved to the `main` branch on GitHub is published automatically
(GitHub Actions → "Deploy to Firebase Hosting", about 1–2 minutes). The deploy
also builds the blog, the sitemap and the 404 page.

- **Ask a developer or assistant:** give them access to the GitHub repository
  `akpk-in/AKPK.me` and describe the change, or send the text of a blog post.
- **Write a blog post yourself:** see `posts/README.md`.
- **Edit the page yourself:** `public/index.html`. Most content (articles,
  talks, career, themes, profile links, consent scenarios, booking link,
  contact-form key) is in the block marked `CONTENT: edit here` near the end.

## Files

| Path | What it is |
|---|---|
| `public/index.html` | The whole home page (content, design, interactive parts) |
| `public/photo.jpg`, `public/avatar.jpg`, `public/og.jpg` | About photo, round portrait, link-preview image |
| `posts/*.md` | Blog posts (one file each) |
| `tools/build_blog.py` | Turns posts into blog pages, RSS, sitemap and the 404 page |
| `.github/workflows/firebase-hosting-merge.yml` | Automatic publishing |
| `firebase.json`, `.firebaserc` | Firebase settings |

## DNS records at GoDaddy (do not delete)

| Type | Name | Value | Purpose |
|---|---|---|---|
| A | @ | 199.36.158.100 | Points akpk.me to Firebase |
| TXT | @ | hosting-site=akpk-website | Firebase ownership check |
| TXT | @ | google-site-verification=… | Search Console ownership check |
| CNAME | www | akpk.me | www.akpk.me |
| MX, TXT (v=spf1…), TXT _dmarc, CNAMEs for email, SRV | — | GoDaddy email | Email for @akpk.me |

If GoDaddy ever offers to "connect" a service automatically, check that it
will not remove the email records above.

## Things to keep current

- **Domain renewal:** keep auto-renew on for akpk.me in GoDaddy. If the
  domain expires, the site goes offline.
- **Firebase:** stay on the free Spark plan; the site needs nothing more.
- **Deploy key:** the GitHub secret `FIREBASE_SERVICE_ACCOUNT_AKPK_WEBSITE`
  lets GitHub publish to Firebase. If publishing ever fails with a
  permission error, create a new key (Google Cloud → IAM → Service accounts →
  github-deploy → Keys) and paste it into that GitHub secret.
- **GitHub privacy:** Settings → Emails → keep "Keep my email addresses
  private" on.

## If something goes wrong

- **A change broke the site:** Firebase → Hosting → Release history →
  pick the previous release → Rollback. It is back in seconds.
- **A change did not appear:** check GitHub → Actions. A red ✗ means the
  publish failed; open it to see why. Then refresh the site with Ctrl+Shift+R.
- **Contact form stops sending:** check the access key in Web3Forms matches
  `CONTACT.personal` in `public/index.html`.
- **Calendar not showing:** the "Choose a time" button still opens the
  booking page; update `BOOKING` in `public/index.html` if the booking page
  was replaced.
