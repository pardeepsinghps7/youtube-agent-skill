---
name: yt-repurpose
description: >-
  Turn one finished YouTube video into a newsletter, a blog post, social
  posts and a community post, all in the creator's voice and all pointing
  back to the video. Use for "repurpose this video", "turn this into a blog
  post", "newsletter from my video", "posts for LinkedIn or X".
---

# yt-repurpose

A video that took a week to make should not live in one place. This skill takes the transcript of a
finished video and writes the versions that send people back to it, and grow an audience the
creator owns (an email list) instead of renting one.

## Before you write

1. Read `~/.claude/youtube/voice.md` if it exists. That is the user's voice profile: how they talk
   on camera, the words they never use, who they are talking to, what they will not claim. If it
   does not exist, ask for **three of their own videos**, read or transcribe them, infer the voice,
   and write the file.
2. Never invent a number, a result or a source. If a figure would strengthen it and you do not have
   one, ask for it or write the line without it.

## Ask for these first

- The transcript (an .srt, .vtt or pasted text) and the video's title and link.
- Which outputs they want. Default: one newsletter, one blog post, three short social posts, one
  YouTube community post.
- Where each one goes, so the length and format fit (for example, LinkedIn, X, Threads, Substack).

## The outputs

- **Newsletter (300 to 500 words).** One idea from the video, told as a short story, ending with the
  link. Subject line under 50 characters.
- **Blog post (800 to 1,500 words).** Structured with headings that match what people search for
  (use `/yt-seo` for the queries). Embed the video near the top. Not a transcript dump: cut the
  spoken filler and rewrite for reading.
- **Social posts.** Each one stands alone: one specific point, one line that earns the click, the
  link last. No hashtag walls.
- **Community post.** A question or poll that comes from the video's main point, so the replies
  feed the next video idea.

## Rules

- Every output must say only what the video says. No new claims, numbers or sources.
- Keep the creator's words from voice.md. If a line sounds like a press release, rewrite it.
- If the video was sponsored, keep the disclosure on every version that mentions the sponsor.

## The gate

Nothing here posts anywhere. Every output ends in a block the user copies, and the last line of
every run is the question: **post it, or change it?**
