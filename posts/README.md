# How to publish a blog post

Every post is one file in this `posts` folder. When you save it on GitHub,
the site rebuilds and the post is live within about two minutes at
`/blog/<short-title>/`.

## Write it on GitHub
1. Open https://github.com/akpk-in/AKPK.me/new/main/posts
2. Name the file with the date and a short title, using hyphens:
   `2026-12-05-chatbots-and-antibiotics.md`
   (the part after the date becomes the web address)
3. Paste this template, fill it in, and click **Commit changes**:

```
---
title: Your title here
summary: One or two sentences. Shown in the blog list and in link previews.
tags: health, AI
lang: en
draft: false
---
First paragraph of your post.

## A subheading

More text. **Bold**, *italic*, [a link](https://example.org).

- a bullet
- another bullet

> A quotation.
```

- `lang: ml` for a Malayalam post (uses a Malayalam font).
- `draft: true` saves the file without publishing it.
- To edit a post later, open its file on GitHub, click the pencil, change it, and commit.
- To remove a post, delete its file (or set `draft: true`).

Images: upload them to `public/blog-images/` and use
`![Description of the image](/blog-images/file-name.jpg)`.
