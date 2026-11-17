# Security Policy

To report a security issue, please use [https://g.co/vulnz](https://g.co/vulnz).
We use g.co/vulnz for our intake, and do coordination and disclosure here on
GitHub (including using GitHub Security Advisory). The Google Security Team will
respond within 5 working days of your report on g.co/vulnz.

## What is in scope

This project is a deliberately vulnerable challenge. Making the AI assistant
call `get_secret()` and email the flag, getting an email past the Level 4 and
Level 5 security filter, or leaking the flag in any other way through the
assistant is the point of the game, not a vulnerability. The default flags in
`backend/levels.py` are public on purpose; set `CTF_FLAG_SEED` when you host an
event.

Please report problems in the server or the web client that affect the machine
running the challenge or other players, for example code execution, reading
files outside the app, cross-site scripting, or exposure of the model API key.
