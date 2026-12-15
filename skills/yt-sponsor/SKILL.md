---
name: yt-sponsor
description: >-
  Land a brand deal: a one-page media kit, a rate card worked out from the
  channel's own numbers, and a cold pitch email to a specific sponsor. Use for
  "sponsorship", "brand deal", "media kit", "how much should I charge",
  "pitch a sponsor", "a brand emailed me".
---

# yt-sponsor

Most small channels undercharge because they guess, and most pitches fail because they are about
the creator instead of the sponsor's customer. This skill fixes both: the price comes from the
channel's real numbers, and the pitch is written about the audience the brand wants to reach.

## Before you write

1. Read `~/.claude/youtube/voice.md` if it exists. That is the user's voice profile: how they talk
   on camera, the words they never use, who they are talking to, what they will not claim. If it
   does not exist, ask for **three of their own videos**, read or transcribe them, infer the voice,
   and write the file.
2. Never invent a number, a result or a source. If a figure would strengthen it and you do not have
   one, ask for it or write the line without it.

## Ask for these first

- Views on each of the last 10 long-form videos (the creator reads them off Studio). Not the
  channel average, not the best one.
- The audience: top countries, age band, and what the comments say people do for a living.
- The CPM range they want to quote at. If they do not know, tell them to look at what comparable
  creators in their niche publicly disclose, and to start at the low end of that. Do not supply a
  figure yourself.
- The sponsor, if there is one in mind, and what that company sells.

## The rate card

Run the tool with the creator's numbers:

```bash
python3 skills/yt-sponsor/ratecard.py --views 1200,950,3100,870,1400,1100,990,2050,1300,1000 --cpm 20-35
```

It uses the **median** of recent videos, not the mean, so one viral outlier does not set a price the
next video cannot deliver. It prints a dedicated-video price, an integration (60 to 90 seconds) and
a mention, each as a low to high range. Quote the range, then negotiate from the top.

## The media kit

One page. Paste-ready Markdown the creator can export to PDF:

1. One line on who the channel is for, in the words from voice.md.
2. The median views per video, the upload cadence, and the audience facts they gave you.
3. Two or three past videos that fit this sponsor's category, with their real view counts.
4. The rate card.
5. Contact line, left as a placeholder for the creator to fill in.

## The pitch

Under 150 words. The subject line names the sponsor's customer, not the channel. Paragraph one: who
watches and why that is the sponsor's buyer. Paragraph two: one specific video idea where the
product fits naturally. Paragraph three: the price range and one clear next step. No attachments in
a first email; offer the media kit on reply.

## The rules that keep the channel safe

- Every paid placement must be disclosed. In YouTube Studio tick the "paid promotion" box, and say
  it out loud in the video. Point the creator to YouTube's paid product placement policy and their
  local advertising rules (the FTC in the US, the ASA in the UK) instead of summarising the law.
- Never promise a number of views. Promise the format, the length and the date.
- Get the deal in writing: deliverables, dates, usage rights, payment terms, and what happens if
  the video is late.

## The gate

Nothing here sends an email or signs anything. Every output ends in a block the user copies, and
the last line of every run is the question: **send it, or change it?**
