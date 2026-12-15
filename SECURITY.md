# Security

## What this pack can and cannot do

- **No network access.** None of the seven Python tools opens a network connection, and none of
  them runs other programs. They read the local file you pass them and print a report.
- **No credentials.** Nothing asks for, stores or sends a YouTube login, an API key or a token.
- **Nothing publishes.** Every skill ends in text you copy. Uploading, posting, emailing and
  signing deals are always done by you.
- **Bounded input.** Each tool refuses files over 25 MB (1 MB for `ratecard.py`), checks that a
  path is a regular file, and exits with a short `error:` message (exit code 2) on bad input
  instead of a stack trace.
- **Standard library only.** No third-party packages, so there is no dependency supply chain to
  attack. Run the tools with `python3 -I` if you want Python to ignore the current folder and
  environment variables as well.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Use GitHub's private
"Report a vulnerability" button on this repository's **Security** tab, and include the steps to
reproduce it. You will get a reply within 7 days.

## Supported versions

Only the latest release on `main` gets fixes.
