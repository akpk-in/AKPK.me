# Arun Kumar P K: personal website

**Start here: [SITE-GUIDE.md](SITE-GUIDE.md)** explains where every part of the site lives, how updates go live, and what to do if something breaks.

The site lives in `public/`. Every push to `main` can deploy automatically to Firebase Hosting once GitHub is connected (see *Automatic deploys* below).

A single static page. No build step, no dependencies. Open `index.html` in a browser to preview it.

## Files

- `index.html`: the whole site: content, styles and the interactive features (methods diagram, consent explorer, LLM demo, work map, career timeline, search, dark mode)
- `README.md`: this guide (you don't need to upload it, but it does no harm)

## Common edits (open public/index.html in any text editor)

Most content lives in one block near the bottom of index.html, under the comment `CONTENT: edit here`. Changing it there updates the map, search, writing list, talks and timeline together.

- **Add Google Scholar, ORCID or GitHub:** find `PROFILES` and paste the address between the quotes, e.g. `{ name: 'Google Scholar', url: 'https://scholar.google.com/citations?user=...' }`. Empty ones stay hidden.
- **Link an article:** find the article in `WORK` and put its address in `url: ''`, e.g. `url: 'https://thewire.in/...'`. The title becomes clickable.
- **Add an article or talk:** copy a line in `WORK`, change `kind`, `year`, `t` (title), `m` (venue) and `th` (themes, from the `THEMES` list).
- **Add a job:** copy a line in `CAREER`. `s` and `e` are start and end years with decimals (2026.5 = July 2026); `e: null` means ongoing.
- **Change the methods diagram in the opening section:** edit `VENN`. `m` lists the methods (`f` fieldwork, `c` computation, `r` critical theory); `x` and `y` place the dot.
- **Change the consent scenarios or the LLM demo:** edit `USES` or `LLM` in the same block.
- **Add your photo:** put a square-ish `photo.jpg` in this folder. Find the line `<div class="photo" aria-hidden="true">Photo</div>` and replace it with `<img class="photo" src="photo.jpg" alt="Arun Kumar P K">`.

Keep the quote marks and commas as they are; if the page goes blank after an edit, a missing comma or quote is the usual cause.

After editing, upload the folder again the same way you deployed it.

## Option A: Netlify Drop (fastest, no account needed to start)

1. Go to https://app.netlify.com/drop
2. Drag the whole `arun-site` folder onto the page.
3. You get a live URL like `https://random-name.netlify.app` within seconds.
4. Create a free account when prompted (otherwise the site expires after an hour), then in **Site configuration → Change site name** pick something like `arunkumarpk`.
5. To update later: open the site in Netlify → **Deploys** → drag the folder in again.

## Option B: GitHub Pages (free, good if you'll update it often)

1. Create a free account at https://github.com
2. Click **New repository**. Name it `<your-username>.github.io` (e.g. `akpk.github.io`), set it Public, and create it.
3. Click **uploading an existing file**, drag in `index.html` (and `photo.jpg` if you have one), then **Commit changes**.
4. Go to **Settings → Pages**. Under *Build and deployment*, choose **Deploy from a branch**, branch `main`, folder `/ (root)`, **Save**.
5. After a minute or two the site is live at `https://<your-username>.github.io`.
6. To update: open `index.html` in the repository, click the pencil icon, edit, **Commit changes**.

## Option C: Cloudflare Pages

1. Sign up at https://dash.cloudflare.com → **Workers & Pages → Create → Pages → Upload assets**.
2. Name the project, drag in the folder, **Deploy**. You get `https://<name>.pages.dev`.

## Custom domain (optional, e.g. arunkumarpk.in)

1. Buy a domain from a registrar (Namecheap, GoDaddy, Cloudflare, BigRock, etc.), usually ₹500–1,000/year for `.in`.
2. In your host, add the domain:
   - Netlify: **Domain management → Add a domain**
   - GitHub Pages: **Settings → Pages → Custom domain**
   - Cloudflare Pages: **Custom domains → Set up a domain**
3. The host shows the DNS records to add (a CNAME, and for a bare domain an A/ALIAS record). Add them in your registrar's DNS settings.
4. Wait for DNS to update (minutes to a few hours). HTTPS is turned on automatically by all three hosts.

## Before you go live

- Check that you're happy for both email addresses to be public (spammers scrape sites). You can delete either block in the Contact section.
- Add links to your articles so visitors can read them.


## Automatic deploys (Firebase + GitHub)

Run once in Google Cloud Shell, after `firebase login`:

```
git clone https://github.com/akpk-in/AKPK.me
cd AKPK.me
firebase init hosting:github
```

This adds a GitHub Actions workflow so that every push to `main` publishes `public/` to Firebase Hosting.
