# Security Policy

## Supported versions

Only the newest version of GAMGUI gets security fixes.

| Version | Supported |
| ------- | --------- |
| [Newest release](https://github.com/GuruGabe/GAM-GUI-Overlay/releases/latest) | Yes |
| Any older version | No - please update |

How to update: see
[Updating GAMGUI and GAM](https://github.com/GuruGabe/GAM-GUI-Overlay/wiki/Update-GAMGUI-and-GAM)
in the manual.

## Reporting a security problem

**Please do not report security problems in a public issue or discussion.**

Report them privately on GitHub:

1. Open [Report a vulnerability](https://github.com/GuruGabe/GAM-GUI-Overlay/security/advisories/new)
   (you need a GitHub account), or go to this page's **Security** tab and click
   **Report a vulnerability**.
2. Describe the problem. These help the most:
   - the GAMGUI version, and whether it is the desktop or the browser version
   - your operating system and GAM version
   - the steps that show the problem, and what someone could do with it
3. **Leave out anything private:** passwords, tokens, the files `client_secrets.json`,
   `oauth2.txt` and `oauth2service.json`, and the names or addresses of real users.
   Use made-up ones such as `pat@example.com`.

Only you and the maintainer of GAMGUI can see the report. Answers come in the same
place. When a problem is confirmed, the fix goes into a new release and its release
notes.

## What belongs here

- **GAMGUI itself:** the desktop version, the browser version, the installers and the
  updater.
- **Not GAM.** GAMGUI runs [GAM](https://github.com/GAM-team/GAM), which is a separate
  project. Please report security problems in GAM to that project.

Other problems and ideas are welcome as normal
[issues](https://github.com/GuruGabe/GAM-GUI-Overlay/issues).

More about using GAMGUI safely:
[Safety and security](https://github.com/GuruGabe/GAM-GUI-Overlay/wiki/Safety-and-Security)
in the manual.
