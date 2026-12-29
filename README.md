# GAMGUI

**A friendly, point-and-click window for [GAM7](https://github.com/GAM-team/GAM) -
the free tool that lets you manage your whole Google Workspace faster than
clicking through the Admin console.**

GAMGUI turns common GAM tasks into simple fill-in-the-blank forms, shows you the
exact command it will run **before** it runs, and prints the results in the
window. You get GAM's power without memorizing any commands.

![License](https://img.shields.io/badge/license-Apache--2.0-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20source%3A%20macOS%2FLinux-informational)
![Python](https://img.shields.io/badge/python-3.10%2B-green)
![Dependencies](https://img.shields.io/badge/dependencies-none%20(standard%20library)-brightgreen)

**Manual:** [read it online](https://github.com/GuruGabe/GAM-GUI-Overlay/wiki) or [download it as a PDF](https://github.com/GuruGabe/GAM-GUI-Overlay/wiki/GAMGUI-Manual.pdf) -
installation, every window, step-by-step guides and every task explained. In the program: **Help > Manual**.

![GAMGUI main window](screenshot.png)

---

## New here? Start with this

**What is Google Workspace administration?** If your school or organization uses
Gmail, Google Drive, Chromebooks, Classroom, or Google Groups, an administrator
manages all of it (accounts, passwords, sharing, devices) from the Google Admin
console in a web browser. That works, but doing the same thing for hundreds of
people - one click at a time - is slow and error-prone.

**What is GAM?** [GAM](https://github.com/GAM-team/GAM/wiki) (Google Apps
Manager) is a free, open-source tool that talks directly to Google and does
those admin jobs in seconds. Reset 500 passwords, move a graduating class's
Chromebooks, or delete a phishing email from every mailbox in your organization -
things that take hours in the console take one command in GAM.

**So what's the catch?** GAM is a *command-line* tool. You type text commands
like `gam create user jsmith@school.org firstname John lastname Smith`. That
scares off a lot of people who would otherwise love what it can do.

**That's what GAMGUI fixes.** GAMGUI puts a normal windowed program on top of
GAM. You pick a task from a list, fill in a couple of boxes, and click **Run**.
GAMGUI writes the correct GAM command for you, shows it to you, runs it, and
displays the result. You learn GAM by *seeing* the commands it builds - or you
never have to look at them at all.

> [!IMPORTANT]
> **GAMGUI does not replace GAM - it drives it.** You still need GAM installed
> and connected to your Google Workspace on the computer (a one-time setup,
> linked below). GAMGUI stores no passwords of its own; it simply runs *your*
> GAM. If GAM isn't set up yet, GAMGUI will open but can't do anything.

---

## What can you actually do with it?

Here are real jobs GAMGUI makes easy. Each links to the matching GAM
documentation if you want to go deeper.

### Manage people (accounts)

![Managing user accounts in GAMGUI](docs/img/people.png)

- **Onboard a new employee or student:** create the account, set a password,
  put it in the right group/department.
- **Offboard someone who left:** suspend the account, reset the password, sign
  them out everywhere, and hand their email/files to a manager.
- **Find accounts to clean up (2.70):** **Users -> Deprovision candidates**
  lists every suspended or archived account with the date it was turned off -
  pick "for more than 30 / 90 / 180 days, 1 or 2 years".
- **Staff departure hand-off (one run):** **Users -> Staff departure hand-off**
  gives the person taking over access to the old mailbox and calendar,
  forwards new mail to them, sets an auto-reply, and transfers every Drive
  file. It can also remove the old account from all groups. Each step can be
  switched off, and the preview shows every GAM command before you type
  HANDOFF to run it. Then choose what happens to the old account:
  - **Kept ACTIVE but locked** (new random password, signed out, app passwords
    / backup codes / POP-IMAP removed). Forwarding and the auto-reply keep working, but
    it still uses a license.
  - **Suspended.** Google blocks new mail to a suspended account, so
    forwarding and the auto-reply stop working. GAMGUI warns you if you pick
    this with forwarding on.
  - **Put back the way it was.**

  A suspended or archived account is switched on only for the steps that need
  it. If the run stops part-way, the account is put back as it was.

  ![The Staff departure hand-off in GAMGUI](docs/img/handoff.png)
- **Everyday help-desk:** reset a password, un-suspend a locked account, look up
  everything about a user, move someone to a different department.
- **Do it in bulk:** **create hundreds of accounts from a CSV**, and **suspend,
  unsuspend, move to an OU, or change any attribute** across a whole OU, a
  group, a search query, or a spreadsheet of people - all in one pass.
- **Profile photos:** download, set, or delete a user's photo, or **set photos
  for a whole OU from a folder** of images named after each person.
- **Unmanaged ("conflict") accounts:** check whether someone already has a
  personal Google account on your domain, **invite it to join** your
  organization, check the invitation, or cancel it.
- **Look things up:** an OU's details and users, whether a user is in a group
  (including through nested groups), and their role in it; whether an OU is
  **empty** before you delete it.
- **Directory visibility:** hide a user from (or show them in) the shared
  directory, and list directory profiles.
- **Aliases and groups:** move an alias to another user or group in one step,
  and sync a user's groups to an exact list.
- Learn more: [Users](https://github.com/GAM-team/GAM/wiki/Users) |
  [Groups](https://github.com/GAM-team/GAM/wiki/Groups) |
  [Organizational Units](https://github.com/GAM-team/GAM/wiki/Organizational-Units)

### Email (Gmail)

![Bulk Gmail actions in GAMGUI](docs/img/gmail.png)

- **Set up forwarding** for someone who left, so their mail reaches a coworker.
- **Grant a delegate** so an assistant can read/answer a shared mailbox.
- **Turn on an out-of-office** reply for someone who forgot.
- **Fix a compromised account** after a phishing attack (see Security below).
- **Do it in bulk:** **roll out an organization-standard signature**, set a **summer
  auto-reply**, **turn OFF auto-forwarding** everywhere after a phishing
  incident, or **add/remove a delegate** across a whole OU, group, or CSV of
  mailboxes at once.
- **Work with the messages themselves:** restore messages from the Trash,
  mark them as spam, add or remove a label (e.g. mark as read or archive),
  **forward** matching messages to someone, **export** them to .eml files for
  an investigation, **copy their attachments** into the user's Google Drive
  (a folder or a Shared Drive), and **import** an .eml back into a mailbox.
- **Labels:** rename one label, or rename/merge many by pattern.
- **Send email:** send a message as a user, or **email every user in an OU,
  group, or query** (an announcement to all staff).
- Learn more:
  [Messages](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Messages-Threads) |
  [Forwarding](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Forwarding) |
  [Delegates](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Delegates) |
  [Send-As / Signature / Vacation](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Send-As-Signature-Vacation)

### Stop a phishing attack across everyone at once

![The incident-response workflow in GAMGUI](docs/img/phishing.png)

- **Search mailboxes** for a malicious email (read-only - it just finds it),
  then **delete it from everyone** with one guided workflow. You can scope the
  search to **all mailboxes, a specific domain, an OU, or a group** - and bump
  the parallel-thread count - to run it faster.
- **Optionally sweep the attachment out of Drive too:** the incident workflow
  can look for the malicious attachment by filename, show you every owned copy
  it finds, and (on the same confirmation) move them to the owner's Trash.
- **Audit a hacked account** to find the traps an attacker leaves behind:
  hidden mail-forwarding, filters that auto-delete incoming mail, extra
  delegates, and "send-as" identities.
- **Remediate in bulk:** a domain-wide **auto-forwarding sweep** finds every
  account forwarding mail out, and **"turn OFF auto-forwarding for many users"**
  shuts it down across the scope you choose.
- Learn more:
  [Messages/Threads](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Messages-Threads) |
  [Filters](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Filters) |
  [Deprovision](https://github.com/GAM-team/GAM/wiki/Users-Deprovision)

### Chromebooks (great for schools)

![Bulk Chromebook actions in GAMGUI](docs/img/chromebooks.png)

- **Move devices** to the right OU so the right policies apply.
- **Yearly 'Class of' OU rollover (2.76):** if you keep a Chromebook OU per
  graduating class ('Class of 27', 'Class of 2027', with extras like 'Class
  of 27 Bluetooth'), **Move 'Class of' Chromebook OUs up a grade** finds them
  - however they are named and nested - works out which OU holds which
  grade, and shows the whole plan for next school year: each class moves to
  the OU for its new grade, the new incoming class is created with the same
  extras, and graduated classes are left alone or moved where you say. A
  program that keeps its own classes (e.g. an alternative campus) is
  recognized - the OU with the most Chromebooks wins a grade, and you can
  switch any OU with a double-click. GAMGUI remembers the school year it last
  rolled the OUs to. Nothing changes until you type ROLLOVER; running it
  again only does what is left (live-tested 2.77).

  ![The Chromebook 'Class of' OU rollover window](docs/img/classof.png)
- **Chromebook OUs named for a grade (2.80):** **Move Chromebooks up a grade
  in grade-named OUs** finds OUs like 'Grade 5', '5th Grade' or
  'Kindergarten', counts the Chromebooks in each, and moves them up one
  grade - highest grade first, graduated seniors' Chromebooks to an OU you
  pick. It never mixes two grades in one OU, and it remembers which steps
  finished so a step is never run twice (moving twice would move them two
  grades).

  ![The Chromebook grade rollover window](docs/img/gradeou.png)
- **Retire Chromebooks (2.76):** powerwash, then deprovision, in one step
  (in that order - a deprovisioned device no longer takes commands). Since
  3.00 only the devices whose powerwash Google accepts are deprovisioned; a
  device Google refuses (for example one with a command still pending) is
  listed and saved to a CSV to retire later.
- **Disable a lost/stolen Chromebook**, or re-enable a found one.
- **Powerwash or wipe** devices remotely (for example, an end-of-year reset of a
  cart or a whole grade level).
- **Do it in bulk:** **move, disable, deprovision, reboot, powerwash, or wipe**
  a whole cart, OU, search query, or **a list of serial numbers in a CSV file
  or a Google Sheet** (3.00) in one pass, and **import asset tags from a
  CSV**.
- **Cut-off serial numbers are caught (3.20):** GAM finds every Chromebook
  whose serial number *starts with* the text it is given. Before a command
  changes Chromebooks by serial number, GAMGUI looks them up, and runs nothing
  if one of them is cut off.
- **Device health:** **telemetry** for one Chromebook (battery health, storage,
  CPU, memory), the result of a remote command, and a device count for any OU
  or query.
- **Plan ahead:** **Auto-Update Expiration (AUE) dates** per model,
  **devices-needing-attention**, **ChromeOS version** and **device-count**
  reports - export any of them to a Sheet or CSV.
- Learn more:
  [ChromeOS Devices](https://github.com/GAM-team/GAM/wiki/ChromeOS-Devices)

### Chrome browsers and Chrome policies

![Setting a Chrome policy for an OU in GAMGUI](docs/img/chromepolicy.png)

- **Set or remove any Chrome policy** for an OU (the settings under Devices >
  Chrome), see the policies that apply to an OU, and look up policy schema
  names and fields.
- **Managed Chrome browsers** (Windows / Mac / Linux): info, move to an OU,
  set asset ID / location / notes, delete, and create / list / revoke
  **enrollment tokens**.
- **Managed Chrome profiles:** list, info, delete, and send **clear cache /
  clear cookies** commands.
- **Extension audit:** list every installed app and extension, find **which
  devices have a given extension**, and look up an app's details.
- Also: upload wallpaper / avatar images for policies, create or delete managed
  networks from JSON, and **download a Chromebook's device files** (logs,
  screenshots).
- Learn more:
  [Chrome policies](https://github.com/GAM-team/GAM/wiki/Chrome-Policies) |
  [Chrome browsers](https://github.com/GAM-team/GAM/wiki/Chrome-Browser-Cloud-Management) |
  [Installed apps](https://github.com/GAM-team/GAM/wiki/Chrome-Installed-Apps)

### Set up an administrator in one place

![The Set up an administrator window](docs/img/admin_setup.png)

**Admin Roles & Privileges -> Admin role review** (2.98, read-only) lists
every admin role assignment - Super Admin first - with each person's
suspended status, 2-Step Verification (enrolled / enforced) and last sign-in,
in one CSV. The output points out what is worth a second look: admins without
2-Step Verification (super admins first), suspended accounts that still hold a
role, a role held by an account that no longer exists, admins who have not
signed in for the number of days you choose, one account with ten or more
roles, fewer than two super admins, and temporary roles with their end date.

**Access & Identity -> Security settings by OU** (3.00, read-only) shows
every OU's security settings in plain words - including the ones an OU
inherits from its parent: whether people may turn on 2-Step Verification and
whether it is required (and since when), which 2-Step Verification methods
are allowed, the new-user grace period, password rules, how long a sign-in
lasts, less secure apps and account recovery. One CSV row per OU, with the
settings each OU sets itself. The output names the OUs where 2-Step
Verification stops being required, where less secure apps or weak passwords
are allowed, and 2-Step Verification that is scheduled to start. It reads
the same Cloud Identity policies as **List Cloud Identity policies** and
works out what applies to each OU the way Google does (the policy with the
greatest sort order wins, setting by setting). Google's own defaults that
differ by license show as "depends on license".

**Admin Roles & Privileges -> Set up an administrator** (also under
**Users**) does the whole job in one window (2.68):

1. **The account** - use an existing one, or create it right there. First and
   last name, a password (**Generate** makes a strong one), must change it at
   first sign-in, the account's own OU, and who gets the sign-in details.
2. **Admin roles** - tick any of your domain's roles, built-in or custom,
   from a list loaded from Google. Or create a **new custom role** on the spot:
   *All OU-level privileges* (the usual choice for an admin limited to OUs),
   *All privileges*, or only the privileges you pick from a searchable list.
3. **Where** - the whole organization, or **only the OUs you pick** from your
   OU tree (or type a path).
4. **Optional** - an end date (the roles are removed automatically), and the
   steps for letting that admin run GAM with only these rights.

**Show the commands** lists every GAM command before anything runs, with
the password masked. **Run** asks you to confirm; Super Admin, or a role
with every privilege, needs the word ADMIN typed. Then it creates the
account, creates the role, and gives each role for each OU, with a summary
at the end. A new account's password appears once in its own window to copy,
and is never written to the log.

- **A role limited to OUs may only hold privileges that can be limited to an
  OU** (Google's rule). GAMGUI stops Super Admin or *All privileges* being
  limited to OUs before anything runs.
- **Re-running is safe** - steps already done show *OK (was already set)*.
- Based on the steps Ross Scroggs (GAM) gave on the GAM mailing list:
  `gam create adminrole "Super OU Delegate" privileges all_ou`, then
  `gam create admin <user> "Super OU Delegate" org_unit /Test`.

![Picking OUs from the OU tree](docs/img/ou_picker.png)

**Browse OUs... everywhere.** Every box that takes an OU path (79 of them)
has a **Browse OUs...** button. It shows the OUs right under the top level;
click the arrow to open one and see the OUs inside it, or type part of a name
to find it. A box that takes "an email, an OU, or a group" offers it only
while its dropdown is set to an OU. Boxes that take an admin role have a
**Pick...** button with your domain's roles, and the privileges box has one
too. The lists are loaded once per Section; **Refresh list** loads them
again. You can always just type.

**Pick a user or group (2.82).** About 300 boxes that take an existing user
or group have a **Pick...** button: type part of a name or address and
double-click the match (or press Enter when only one is left). The list comes
from the read-only `gam print users` / `gam print groups`, is kept for the
session, and shows up to 500 matches at a time, so it stays quick in large
domains. Boxes that name a *new* user or group (Create user, Create group)
have no picker.

![Choosing a user from the Pick... list](docs/img/user_picker.png)

Every **Vault matter** box has one as well. (2.83 also fixes typing the *ID*
of a Vault matter, saved search or admin role: GAM needs it written
`id:<ID>`, and GAMGUI now adds that for you.)

Every **Shared Drive** box has a **Pick...** list too; it fills in the drive's
ID, so two drives with the same name can't be mixed up.

**Calendar ID** boxes list people and rooms together, so sharing a room's
calendar no longer means looking up its long calendar address.

Boxes that take **a user or a group** - group members, admin role holders,
Drive and Shared Drive sharing, Chat members - list both together, with a
**Type** column (2.83).

**Compromised Account (2.83).** *Respond to a compromised account (guided)*
locks the account and signs it out everywhere, saves the evidence to a
folder (filters, forwarding, delegates, app access, mobile devices, mail it
sent, sign-in IP addresses, Drive and Gmail logs), removes app passwords and
app access, turns off IMAP / POP, and can suspend it - after you type
**CONTAIN** (or choose *Only collect the evidence*). It ends with a checklist
of what GAM cannot do - saved browser passwords, Chrome sync, a malware scan,
re-enrolling 2-Step Verification - and, if a phishing email started it,
opens the *Full incident-response* workflow with that email's From and
Subject filled in. Since 2.84 the browser version (`gam_web.py`) has it too.
In 2.89, following MOREnet's *Detailed Tips for Investigating a Google
Account Compromise*, the evidence also covers account changes, Takeout, SSO
and contacts logs, links clicked, drafts, trashed mail and Google Sites, and
the run ends with findings - every sign-in IP address with its country and
whether Google flagged it suspicious. New tasks: **Trace an IP address** (every
account an address touched, in every log), **Who clicked a phishing link**,
**Suspicious sign-ins - whole domain**, **Lock out several compromised accounts
at once** and **Sign out many users at once**. The checklist is grouped (the
user and their devices, investigate, stop the spread, notify, harden) and
covers the Admin-console steps GAM cannot do. 2.90 adds **Sign-ins from
outside your countries** (every successful sign-in from a country you do not
expect - it remembers your country list), **Google Takeout exports** and
**Password, recovery and 2SV changes** for the whole domain, and, when Google
flagged a sign-in during a guided response, an offer to trace those IP
addresses. **GAM docs** on multi-step tasks now opens the wiki page for what
the task does.

**Public Information Requests (2.90).** Vault searches one service at a time;
a public information request usually needs several. **Start a request** asks
for the request number, the services (any mix of Gmail, Drive, Chat,
Calendar, Groups, Gemini and Gemini in Workspace apps), whose data, the search words and dates (plus
From / To / Subject for Gmail), then creates one Vault matter with a saved
search, an optional hold and an export for each service, and counts the
Gmail and Groups messages. Everything is recorded in the request's own
folder (`request.json`, a plain-English `Request summary.txt`, and - since
2.92 - `Files.csv`, every downloaded file with its SHA-256 checksum). Google
builds exports in minutes to hours; since 2.91 **Start** waits and downloads
them for you (Stop is safe). **Check a request** shows each one's
status and the days left before Vault deletes it (15 days), downloads the
finished ones into a folder per service; its **Finish the request** choice
makes anything a stopped Start did not and redoes failed exports, and
**Package the request for hand-over** (2.92) makes one .zip of the downloads,
the summary and `Files.csv`, with the zip's SHA-256 beside it. **Close a
request** removes the holds and closes the matter (it warns first about
exports not downloaded yet); **List requests** shows every request matter
GAMGUI started. The requestor, if you give one, becomes part of the matter's
name. The exports hold other people's mail and files - keep the folder where
only the right people can open it. While these tasks run, GAMGUI's own log
records only which commands ran - never the requestor, the search words or
whose data was searched.

![Starting a Public Information Request in GAMGUI](docs/img/pir_start.png)

**Create a matter (3.12).** The same guided steps for any Vault matter (a
legal hold, an investigation): **Vault > Matters > Create a matter** asks for
the matter's name and description, the services, whose data, the search
words and dates, an optional hold and the collaborators, shows what it will
create and asks first, then makes the matter, a saved search per service, the
holds and - unless you choose **No exports now** - an export per service,
which it waits for and downloads into the matter's own folder (`matter.json`,
`Matter summary.txt`). **Check a matter** and **Close a matter** work like
Check / Close a request; **Finish the matter** also makes the exports of a
matter created without them.

**Vault search words:** AND, OR, NOT and AROUND work only in CAPITALS. A
lowercase `or` is searched as an ordinary word, so `budget or invoice` finds
mail with all three words. Write `budget OR invoice`. Chat searches treat
every word as AND, and Calendar searches take no operators. Start a request
and Create a matter point out a lowercase operator before anything is made.
**Email Cleanup** tasks - and, since 2.84, the **Gmail**
message tasks (Search, Trash, Restore, Forward, Export...) - ask for From /
Subject / Message-ID in plain boxes instead of Gmail search syntax.

**Ross Scroggs' GAM Scripts (2.87).** Ross's
[GAM-Scripts](https://github.com/GAM-team/GAM-Scripts) are being built into
GAMGUI, with Ross's OK, under their new names - 'Team Drive' is now
'Shared Drive'. Many are now done by GAM's own commands: **Drive > Find sharing
(Shared Drives or users' My Drive)** finds sharing outside your domains, with
anyone, by link, findable, with chosen domains / groups / users, with deleted
users or groups, or everything - GAM does the filtering (permission matching),
one permission per row. The **GAM Scripts (Ross Scroggs)** section lists each
script under its new name (for example *Shared Drive files shared with anyone*,
was `GetSharedWithAnyoneTeamDriveACLs.py`) and opens Find sharing already set
up; searching for a script's old name finds it. The report feeds *Remove
outside sharing listed in a report* and its undo.

In 2.88 the section grew to most of Ross's scripts, by topic: Shared Drive and
My Drive sharing (including guests, suspended or archived users, and people
with no account here), Shared Drive members (by role, groups expanded,
Contributors to Content managers), Groups (empty groups, outside members, users
in no group, compare an OU with a group...), file reports (duplicates, files per
day, who appears on the most files), users and Chromebooks per OU, licenses,
Gmail (filters forwarding outside, messages per sender) and Calendar clean-up.
Where GAM can do the job with one command, GAMGUI runs that command; where it
can't, GAMGUI runs GAM's read-only lists and does the counting or comparing
itself. Anything that changes or removes something asks first, and the
clean-ups keep a record you can use to put things back.

2.89 adds four more, each also in its own section: **Chrome extensions on
managed browsers** (every extension, how many machines have it, and whether it
was forced by policy, added by the user or sideloaded), **Last message sent to
each group** (find groups nobody uses), **Calendar events - one attendee per
row**, and guardians with their students' email addresses (*Classroom > List
guardians*, which GAM now does itself). All four only read. Then the
clean-ups: **Remove old addresses from users' contacts**, **Plain-text vacation
replies to HTML** and **Protected ranges in Google Sheets** (find, remove, put
back, or copy who may edit them to a copied Sheet) - each finds first, changes
only what is in its report after you type a confirmation word, and keeps that
report so you can see (and, for vacation replies and protected ranges, undo)
what changed. 3.02 adds **Clean up users' contacts**: the Other contacts Gmail
saves by itself and the contacts users saved, checked against your domain's
active accounts, aliases and groups (suspended and deleted accounts count as
departed) - or Other contacts with a name such as 'Unknown Unknown'. Departed
Other contacts are deleted; saved contacts lose only the departed address. Last, **Bulk / Batch > CSV tools**: join two CSV files on a
column, add users' OUs or Chromebook device IDs, combine rows into one per key,
count, de-duplicate, find values common to several files, pull a JSON column
out, or put numbered columns on separate rows - all on this computer, writing a
new file.

**Pick a Classroom course (2.83).** Every box that asks for a course ID (38 of
them) has a **Pick...** button too. Find a course by its name, section,
teacher, or ID; the course ID goes in the box. Active courses load first;
tick **Include archived courses** for the rest (slower in districts with years
of archived classes). *Delete course* and *Reactivate* open with archived
courses included.

![Choosing a Classroom course from the Pick... list](docs/img/course_picker.png)

The same **Pick...** list is on the info, update and delete tasks for a **Chrome
browser** (by computer name), **Chrome printer**, **building**, **room /
resource**, and **alias**, so you never have to look up an ID first. For a
**Chromebook**, type the start of a serial number, an asset tag word, or a
user and press **Search**. For a **mobile device**, type the start of the
person's email address and press **Search**: their phones and tablets are listed with model, OS, status and
last sync (searching keeps it quick even with tens of thousands of
devices).

- **Fixed:** *Create custom admin role* never worked - GAM requires
  `privileges`, and the form had no box for it. It now has one (`all_ou` by
  default). *Rename or edit a custom admin role* can change privileges too.

### Temporary admin access (roles that expire on their own)

![Assigning a temporary admin role in GAMGUI](docs/img/tempadmin.png)

- **Give admin rights that end by themselves** - to cover for someone on
  leave, for a project, or for an auditor. Google revokes the role
  automatically at the time you choose (a feature Google added in September
  2026).
- **Enter a normal date and time** in your own time zone (e.g. `10-31-2026`
  and `5:00 PM`; leave the time blank for midnight). GAMGUI converts it to the
  UTC ("Zulu") timestamp Google requires - including daylight saving time for
  the date you pick - and shows the converted time in the command preview.
- Works for the whole domain or one OU, for a user, group, or service
  account. The expiration must be in the future and within one year.
  **List admin role assignments** shows each temporary role's end time.
- The same friendly date/time entry (local time in, UTC out) is used
  everywhere a Google time is needed: **group memberships that expire**,
  **focus time**, and **Google
  Tasks due dates** (a date only - no time-zone shift, so the due date never
  slips a day).
- Needs GAM 7.48.06 or newer. Learn more:
  [Administrators](https://github.com/GAM-team/GAM/wiki/Administrators)

### Sign-in and access control (SSO, Context-Aware Access, policies)

![Turning on SSO for an OU in GAMGUI](docs/img/identity.png)

- **Third-party SSO (SAML):** create, update, and delete SSO profiles (Okta,
  Entra ID, ClassLink, and so on), add or remove the IdP's **signing
  certificate**, and **turn SSO on or off for an OU or a group**.
- **Context-Aware Access:** create access levels from **allowed IP ranges**,
  **allowed countries**, or a custom rule; change or delete them.
- **DLP detector lists (2.76):** **Edit a DLP detector's URL or word list**
  in a window - you see what is added and removed before saving, and the old
  version is kept.
- **Cloud Identity policies:** list them, export one as JSON, and create or
  update a policy from JSON. Since 2.99 the list asks **which settings** -
  Security (2-Step Verification, passwords, session length, account
  recovery), 2-Step Verification only, Gmail, Drive and Docs, DLP rules,
  Chat, Meet, Classroom, Gemini and AI apps, Takeout, third-party app
  access, or every setting - and can keep **only some OUs** (a pattern for
  the whole OU path, e.g. `.*Student.*`). One row per OU or group that sets
  its own value; OUs that are not listed inherit from their parent.
- **Security groups, dynamic groups, and locked groups**, plus **group
  memberships that expire** on a date (contractors, substitutes).
- **Encryption and certificates:** users' **S/MIME** certificates and Gmail
  **client-side encryption** (CSE) key pairs and identities.
- **Domains:** get a verification token and verify a domain; manage the
  allowlisted-domains list.
- Learn more:
  [Inbound SSO](https://github.com/GAM-team/GAM/wiki/Inbound-SSO) |
  [Context-Aware Access](https://github.com/GAM-team/GAM/wiki/Context-Aware-Access-Levels) |
  [Cloud Identity groups](https://github.com/GAM-team/GAM/wiki/Cloud-Identity-Groups)

### Google Drive and file sharing

![Bulk Drive actions in GAMGUI](docs/img/drive.png)

- **Transfer someone's entire Drive** to another person before you delete their
  account (so nothing is lost).
- **See what a user has shared** and fix over-shared files.
- **Do it in bulk:** **transfer, share, or unshare** every file matching a
  search query, **empty Drive trash** (one user or everyone), and **collect
  orphaned files** into a folder so nothing gets lost.
- **Upload from your PC** into any user's Drive, optionally converting Word /
  Excel / PowerPoint / CSV to Google Docs / Sheets / Slides.
- **Get an older version of a file (3.16):** **List a file's revisions** shows
  the versions and their dates; put a revision ID in **Download a file** to
  save that one (Google Docs, Google Sheets and ordinary files; needs GAM
  7.57.01 or newer).
- **Undo and clean up:** restore a trashed file (or every trashed file that
  matches a query), or permanently purge one.
- **Outside sharing on Shared Drives (2.76):** **Find outside sharing on
  Shared Drives** lists outside members of each Shared Drive and every file
  in them shared with outside people, groups or domains, or opened to anyone
  with the link (read-only; a drive with no organizer in your domains is
  listed separately instead of looking clean). Delete the rows you want to
  keep and **Remove outside sharing listed in a report** removes the rest -
  with an undo file, as for My Drive files.
- **Take over a shared folder (2.74):** **Claim ownership of a file/folder**
  on a FOLDER makes one account (e.g. a role account like curriculum@) the
  owner of everything inside it, every sub-folder down, no matter how many
  people own the items. Choose what the previous owners keep (edit by
  default), add another domain (e.g. a student domain) if those owners
  should be included, and click **Preview (dry run)** first to see every
  item.
- **Moving into a Shared Drive (2.70):** **Move a file/folder** can remove the
  file's own sharing on the way, so only the Shared Drive's members have
  access. The **Move a user's Drive INTO a NEW Shared Drive** workflow can do
  the same for a whole Drive - and first saves a record (CSV) of who every
  file was shared with, in GAMGUI's **Records** folder, so you can answer
  "who used to have access?" later. No record, no move.
- **Create and edit:** build a nested folder path in one step, add a shortcut,
  rename a file, or **replace a file's contents** from your PC while keeping its
  link and sharing.
- **Manage Shared Drives** and who has access to them - including **bulk create,
  delete, add/remove a member, or move to an OU from a CSV** of Shared Drives.
- Learn more:
  [Drive files](https://github.com/GAM-team/GAM/wiki/Users-Drive-Files-Display) |
  [Drive permissions](https://github.com/GAM-team/GAM/wiki/Users-Drive-Permissions) |
  [Transfer](https://github.com/GAM-team/GAM/wiki/Users-Drive-Transfer) |
  [Shared Drives](https://github.com/GAM-team/GAM/wiki/Shared-Drives)

### Calendars, Classroom, Groups

![Bulk Groups actions in GAMGUI](docs/img/groups.png)

- **Share a calendar** with a person or a group, or clean up events. **Push a
  shared calendar** (e.g. an all-staff events calendar) onto a whole OU or group's lists at
  once, and show/hide it for everyone.
- **Outside members in a group (2.70):** **Let a group have outside
  (external) members** allows people outside your organization and says who
  may add them (the group's owners/managers, or only admins) - in one command,
  the way GAM needs it. **Block outside members** turns it off.
- **Who can post to a group (2.84):** see who may post (send email) to one
  group or to every group - or only the groups open to, say, anyone on the
  internet - change it for one group, or change many at once from a CSV or a
  Google Sheet. The choices are in plain words (members, anyone in the
  organization, managers, owners, nobody, anyone). Tip: send the every-group
  report to a Sheet, edit its whoCanPostMessage column, and use that Sheet for
  the bulk change.
- **Group settings (2.84):** the everyday settings - who can join, see the
  members, read the conversations, contact the owners, find the group and
  post, and message moderation - in plain words: see them for one group or
  every group, change any of them at once (blank = leave it as it is), or
  change many groups from a CSV or a Google Sheet. Send the every-group
  report to a Sheet, change the cells, and apply that Sheet with "Each row's
  own setting".
- **Move a leaving user's events (2.75):** **Move a user's events to another
  calendar** moves the events they organized (upcoming only, or all) to a
  calendar their replacement owns. Subscribing people to a calendar can also
  give it a **friendlier name in their lists** (handy for imported calendars).
- **Everyone in a group, nested groups included (2.75):** list every person
  through all the nested groups, or every nested group - even empty ones.
- **Calendar hand-offs and status:** **swap one attendee for another** on every
  meeting (a new hire takes over a departing employee's meetings), purge
  selected events, and set a user's **out-of-office**, **working location**, or
  **focus time** (or remove them).
- **Manage Google Classroom** end to end: create/archive/restore courses, add or
  remove students and teachers (one at a time, from a group/OU, or from a CSV),
  topics, announcements, student groups, guardian invitations (plus **sync or
  clear a student's guardians**), and course invitations - and change a class's
  owner when a teacher leaves.
- **Groups in bulk:** **add or remove members** from a group/OU/CSV, **add or
  remove one person across many groups** at once, and **create or delete groups
  from a CSV**.
- Learn more:
  [Calendars](https://github.com/GAM-team/GAM/wiki/Calendars-Access) |
  [Classroom](https://github.com/GAM-team/GAM/wiki/Classroom-Courses) |
  [Group membership](https://github.com/GAM-team/GAM/wiki/Groups-Membership)

### Meet, Forms, Chat - and tools for MSPs and marketing teams

![Google Meet attendance and the newer categories in GAMGUI](docs/img/collab.png)

- **Google Meet:** list a user's meetings, then pull a meeting's **participants
  (attendance)**, **recordings**, and **transcripts** - to a Sheet or CSV.
  **Create meeting spaces** with join rules (anyone with the link / your
  organization / invited only), change their settings (auto-recording,
  transcription, moderation), and **end a running meeting**.
- **Google Forms:** see a form's questions and **export its responses** (a quiz,
  a survey, a sign-up) without opening the form; **create** forms, rename them,
  and **open or close them for responses**.
- **Google Chat:** list **every space in the organization** (admin), a space's
  members, its messages, and search messages; create, rename, and delete
  spaces; add or remove members and change roles; post, edit, and delete
  messages (as a user or as GAM's Chat bot); set a user's Chat status; manage
  custom emoji. (Google requires GAM's Chat bot for any Chat task - run
  `gam setup chat` once.)
- **Resellers / MSPs:** list your reseller subscriptions and Channel Services
  customers, entitlements, offers, products, and SKUs; **create customers and
  subscriptions**, change seats, plan, or renewal, suspend or activate, and
  cancel, downgrade, or transfer a subscription.
- **Marketing & analytics teams:** Google Analytics accounts, properties, and
  data streams; Tag Manager accounts, **containers, workspaces, tags, and
  permissions**; Data Studio (formerly Looker Studio) sharing - **share or unshare
  reports and data sources**; Search Console sites, verified web resources,
  Business Profile accounts, and YouTube channels.
- Learn more: [GAM wiki](https://github.com/GAM-team/GAM/wiki)

### Google Tasks, Keep, and Sheets

![Creating a Google Task for a user in GAMGUI](docs/img/productivity.png)

- **Google Tasks:** list, create, complete, rename, and delete a user's tasks
  and task lists, and clear completed tasks.
- **Google Keep:** list, create, and delete notes, share a note with a user or
  group (or stop sharing it), and download a note's attachments.
- **Google Sheets:** read any range of a spreadsheet (to the screen, another
  Sheet, or CSV), see a spreadsheet's tabs, **append rows** or **write values**
  from a JSON file, and clear a range.
- Learn more:
  [Tasks](https://github.com/GAM-team/GAM/wiki/Users-Tasks) |
  [Keep](https://github.com/GAM-team/GAM/wiki/Users-Keep-Notes) |
  [Sheets](https://github.com/GAM-team/GAM/wiki/Users-Spreadsheets)

### See what's going on (reports)

![Reports in GAMGUI](docs/img/reports.png)

- **Who changed what** in the Admin console, recent **logins**, and per-user or
  **all-user usage** - useful for security reviews and audits.
- **Security posture at a glance:** **2-Step Verification enrollment** (who
  still needs 2FA), Alert Center alerts, who has auto-forwarding or auto-reply
  on, IMAP/POP status, file-sharing counts, and **suspended / dormant-account**
  reports - all exportable to a Sheet or CSV.
- **Usage reports over a date range:** per-user or organization-wide usage
  (storage, mail and Drive activity, last login) between any two dates.
- **Alert Center:** read an alert's full details, delete it, or restore it.
- Learn more: [Reports](https://github.com/GAM-team/GAM/wiki/Reports)

### Daily reports on autopilot (Report builder)

![The Report builder window](docs/img/reportbuilder.png)

**Reports -> Report builder...** Tick the reports you want and click
**Save script...**. You get **one script** that runs them all: a **Windows
`.bat`** for Task Scheduler, or a **macOS / Linux `.sh`** for cron (choose under
**Script type**). Schedule it daily, and every morning each report is waiting as CSV
files in `<output folder>\<report name>\<MM-DD-YYYY>\`:

| Report | What you get |
|--------|--------------|
| **Admin activity - one file per admin** | Everything every admin did (Admin console, GAM, API) - **one CSV per admin**, named by email, plus one file with everything. Automatic actions (SYSTEM license changes, Security Center rules...) get their own `automatic-...` files, or can be left out. |
| Group membership changes | Every add/remove, and who did it. |
| **Admin role changes** | Roles assigned or removed, super admin granted or revoked, roles created or edited. |
| **App access and SSO changes** | Domain-wide delegation (API client access) granted or removed, third-party apps trusted / limited / blocked, SAML and SSO profile changes. |
| Account changes | Accounts created, deleted, restored, suspended, renamed, archived, moved to another OU, or given a new password by an admin. |
| Password changes | Users who changed their password. |
| **Sign-ins from outside your countries** | Uses the country Google records for each sign-in - **no outside IP-lookup service** gets your users' IP addresses. |
| Accounts disabled for a leaked password | Google locked them; they need a reset. |
| Suspicious sign-ins | Google-flagged sign-ins. |
| Users with many failed sign-ins | One row per user at or over your threshold. |
| Storage used per user | Drive, Gmail, Photos. |
| Active accounts not signed in lately | Includes accounts that never signed in. |
| Accounts without 2-Step Verification | Who still needs 2SV. |
| Suspended accounts | With the reason and date. |
| Chromebooks not used lately | Not synced for N days. |
| **Files shared outside your domains** | Files shared with people outside your own domains (partner domains can be ignored) and files opened to "anyone with the link" - who shared what, with whom. Also catches typos in recipients' addresses. |
| Accounts using the default profile picture | Active accounts still showing Google's letter picture - all of them, or one OU and its sub-OUs. |

- Sign-in and audit reports cover **yesterday (the full local day)** by default,
  or today, the last 7/30/90/180 days, or this month. Times are shown in the
  computer's local time zone.
- Each run appends to a log (`Logs\` next to the script). A failed report
  doesn't stop the others, and the exit code tells Task Scheduler whether
  everything worked.
- Optional clean-up deletes dated report folders older than N days. It only
  touches `MM-DD-YYYY` folders inside the script's own report folders.
- **Open a saved report script...** loads a script's choices back into the
  window, so you can change it later.
- **Google Sheets (2.54):** give any report a sheet link and a tab name, and
  each run replaces that tab with the new data. The local CSV is still saved.
  **Sheets account** is the Google account that writes to the sheets (blank =
  GAM's admin account, which must be able to edit them).
- **Email summary (2.54):** every run, or **only when an alert report finds
  something** (leaked passwords, suspicious or out-of-country sign-ins, many
  failed sign-ins). The email lists each report's row count, and it can attach
  each CSV that has rows and is 5 MB or less. It is sent by GAM's own
  `sendemail`, so no email password is stored anywhere.
- These reports contain staff and student data, so keep the output folder
  somewhere only IT can read.
- **Act on what a report finds (2.61):** open a *Files shared outside your
  domains* report in Excel or Sheets and delete the rows you want to keep.
  Then **Drive -> Remove outside sharing listed in a report** removes that
  sharing, as each file's owner: the outside people, the public / "anyone
  with the link" links, or both. An **undo file** is saved first, and
  **Drive -> Put back sharing from an undo file** reverses it.
  Shared-drive files are skipped, and you type REMOVE to confirm.

Every category above is one click in GAMGUI. There's also an **"Extra arguments
(advanced)"** box on each task and a **"Run ANY GAM command (advanced)"**
console for anything not built into a form - so you're never limited to the
built-in tasks.

Any task that can list or export results lets you choose where they go with a
**"Save results to"** dropdown: the screen, a **Google Sheet**, or a **CSV file
on your PC**.

Prefer a darker screen? **View -> Dark mode** switches to a soft, low-contrast
dark theme and remembers your choice. The browser version (2.97) follows your
computer's light / dark setting.

### Run ANY task for every row of a spreadsheet

![Mapping a task's boxes to CSV columns in GAMGUI](docs/img/bulk.png)

- Open any task, click **Run for each CSV row...**, and pick a CSV file.
  In the browser version (2.92) give the CSV's path on the machine running
  GAM, or upload it from your computer (it is kept in GAMGUI's
  *Records\uploads* folder there and deleted after 7 days).
  For each box, choose the CSV column that holds its value (GAMGUI matches
  columns like *Email* or *First Name* for you), or keep the form value for
  every row.
- GAMGUI builds one GAM command that runs the task once per row
  (`gam csv staff.csv gam create user ~Email firstname "~First Name" ...`) and
  shows it in the preview before anything runs - destructive tasks still ask
  for confirmation.
- **Test on a few rows first:** enter a number in *Test run* and only that
  many rows are processed.
- **Preview every row first (2.67):** if the task has a **Preview (dry run)**
  button, click it after *Build command*. GAM shows what each row would
  change, and changes nothing. Then click **Run**. The dry run always prints
  to the screen, even if you chose a Sheet or CSV file.
- Results you would normally see go to the screen, or to **one** CSV file or
  **one** Google Sheet for all rows. A section chosen in the **Section**
  dropdown applies to every row.
- Boxes that GAMGUI translates for you (dropdowns, license names, dates and
  times, scope pickers) use the same form value for every row.
- Learn more: [Bulk processing](https://github.com/GAM-team/GAM/wiki/Bulk-Processing)

### Try it first: Preview (dry run)

Not sure what a change will touch? Many tasks have a **Preview (dry run)**
button next to **Run** (2.66). It runs the task in GAM's own preview mode:
GAM lists what a real run *would* add, remove, move or delete - and changes
nothing. It shows the **planned** changes; it does not ask Google whether each
one would be accepted, so the real run can still refuse one (for example
"Condition not met") - as Ross Scroggs explained on the GAM list.

- **Where you'll find it:** group membership (add, remove, change role, sync,
  remove all, and the bulk versions), a member who expires, licenses (add,
  remove, swap, sync - one user or many), Drive ownership (transfer a file,
  claim, collect orphans, transfer a whole Drive), Gmail message actions
  (trash, restore, spam, label, forward, export, archive, delete), mailbox
  cleanup, removing a calendar event, swapping an attendee, deleting old file
  revisions, and Chromebook powerwash / wipe users (shows how many devices
  would be hit).
- **How it works:** where GAM has a `preview` option, GAMGUI adds it in the
  exact spot GAM reads it. Where GAM only acts when you add `doit`, the dry
  run leaves `doit` out. Each task was checked against GAM's source code
  first, and only then given the button. Some commands still run without
  `doit` - Chromebook reboot, screenshot and volume, for example - so those
  have no dry run.
- **Always built from the form**, never from edits to the command box, and it
  refuses a `doit` typed into *Extra arguments*. So a dry run can't turn into
  a real run.
- GAM often ends a dry run with a non-zero exit code that isn't an error (60
  means nothing matched). GAMGUI adds a plain-English line under it.
- The browser version has the same button.
- It works with **Run for each CSV row...** too (2.67): build the bulk
  command, then click Preview (dry run) to check every row before Run.

### Make it yours: Favorites, Recent, bigger text, and built-in docs

![Favorites and Recent at the top of the task list, with larger text](docs/img/favorites.png)

- **Favorites:** click **+ Favorite** (or right-click any task) and it is
  pinned at the top of the task list. The tasks you run most are one click
  away.
- **Recent:** the last 10 tasks you ran appear under **Recent**, right below
  Favorites. Right-click the Recent heading to clear it.
- **Live command preview:** the command rebuilds as you type - watch GAM
  syntax appear as you fill the form.
- **Bigger or smaller text:** **View -> Larger text / Smaller text / Normal
  text size** (or **Ctrl +**, **Ctrl -**, **Ctrl 0**) - ideal for a projector,
  a demo, or a high-resolution screen. The size is remembered.
- **GAM docs:** the **GAM docs** button opens the GAM wiki page for the task
  you are on (the Gmail filter page for a filter task, the Chrome policy page
  for a policy task, and so on).
- **Syntax (2.70):** shows the task's exact command syntax from
  `GamCommands.txt` - the file that comes with **your** GAM, so it matches the
  version you run and works offline. A **Find** box searches every GAM
  command.
- **The status line** shows the gam program, **its version**, the gam.cfg in
  use, and the account GAM signs in as. If a task uses an option your GAM is
  too old for, GAMGUI tells you before running it (with the wiki link to
  update GAM).
- **When a command fails,** a line in square brackets says what the error
  usually means - an expired sign-in, a missing admin role, a service the
  service account is not approved for, a typo - and what to do. 2.75 added
  the errors people most often ask about in the GAM Public Chat (a damaged
  service account key, moving events, a group chat's members, a class whose
  owner was suspended, Google being temporarily unavailable).
- **Choices that say what they do (2.81):** no dropdown offers a bare
  'on' / 'off' any more - Suspend / unsuspend user offers 'Suspend (block
  sign-in; data and license kept)' or 'Unsuspend (let them sign in
  again)', and the same for the address list, IMAP, POP and disabling a
  Chromebook. A dropdown choice that makes a task destructive (Suspend,
  Archive...) asks "Are you sure?" first.
- **Organized task list (2.80):** inside each category, companion tasks
  sit together under headings - in Gmail, for example: Delegates,
  Forwarding, Vacation / auto-reply, Signatures & send-as, Filters & labels,
  Messages, Send mail & drafts, Mailbox settings. Search still shows a
  plain list of matches.
- **Smarter search:** every word you type must appear in a task's name,
  category, description, or GAM command - so *vacation*, *cigroup*, or
  *reset password* find the right tasks even when the exact words are not in
  the task's name.
- **Keyboard shortcuts:** **Ctrl+F** search, **Enter** (in search) opens the
  first match, **Esc** clears the search, **Ctrl+Enter** runs the task (same
  confirmations as the Run button), **F1** opens the GAM docs.
- **Save output...** saves the results pane to a text file.
- **Save as script...** turns the command in the preview into a ready-to-run
  script - a `.bat` on Windows (with a header, a `Logs\` file of timestamped
  runs, and GAM's exit code) or a `.sh` on macOS/Linux. Double-click it later,
  or **schedule it** with Task Scheduler or cron for a weekly report or a
  nightly sync. The script runs exactly the command you saw; GAMGUI warns you
  first if the command holds a password (it would be stored in plain text) or
  is destructive (a script does not ask before running).

---

## Get it running (the whole path, from zero)

### Step 1 - Set up GAM (one time, required)
GAMGUI needs GAM installed and connected to your Google Workspace first.
Follow Google Apps Manager's own guide - it walks you through it:
**[How to install GAM7](https://github.com/GAM-team/GAM/wiki/How-to-Install-GAM7)**.
You'll need to be a Google Workspace **administrator** to authorize it.

> Not sure GAM is working yet? Open a terminal and run `gam version` and
> `gam info domain`. If those show your domain, you're ready for GAMGUI.

### Step 2 - Get GAMGUI (prebuilt - no building required)
Most people should just download the ready-to-run app:

1. Go to the **[Releases](https://github.com/GuruGabe/GAM-GUI-Overlay/releases)**
   page of this repository.
2. Pick **one** of two Windows options from the latest release:
   - **Installer (recommended):** download **`GAMGUI-<version>-Setup.exe`** and
     run it. It installs to `C:\Program Files\GAMGUI`, which only
     administrators can change, adds Start-Menu and desktop shortcuts, and
     shows up in Add/Remove Programs like any Windows app. (Needs administrator
     rights.) [Why the installer?](#why-the-installer-setupexe-is-the-safer-choice-on-windows)
   - **Portable:** download **`GAMGUI-<version>-Windows.zip`**, **unzip it**,
     and keep the whole `GAMGUI` folder together (the `GAMGUI.exe` needs the
     `_internal` folder next to it). Keep it in a folder only you can change,
     such as `C:\Users\<you>\GAMGUI\` - **not** a folder made at the top of
     `C:` (such as `C:\GAM7`) or a shared network folder, which other people
     can change.
3. Start GAMGUI (double-click **`GAMGUI.exe`**, or use the shortcut the
   installer created). Windows may warn about an unrecognized app because it
   isn't code-signed; choose **More info -> Run anyway**.

macOS (`.dmg`) and Linux (`.deb` / `.rpm` / `.tar.gz`) builds are attached to
each release too. No Python or extra downloads are needed for any of them. If
you'd rather build it yourself, see [Build from source](#build-from-source)
below.

### Why the installer (Setup.exe) is the safer choice on Windows

**Short version:** a program is only as safe as the folder it runs from.
`C:\Program Files` can be changed only by administrators. Most other folders -
especially a folder someone made at the top of `C:` (such as `C:\GAM7` or
`C:\Tools`) or a network share - can be changed by **every person who signs in
to the computer**.

**Why that matters for GAMGUI.** GAMGUI runs GAM, and GAM signs in to Google as
**you** - usually a Google Workspace super administrator. If someone else can
change the folder GAMGUI (or GAM) runs from, they can:

- replace `GAMGUI.exe` or `gam.exe` with their own program;
- add a file the program loads when it starts (a portable GAMGUI loads Python
  and its libraries from the `_internal` folder next to it), so the real
  program runs *their* code too;
- delete the program or rename the folder and put a copy of their own there.

Nothing looks different. The next time you - or any other administrator -
start it, their code runs with **your** Windows rights and **your** Google
administrator sign-in: it can read every mailbox, make itself a super admin,
or copy GAM's sign-in files. On a school computer the "someone" can be any
student or staff account, or a compromised one. That is why Windows itself
puts programs in `C:\Program Files`.

**Why a folder at the top of `C:` is open to everyone.** Windows lets every
signed-in user (the *Authenticated Users* group) make folders in `C:\`, and a
folder made there gives that whole group permission to **change** everything in
it. So `C:\GAM7` - GAM's own default folder until now - can be changed by any
user. (The GAM team is moving GAM's installer to `C:\Program Files\GAM7` for
exactly this reason - [GAM issue #2091](https://github.com/GAM-team/GAM/issues/2091).)
A network share is the same story: whoever can write to the share can change
the program for everyone who runs it from there.

**What the installer does differently:**

| | Setup.exe (installed) | Portable zip |
|---|---|---|
| Where the program lives | `C:\Program Files\GAMGUI` - only administrators can change it | wherever you unzip it - safe only in a folder only you can change |
| Settings and logs | each person's own `%LOCALAPPDATA%\GAMGUI` | next to the program |
| Updates | the in-app updater re-runs the new Setup.exe (one administrator prompt), checked against the release's published SHA-256 | the in-app updater replaces the files in place |
| Uninstall | Add/Remove Programs, like any Windows app | delete the folder |
| Start menu / desktop shortcuts | yes | make your own |

Since 3.11 an **elevated** update installs and starts only the Program Files
copy - never a portable copy in a folder other people could have changed.

**When portable is still fine:** in a folder only you (and administrators) can
change, such as `C:\Users\<you>\GAMGUI`, or on a USB drive you keep. Not in
`C:\GAM7`, not in another folder made at the top of `C:`, and not on a shared
network folder.

**GAMGUI tells you (3.13).** On Windows GAMGUI checks, a moment after it
starts, whether other people can change the folder **GAMGUI** or **GAM** runs
from. If they can, a window names the folder, the group (for example
*Authenticated Users*) and what to do:

- **How to fix...** shows two ways: install with Setup.exe (or, for GAM, the
  GAM installer that uses Program Files), **or** keep the folder and secure it
  yourself - five `icacls` commands to paste into a Command Prompt opened with
  *Run as administrator* (a **Copy the commands** button puts them on the
  clipboard). They make Administrators the folder's owner, give SYSTEM and
  Administrators full control and everyone else read-and-run only. Afterwards
  anything that writes into that folder (a portable copy's updater, scripts
  that save logs there) needs *Run as administrator*.
- **Remind me next time** closes the window.
- **Don't warn me about these folders** - you accept the risk for these
  folders; a different folder still warns.
- **Help > Warn at startup about folders other people can change** turns the
  warning off (or back on) for good; **Help > Check for folders other people
  can change...** checks any time.

GAMGUI only *reads* folder permissions; it never changes them. The browser
version shows the same warning as a banner at the top of the page.

### Step 3 - First launch
- If the top of the window says `gam: (not found)`, click **Locate gam.exe...**
  (**Settings -> Locate gam...**) and point it at your `gam` program. GAMGUI
  finds it automatically when GAM is installed the normal way - including
  GAM7's default Mac/Linux folder `~/bin/gam7/gam` and, on Windows, the folder
  GAM's installer used: `C:\Program Files\GAM7` (newer GAM installers -
  [GAM issue #2091](https://github.com/GAM-team/GAM/issues/2091)) or `C:\GAM7`.
- The top bar also shows **which `gam.cfg` GAM reads** and why. If yours lives
  somewhere else, click **Locate gam.cfg...** (top right) and pick it (see
  [Pointing GAMGUI at your gam.cfg](#pointing-gamgui-at-your-gamcfg)).
- **Try a safe one first:** open **Diagnostics -> Domain info** and click
  **Run**. It only *reads* information and changes nothing - a perfect way to
  confirm everything works.

New, non-technical users: open **HOW-TO-GUIDE.txt** (included in the download)
for a complete, plain-English walkthrough. **README.txt** is the full reference.

### Step 4 - Keep it up to date

**The easy way - let the app do it.** GAMGUI checks for a newer release when it
starts (if you're online) and, if one exists, **asks** whether to update. Click
**Yes** and it closes, updates itself, and reopens on the new version - it never
updates without your OK. It knows how it was installed and does the right thing:

- a **portable** copy (an unzipped folder like `C:\Users\<you>\GAMGUI`) updates itself
  in place, keeping your `gamgui.ini` settings, Favorites / Recent
  (`gamgui_tasklists.json`), and `Logs`;
- an **installed** copy (from the Setup.exe below) re-runs the installer with a
  standard Windows administrator prompt.
- **macOS (2.63+):** `GAMGUI.app` updates itself - no PowerShell or anything
  else to install. GAMGUI downloads the new app, checks it against the
  SHA-256 in the release notes, checks Apple's signature (`codesign`), swaps
  it in after closing (the old app is put back if anything fails), and
  reopens. Settings, Favorites and Logs live in
  `~/Library/Application Support/GAMGUI` (older versions kept them inside the
  app; they are copied over automatically).
- **Linux portable folder (2.63+):** updates itself the same way, keeping
  `gamgui.ini`, `gamgui_tasklists.json` and `Logs`.
- **Linux .deb / .rpm:** installed in `/opt`, which needs root - GAMGUI
  downloads and verifies the package into `~/Downloads` and gives you the one
  `sudo apt install ...` / `sudo dnf install ...` command to run (copied to
  the clipboard). It never asks for your password itself.

> **Updating a Mac from 2.62 or older:** those versions only open the
> Releases page, so install 2.63 by hand once. They kept settings *inside*
> `GAMGUI.app`, so first save them - in Terminal:
> `mkdir -p ~/Library/Application\ Support/GAMGUI && cp /Applications/GAMGUI.app/Contents/MacOS/gamgui* ~/Library/Application\ Support/GAMGUI/`
> - then drag the new app into Applications. From 2.63 on, updates are
> automatic.

You can also trigger it any time from **Help -> Check for updates now...**, and
turn the startup check on or off with **Help -> Check for updates at startup**.

**No question at all (3.04):** tick **Help -> Install updates automatically (no
question)** and an update the startup check finds is installed straight away -
GAMGUI closes, updates and reopens by itself (on Windows the updater runs
hidden). GAM is updated the same way when no administrator prompt is needed.
GAMGUI still asks when an answer is needed: the installed (Setup.exe) copy needs
administrator approval, a Linux .deb / .rpm needs `sudo`, a pip copy is updated
with pip, and nothing is updated while a command is running. If an automatic
update does not finish, the old copy reopens, GAMGUI tells you once where the
log is, and it asks before trying that version again.
The first time GAMGUI opens after an update, it shows **what's new** since the
version you had (also under **Help -> What's new...**). Don't want the pop-up?
Untick **Show this after every update** in that window, or **Help -> Show
What's new after an update** (2.69) - tick it again to turn it back on.
Every download is verified against a **SHA-256** published in the release notes.

**The manual way - the bundled script.** The app folder also contains
**`updategamgui.ps1`** (it's what the in-app updater runs). You can run it
yourself, for example from a scheduled task:

```powershell
# close GAMGUI first, then from the folder holding the script:
powershell -ExecutionPolicy Bypass -File .\updategamgui.ps1
```

It auto-detects what you have - a **portable** copy, a **Setup.exe** install, or
**both** - and updates each one that's behind. Useful switches:
`-InstallType auto|zip|exe|both` (force a mode), `-InstallRoot "D:\path\GAMGUI"`
(a portable copy installed elsewhere), `-Force` (reinstall even if current),
`-Launch` (start GAMGUI when done), and `-Quiet` (no prompts - for a scheduled
task). Updating the Setup.exe install needs administrator rights; the portable
copy does not. The updater never force-closes a running portable copy - if it's
open, it asks you to close it first. Update activity is logged to
`GAMGUI-Update.log` in the Logs folder GAMGUI itself uses: the portable
folder's `Logs` for a portable copy, `%LOCALAPPDATA%\GAMGUI\Logs` for the
installed one. With no SHA-256 in the release notes nothing is installed. Run
as administrator, the updater only ever reopens the installed (Program Files)
copy - never a portable copy that other users could have changed.

---

## The task list at a glance

**Almost 900 built-in tasks across 41 categories**, plus the completeness
extras below. Use the **search box** at the top-left to find any command fast.

Many categories include **BULK** tasks that act on many objects at once. They
share a simple target picker - point an action at **an OU, an OU and its
sub-OUs, a group, a search query, a CSV column, or everyone** - so "suspend a
graduating class," "move a cart of Chromebooks," or "set a signature for all
staff" is one form, not a script.

| Category | What it's for | GAM docs |
|----------|---------------|----------|
| Common Tasks | The handful you do every day, pinned at the top | [Users](https://github.com/GAM-team/GAM/wiki/Users) |
| Users | Create, reset password, suspend, move, rename, deprovision, export; profile photos (one or a whole folder); invite unmanaged accounts; **bulk** create/suspend/unsuspend/move/change from an OU, group, query, or CSV | [Users](https://github.com/GAM-team/GAM/wiki/Users) |
| Groups | Create, members, roles, sync, settings, group info, is-a-user-in-this-group check; security / dynamic / locked groups and expiring memberships (Cloud Identity); **bulk** add/remove members and create/delete groups from a CSV | [Groups](https://github.com/GAM-team/GAM/wiki/Groups-Membership) |
| Aliases | Extra email addresses for a person or group; move an alias to another user or group; **bulk** create/delete from a CSV | [Aliases](https://github.com/GAM-team/GAM/wiki/Aliases) |
| Org Units | The "folders" that decide policies; OU info; move users between them; **bulk** create/delete OUs from a CSV | [Org Units](https://github.com/GAM-team/GAM/wiki/Organizational-Units) |
| Domains & Domain Aliases | Add/list domains and domain aliases; get a verification token and verify a domain | [Domains](https://github.com/GAM-team/GAM/wiki/Domains) |
| Shared Drives | Create/rename/hide/delete + membership (name-or-ID); copy or exact-match sync one drive's members to another; **bulk** create/delete/add-member/remove-member/move-to-OU from a CSV | [Shared Drives](https://github.com/GAM-team/GAM/wiki/Shared-Drives) |
| Vault | Matters, holds, exports - full eDiscovery lifecycle, including a guided Create a matter (searches, holds, exports, downloads); download or copy Google Takeout export buckets | [Vault](https://github.com/GAM-team/GAM/wiki/Vault-Takeout) |
| Public Information Requests | One request = one Vault matter: search Gmail, Drive, Chat, Calendar, Groups, Gemini and Gemini in Workspace apps together, optional holds, exports downloaded into the request's folder, then close it | [Vault](https://github.com/GAM-team/GAM/wiki/Vault-Takeout) |
| Gmail | Forwarding, delegates, send-as, filters, labels (rename/merge), IMAP/POP, signature; restore/spam/label/forward/export/import messages; send email to one user or a whole scope; **bulk** signature/vacation/forwarding-off/delegate across a scope | [Gmail](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Settings) |
| Chromebooks | Move, update, reboot, screenshot, powerwash, wipe, deprovision, inventory; **bulk** actions by OU/query/CSV; AUE dates, needs-attention, version & count reports; download device files (logs, screenshots) | [ChromeOS](https://github.com/GAM-team/GAM/wiki/ChromeOS-Devices) |
| Chrome Browsers & Policies | Chrome policies per OU (show/set/remove, schemas); managed browsers, enrollment tokens, Chrome profiles; installed-extension audit; networks; Chrome version history | [Chrome Policies](https://github.com/GAM-team/GAM/wiki/Chrome-Policies) |
| Mobile Devices | Approve, block, account-wipe, list | [Mobile](https://github.com/GAM-team/GAM/wiki/Mobile-Devices) |
| Cloud Identity Devices | Newer device API: devices and device users, approve/block/wipe, register company-owned | [Devices](https://github.com/GAM-team/GAM/wiki/Cloud-Identity-Devices) |
| Calendars | Share calendars, events, user calendar lists; swap an attendee on every meeting; **change an attendee domain on events** after a domain rename (3.03, GAM 7.51); purge events; out-of-office, working location, focus time | [Calendars](https://github.com/GAM-team/GAM/wiki/Calendars-Access) |
| Drive | List, share, unshare, info, counts; Drive labels (classification labels) and who can use them; restore/purge trashed files; folder paths, shortcuts, rename, replace contents; move a folder with only the files its owner owns (3.03, GAM 7.51); **bulk** transfer/share/unshare by query, empty trash, collect orphans, transfer a whole Drive | [Drive](https://github.com/GAM-team/GAM/wiki/Users-Drive-Permissions) |
| Classroom | Courses (create/archive/restore/delete), students/teachers (single, from group/OU, or CSV), sync, topics, announcements, student groups, guardians (invite/sync/clear), invitations, aliases | [Classroom](https://github.com/GAM-team/GAM/wiki/Classroom-Courses) |
| Google Meet | List a user's conferences; participants (attendance), recordings, transcripts; create / configure meeting spaces; end a meeting | [Meet](https://github.com/GAM-team/GAM/wiki/Users-Meet) |
| Google Forms | Show a form's questions; export a form's responses (quiz / survey); create forms, rename, open / close for responses | [Forms](https://github.com/GAM-team/GAM/wiki/Users-Forms) |
| Google Chat | Every space (admin), members, messages, search; create / rename / delete spaces; add / remove members and roles; post / edit / delete messages; status; custom emoji | [Chat](https://github.com/GAM-team/GAM/wiki/Users-Chat) |
| Google Tasks & Keep | List/create/complete/delete tasks and task lists; list/create/delete/share Keep notes, download attachments | [Tasks](https://github.com/GAM-team/GAM/wiki/Users-Tasks) |
| Google Sheets & Docs | Read a range or a spreadsheet's tabs; append/write rows from JSON; clear a range; download a Doc as JSON | [Sheets](https://github.com/GAM-team/GAM/wiki/Users-Spreadsheets) |
| Licenses | See, assign, remove, swap, and exact-match sync Google licenses (by name or SKU); **bulk** by CSV/Sheet or across an OU/group/query | [Licenses](https://github.com/GAM-team/GAM/wiki/Licenses) |
| Custom Schemas | Define and set custom user directory fields; add or remove fields on an existing schema; **bulk** set a field for many users from a CSV | [Schemas](https://github.com/GAM-team/GAM/wiki/Schemas) |
| Contacts | Domain shared contacts + personal/other contacts; dedup; contact delegates; replace an old domain in contacts; copy / move Other contacts; **bulk** import shared contacts from a CSV; **Clean up users' contacts** - departed accounts (suspended or deleted), a name such as 'Unknown Unknown', or listed addresses: find, then clean (3.02); **Remove a person from everyone's contacts** - also offered by Delete user, Suspend user and the staff hand-off (3.02) | [Contacts](https://github.com/GAM-team/GAM/wiki/Users-People-Contacts-Profiles) |
| Admin Roles & Privileges | **Admin role review** (every role with 2-Step Verification, suspended and last sign-in, plus what to look at - 2.98); list/assign admin roles, including **temporary roles that expire** (local date/time converted to UTC); create, edit, and delete custom roles; see a role's privileges | [Admin Roles](https://github.com/GAM-team/GAM/wiki/Administrators) |
| Data Transfers | Transfer a leaving user's app data to someone else | [Data Transfer](https://github.com/GAM-team/GAM/wiki/Google-Data-Transfers) |
| Reseller / Channel | For resellers / MSPs: list subscriptions, channel customers, entitlements, offers, products, SKUs; create customers and subscriptions; seats / plan / renewal; suspend, cancel, transfer | [Reseller](https://github.com/GAM-team/GAM/wiki/Reseller) |
| Marketing & Analytics | A user's Google Analytics, Tag Manager (accounts, containers, workspaces, tags, permissions), Data Studio (Looker Studio) sharing (list / share / unshare), Search Console, Business Profile, and YouTube channels | [Analytics](https://github.com/GAM-team/GAM/wiki/Users-Analytics-Admin) |
| Chrome Printers | Register, list, update, delete Chrome printers | [Printers](https://github.com/GAM-team/GAM/wiki/Chrome-Printers) |
| Buildings/Features/Rooms | Buildings, room features, bookable calendar resources - create, info, update, rename | [Resources](https://github.com/GAM-team/GAM/wiki/Resources) |
| Reports | Admin/login/drive/token activity, failed sign-ins, usage snapshots and date-range usage reports; 2SV / suspended / dormant-account reports | [Reports](https://github.com/GAM-team/GAM/wiki/Reports) |
| Security | Sign out, deprovision, 2SV, ASPs, backup codes, takeover audit, tokens; Alert Center details/delete/restore, feedback, Pub/Sub settings; S/MIME certificates; Gmail client-side encryption (CSE); email monitors |
| Access & Identity (SSO, CAA, Policies) | Third-party SAML SSO profiles, certificates, and OU/group assignments; Context-Aware Access levels; Cloud Identity policies; **Security settings by OU** (3.00); allowlisted domains | [Inbound SSO](https://github.com/GAM-team/GAM/wiki/Inbound-SSO) | [Deprovision](https://github.com/GAM-team/GAM/wiki/Users-Deprovision) |
| Email Cleanup | Scoped search / trash / delete (all mailboxes, a domain, an OU, or a group) + incident-response workflow, with an adjustable speed/threads setting | [Messages](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Messages-Threads) |
| Customer / Settings | Account-wide customer and instance settings | [Customer](https://github.com/GAM-team/GAM/wiki/Customer) |
| Diagnostics | Version, domain info, authorization / service-account check (the OAuth Setup category also shows and rotates GAM's service-account key) | [Version & Help](https://github.com/GAM-team/GAM/wiki/Version-and-Help) |

**Completeness, without the clutter** - three layers make sure *nothing* in GAM
is out of reach while the forms stay beginner-friendly:

1. **Guided forms** for the common options on every command above.
2. An **"Extra arguments (advanced)"** box on essentially every task - type any
   extra GAM flag and it's appended to the command.
3. A **"Run ANY GAM command (advanced)"** console for the full long tail
   ([full command reference](https://github.com/GAM-team/GAM/wiki)).

**Managing more than one domain?** The **Section** dropdown at the top runs any
command against a chosen `gam.cfg` section (tenant) without changing your saved default - handy for
MSPs and anyone with several Workspace domains. It lists only `gam.cfg` sections
that are genuinely separate tenants (ones with their own credentials), so
single-domain setups just see `(default)`. If the computer has GAM's
`GAMCFGSECTION` environment variable set, GAM uses that section for every
command and refuses to switch, so the dropdown shows that section, locked
(2.97).

---

## Safety and security (please read)

- **2-Step Verification backup codes are never written to the log (2.60).**
  "Show backup codes" and "Generate backup codes" show the codes on screen
  only. If you used them in 2.59 or earlier, the codes are in that day's
  `Logs\GAMGUI_*.log`; search the logs for `backupcodes` and delete those
  files.

GAMGUI runs real commands against your live Google Workspace. It's built to be
careful, but treat it with respect:

- **Run it from a folder only administrators (or you) can change (3.13).**
  Anyone who can change the folder GAMGUI or GAM runs from can swap in their
  own program, which then runs with your Google administrator sign-in. Use
  the Setup.exe install; GAMGUI warns at startup when a folder is open to
  other people and shows how to fix it - see
  [Why the installer](#why-the-installer-setupexe-is-the-safer-choice-on-windows).

- **It can do whatever your GAM can do.** GAMGUI has no permissions of its own -
  give it to people you trust with that level of access, and think about who
  should have the destructive tasks (deleting, wiping, domain-wide mail delete).
- **You always see the command first,** and destructive tasks pop a
  confirmation showing exactly what will happen.
- **"Are you sure" before anything destructive - even typed commands (2.70).**
  **Run ANY GAM command** (and a task's command you edited by hand) is read
  first: anything that deletes, removes, wipes, trashes or syncs - or a
  `batch` file GAMGUI cannot see into - asks before it runs, and the output
  says what the command does (only reads / changes something / DESTRUCTIVE).
  Same in the browser version. Since 2.71 this also covers suspending
  accounts, retiring (deprovisioning) or wiping devices, turning off 2-Step
  Verification, moving ownership, and making a domain primary - and every
  task whose command deletes, removes or cancels something asks too (15 more
  tasks, e.g. Delete label, Remove member).
- **Records before removals:** when a workflow removes sharing, it first saves
  who had access (the **Records** folder next to Logs; updates never delete
  it). Records name people and files - keep them where only IT can read.
- **Use Preview (dry run) when a task has it** - GAM shows what would change,
  and nothing does.
- **Search before you delete.** For mail cleanup, run the read-only search and
  check the count first; prefer **Trash** (recoverable ~30 days) over **Delete**
  (permanent) when unsure.
- **Test in a non-production/test domain first** when you're learning.
- **Logs can contain email addresses and message details** - store and share
  them with that in mind. **Passwords are never written to the log:** the
  value after any `password` keyword (new-user and reset passwords, S/MIME
  certificate passwords) is replaced with `********` in the log file. The
  command that runs, and the preview on screen, are unchanged.

---

## Running and building from source (Windows, macOS, Linux)

GAMGUI is a single Python file (`GAMGUI.py`) using only the standard library
(tkinter), so it runs on all three platforms. You still need GAM installed and
authorized (see [Requirements](#requirements)).

### Install with pip, like GAM (2.86)

GAM can be installed as a Python library (`pip install gam7`), and so can GAMGUI.
Python 3.10 or newer with tkinter (see below for Linux / Homebrew):

```bash
python -m pip install "gamgui[gam] @ https://github.com/GuruGabe/GAM-GUI-Overlay/archive/refs/heads/main.zip"
gamgui
```

- `[gam]` also installs **GAM as a Python library**; leave it out when GAM is
  already installed another way. A specific release: replace `heads/main` with
  `tags/2.86`.
- You get two commands: `gamgui` (the window) and `gamgui-web` (the
  [browser version](#run-in-a-browser-google-cloud-shell)).
- GAMGUI finds the `gam` that `pip install gam7` installed for the same Python
  on its own. **Settings > Install or update GAM as a Python library (pip)...**
  does that install for you - from GAMGUI.exe too, using a Python found on the
  computer.
- Settings and logs of a pip install live in a per-user folder
  (`%LOCALAPPDATA%\GAMGUI`, `~/Library/Application Support/GAMGUI`,
  `~/.local/share/GAMGUI`), never inside Python's own folders.
- Updates: when a new version is out, GAMGUI offers to update itself with pip
  (it closes, pip updates it, it starts again).

### Setting up GAM from GAMGUI (2.97)

**Settings > Set up GAM (install / authorize)...** walks through GAM's own
first-time setup, in GAM's order:

1. **Install GAM7** - on Windows GAMGUI downloads GAM's installer, checks its
   SHA-256 against GitHub's and runs it (Windows asks for administrator
   approval; GAM goes into `C:\GAM7`). On macOS / Linux it runs GAM's own
   install script (into `~/bin/gam7`).
2. **Create project** - `gam create project <admin>` (the Google Cloud project
   and service account).
3. **Authorize admin** - `gam oauth create <admin>`; **Add or remove scopes**
   runs `gam oauth update`.
4. **Check service account** - `gam user <a regular user> check
   serviceaccount` (prints the Admin console link a super admin approves).

Steps 2-4 open their own terminal window (Windows console, macOS Terminal or
the Linux desktop's terminal), because GAM opens a browser and asks
questions; finish there and click **Check again**. The window opens by itself
only when it is needed: GAM is not found, GAM has no admin sign-in yet, or a
command failed because of the sign-in (expired, missing scopes, no client
access) - then GAMGUI asks once per session.

In the **browser version** (GAM Web, e.g. in Cloud Shell) the **Set up GAM...**
link in the GAM line shows the same steps for the server. **Install GAM** runs
there (only when the server has no GAM). Steps 2-4 ask questions in a
terminal, which a web page cannot answer, so the page shows each command -
with the admin and regular user you type filled in - to paste into a terminal
on the server (in Cloud Shell, its own terminal), then click **Check again**.

### Keeping GAM itself up to date (2.88)

GAMGUI works out **how GAM was installed** on the computer and, once a day,
asks GitHub whether a newer GAM is out. If one is, it asks you and, on a yes,
updates GAM **the same way** it was installed:

| GAM was installed with | GAMGUI updates it by |
|---|---|
| the GAM7 Windows installer (or the older MSI) | GAM 7.52.02 or newer in a folder you can write to (like `C:\GAM7`): GAM's own `gam version update` - no administrator prompt (Windows' installed-apps list keeps showing the old version until GAM's installer runs again); otherwise downloading GAM's new installer, checking its SHA-256 against GitHub's, and running it (Windows asks for administrator approval) |
| the Windows zip, extracted into a folder | GAM 7.52.02 or newer: GAM's own `gam version update`; older GAM: downloading the new zip, checking its SHA-256, and replacing `gam.exe` and `lib` in that folder (your `gam.cfg` and anything else there is left alone) |
| pip (GAM as a Python library) | `pip install --upgrade gam7` |
| GAM's macOS / Linux download | GAM 7.52.00 or newer: GAM's own `gam version update` (it checks the download's SHA-256, runs the new GAM once and puts the old one back if anything fails); older GAM: GAM's install script in update mode, into the same folder |

Anything else (for example Homebrew) is left alone - GAMGUI opens GAM's
Releases page instead. **Settings > Update GAM...** checks right away; **Help >
Check for new GAM versions (once a day)** turns the daily check off. When a
task needs a newer GAM, GAMGUI offers to update GAM first. With **Help ->
Install updates automatically** on (3.04), the daily check updates GAM without
asking where that needs no administrator prompt: a zip-style GAM folder you can
write to, pip, macOS / Linux GAM 7.52.00+, or a Windows GAM 7.52.02+ (also from
GAM's installer) in a folder you can write to. A GAM in Program Files still asks
(Windows needs administrator approval).

The browser version does the same for the GAM on its server: the GAM line at
the top of the page says when a newer GAM is out, and **Update GAM...** updates
it the way it was installed - in Google Cloud Shell that is normally GAM's own
install script (`~/bin/gam7`) - with the output on the page and a Stop button.

### Run without building (simplest)

Requires Python 3.10+ **with tkinter**:

- **Windows** - tkinter is included with the python.org installer:
  ```bat
  py GAMGUI.py
  ```
- **macOS** - the python.org installer includes tkinter. If you use Homebrew
  Python, add it first with `brew install python-tk`:
  ```bash
  python3 GAMGUI.py
  ```
- **Linux** - install tkinter from your package manager, then run it:
  ```bash
  # Debian/Ubuntu:
  sudo apt install python3 python3-tk
  # Fedora/RHEL:
  sudo dnf install python3 python3-tkinter
  # Arch:
  sudo pacman -S tk
  python3 GAMGUI.py
  ```

### Build a standalone app (PyInstaller)

Install PyInstaller once: `pip install pyinstaller` (or `pip3 install ...`).

- **Windows:**
  ```bat
  Build-EXE.bat
  ```
- **macOS / Linux:**
  ```bash
  chmod +x build-app.sh
  ./build-app.sh
  ```

Both scripts run `extract_tcl.py` and then PyInstaller in one-folder mode. The
result is `dist/GAMGUI/` - copy the whole folder and keep it together (on macOS
you also get a `dist/GAMGUI.app` bundle). Run `dist/GAMGUI/GAMGUI` (or the
`.app`).

Prefer the raw PyInstaller command?

```bash
# Python 3.13 or earlier (Tcl/Tk 8.6):
pyinstaller --onedir --windowed --name GAMGUI GAMGUI.py

# Python 3.14+ (Tcl/Tk 9): extract the Tcl data first, then bundle it.
python3 extract_tcl.py
pyinstaller --onedir --windowed --name GAMGUI \
    --add-data "build_res/_tcl_data:_tcl_data" \
    --add-data "build_res/_tk_data:_tk_data" \
    GAMGUI.py
```

macOS/Linux use a colon (`:`) in `--add-data`; Windows uses a semicolon (`;`).

### Why the extract step (Python 3.14+)

Tcl/Tk 9 stores its script library inside the Tcl shared library as a virtual
zip filesystem, which PyInstaller doesn't bundle on its own - without it the app
crashes at startup with `Tcl data directory _tcl_data not found`.
`extract_tcl.py` copies that library to disk (and drops the `.enc` encoding
tables, which some endpoint security blocks) so PyInstaller can bundle it. On
Python 3.13 or earlier you can skip it.

### macOS: "cannot be verified" or "damaged"

GAMGUI is free and is not signed with a paid Apple Developer ID or notarized by
Apple, so macOS warns the first time you open it.

> **Releases 2.49 and earlier:** a packaging bug made macOS call the app
> **"damaged"** (the version number was written into the app after it was
> signed, which breaks the signature). **Fixed in 2.50** - download 2.50 or
> later from the Releases page.

To open it the first time (you only do this once):

- **macOS 15 Sequoia and later:** double-click GAMGUI and click **Done** on the
  warning. Open **System Settings -> Privacy & Security**, scroll down to
  *"GAMGUI was blocked..."*, click **Open Anyway**, and confirm with your
  password. After that it opens normally.
- **macOS 14 and earlier:** right-click (Control-click) GAMGUI, choose **Open**,
  then **Open** again.
- **Or in Terminal** - removes the "downloaded from the internet" flag from this
  one app:

  ```bash
  xattr -dr com.apple.quarantine /Applications/GAMGUI.app
  ```

Only do this for a copy downloaded from this project's Releases page. Each
release lists a SHA-256 for every download; check yours with
`shasum -a 256 GAMGUI-<version>.dmg`.

Built it yourself from source? Clear the flag on your build instead:
`xattr -dr com.apple.quarantine dist/GAMGUI.app`

### Pointing GAMGUI at your gam.cfg

GAMGUI never reads your credentials - it runs your `gam`, and `gam` finds its
own `gam.cfg`: in the folder named by the `GAMCFGDIR` environment variable, or
in `~/.gam` when that is not set. The status line under the top buttons shows
which `gam.cfg` is in use and **which Google account GAM signs in as** (2.65)
- checked again whenever you change the gam.cfg or the Section.

> Why the account matters: when a task saves its results to a Google Sheet,
> the file lands in **that account's** Drive, and GAM emails it a link unless
> `todrive_noemail = true` is set in `gam.cfg`. Two configs can look alike but
> sign in as different accounts.

**On a Mac, an app opened from Finder or the Dock does not see a `GAMCFGDIR`
set in `~/.zshrc`** (or the Terminal's PATH), so `gam` works in Terminal but
not in GAMGUI. Fix it once inside GAMGUI:

1. Click **Locate gam.cfg...** (top right, or **Settings -> Locate
   gam.cfg...**) and pick your `gam.cfg`. (The default `~/.gam` is hidden: the
   picker opens there when it exists; **Cmd+Shift+.** shows hidden folders and
   **Cmd+Shift+G** types a path.)
2. Confirm with **Diagnostics -> GAM version (extended)** - its
   `Config File:` line shows the `gam.cfg` GAM is using.

GAMGUI saves the choice and sets `GAMCFGDIR` for every `gam` it starts, and
**Save as script...** writes the same folder into the script so a scheduled run
uses the same configuration. **Settings -> Use GAM's default gam.cfg
location** undoes it; **Settings -> Where is my gam.cfg?** explains the current choice.

---

## Run in a browser (Google Cloud Shell)

The desktop app draws a window, which needs a graphical display - so it can't
run in a headless terminal like [Google Cloud Shell](https://cloud.google.com/shell).
For that, use **`gam_web.py`**: a browser version that reuses the same task
catalog and command builder, runs `gam` on the server, and shows the output in
your browser. It uses only the Python standard library - no pip installs, no
tkinter, no display needed.

1. Open **Google Cloud Shell** and make sure GAM is installed and authorized
   there (see GAM's
   [install guide](https://github.com/GAM-team/GAM/wiki/How-to-Install-GAM7);
   `gam version` should work).
2. Get the code and run the web server:
   ```bash
   git clone https://github.com/GuruGabe/GAM-GUI-Overlay
   cd GAM-GUI-Overlay
   python3 gam_web.py
   ```
3. Click **Web Preview** (top-right of Cloud Shell) -> **Preview on port 8080**.
   The GUI opens in a new browser tab.

Notes:

- It binds to `127.0.0.1` only and is reached through Cloud Shell's authenticated
  Web Preview proxy, so it is not exposed on the network. It runs *your* `gam`
  with *your* authorization and stores no credentials.
- **Only its own page can use it.** Each start creates a random session token
  that is built into the page; every request must carry it, must be JSON, and
  must use an expected hostname (localhost, 127.0.0.1, or Cloud Shell's
  preview host). Another website open in the same browser cannot send it
  commands. If you reach it through a different hostname, list it in
  `GAMWEB_ALLOWED_HOSTS` (comma separated).
- **Same conveniences as the desktop app:** a task search box, a **GAM docs**
  link on every task, forms pre-filled with their defaults, and a live command
  preview.
- **Pick... lists (2.83):** boxes that take a user, group, OU, admin role,
  Classroom course, Chrome browser, printer, building, room, alias or mobile
  device have a **Pick...** button, just like the desktop app. The lists come
  from read-only `gam print` commands run on the server and are kept until you
  click **Refresh list**.
- **Dates and times use YOUR time zone,** not the server's (Cloud Shell runs in
  UTC): the page sends your browser's time zone so, for example, a temporary
  admin role set for 5:00 PM expires at 5:00 PM where you are.
- Use a different port with `PORT=8081 python3 gam_web.py` (Web Preview supports
  8080-8084).
- It works the same on any Linux/macOS box with Python 3 and GAM - open
  `http://127.0.0.1:8080/` in a local browser.
- The **Incident response (Email Cleanup)** workflow *is* included - it's the
  red item at the bottom of the task list. It searches every mailbox, shows the
  count, waits for you to type DELETE, then deletes by exact Message-ID and
  pulls Gmail/Drive audit reports (evidence is saved on the server).
- **Compromised account response (2.84)** is included too - the red item below
  it. It runs the same steps as the desktop app (lock and sign out, save the
  evidence on the server, remove app passwords and app access, IMAP / POP off,
  optional suspend) after you type CONTAIN, or only collects the evidence. If
  a phishing email started it, a button opens Incident response with that
  email's From and Subject filled in. The *Compromised account checklist*
  (steps GAM cannot do) is its own item too.
- **Find & PERMANENTLY delete a message from ONLY the mailboxes that have it**
  and the read-only **Mailbox takeover audit** are included too (2.84) - the
  same commands as the desktop app.
- **Drive sharing workflows (2.84):** *Transfer My Drive*, *Move a user's Drive
  INTO a NEW Shared Drive*, *Find outside sharing on Shared Drives*, *Remove
  outside sharing listed in a report*, *Put back sharing from an undo file*,
  *PERMANENTLY delete a file from EVERYONE's Drive* and *Remove access to an
  OUTSIDE file* are in their usual categories, with the same forms and steps
  as the desktop app (both run `gam_workflows.py`). Their questions appear on
  the page - Yes / No, or a word to type such as DELETE - and **Stop** ends the
  running step (an account that was switched on for the run is still put
  back). Reports, undo files and records are saved on the server; a CSV box
  takes a path on the server (the scan prints its report's path).
- **Accounts and admins (2.84):** *Staff departure hand-off*, *Set up an
  administrator* and *Edit a DLP detector's URL or word list* work the same
  way as the desktop app. The admin page reads your roles from Google on the
  server; a new account's password is masked in every command shown, and its
  sign-in details appear once at the end.
- **Year-end and bulk (2.85):** *Archive ALL active Classrooms*, *Retire
  Chromebooks*, *Bulk add/remove licenses* (from a CSV file on the server or
  a Google Sheet) and both **Chromebook OU rollovers** ('Class of' OUs and
  grade-named OUs). For a rollover, *Find* reads the OU tree and counts the
  Chromebooks on the server, the plan shows what will move, and *Run* (type
  ROLLOVER) works the plan out again on the server. The school year and the
  grade-OU steps that already ran are remembered in `gamweb-rollover.json`
  next to the records, so a finished step never runs twice. Since 2.85
  every multi-step workflow works in the browser version.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Top bar shows `gam: (not found)` | Click **Locate gam.exe...**, or install GAM the standard way so it's on the PATH. |
| A `.sh` report script doesn't run from cron (Mac/Linux) | Use the script's full path in the crontab line, make it executable (`chmod +x`), and run it once by hand. cron has a minimal environment, so the script sets GAM's path (and `GAMCFGDIR`, if you picked a gam.cfg) itself. |
| A scheduled report script doesn't start from Task Scheduler | Keep the script in a folder whose path has no `& ( ) % ^ !` (e.g. `C:\Users\<you>\GAM-Scripts`; a folder made at the top of `C:` can be changed by any signed-in user, so a script there that runs as an admin is not safe); GAMGUI warns when you save to such a folder. Make sure the task's "Run as" account can read your GAM config folder. |
| `gam` works in Terminal but not in GAMGUI (Mac), or GAMGUI uses the wrong tenant | **Locate gam.cfg...** (top right) - see [Pointing GAMGUI at your gam.cfg](#pointing-gamgui-at-your-gamcfg). |
| "Windows protected your PC" on launch | The app isn't code-signed. Click **More info -> Run anyway**. |
| `is quoted with curly (smart) quotes` (GAM 7.56 and newer) | A value was pasted with curly quotes from Word, Outlook or a chat. Retype them as straight quotes in that box, or in the CSV or batch file. GAMGUI fixes curly double quotes in address boxes, the advanced box and **Run ANY GAM command** by itself. |
| `yubikey_pin is "prompt" but there is no terminal` (GAM 7.56 and newer) | GAM's service account key is on a YubiKey that asks for its PIN, and GAMGUI runs GAM without a terminal. Run the command in a terminal, or in a Command Prompt run `set GAM_YUBIKEY_PIN=<your PIN>` (macOS / Linux: `export`) and start GAMGUI from that same window - the PIN lasts until the window closes. Never save the PIN as a permanent environment variable. |
| After updating GAM, the top bar shows a different `gam` folder | GAM's Windows installer is moving GAM from `C:\GAM7` to `C:\Program Files\GAM7` ([GAM issue #2091](https://github.com/GAM-team/GAM/issues/2091)). GAMGUI finds and saves the new place by itself. Updating GAM there needs administrator approval, and your own scripts that call `C:\GAM7\gam.exe` need the new path. |
| Commands return authorization errors | GAM isn't fully set up. Run **Diagnostics -> OAuth info** and re-authorize GAM. |
| App won't start after unzipping | Keep `GAMGUI.exe` and its `_internal` folder together in one folder. |
| A domain-wide search shows `exit code 50` or `60` | Normal on big domains - some mailboxes are always skipped; the results are still valid. |
| `Tcl data directory _tcl_data not found` (building yourself) | Run `extract_tcl.py` before PyInstaller, or just use `Build-EXE.bat`. |

---

## Project files

| File | Purpose |
|------|---------|
| `GAMGUI.py` | The application window (standard library only) |
| `gam_catalog.py` | The task catalog, command builder, and Save-as-script generator |
| `gam_reports.py` | The Report builder's reports and scheduled-script generator |
| `gam_update.py` | The macOS / Linux in-app updater (Windows uses `updategamgui.ps1`) |
| `extract_tcl.py` | Build helper: bundles Tcl/Tk data for Python 3.14+ |
| `Build-EXE.bat` | One-command build (Windows) |
| `build-app.sh` | One-command build (macOS / Linux) |
| `gam_web.py` | Browser version for headless use (Google Cloud Shell) |
| `pyproject.toml` | Makes GAMGUI pip-installable (`pip install "gamgui[gam] @ ..."`) |
| `gam_config.py` | Edit gam.cfg: the everyday settings, every setting GAM knows, and the file as text |
| `gam_workflows.py` | The Drive sharing, hand-off and set-up-an-admin workflows, shared by the desktop app and the browser version |
| `gam_install.py` | How GAM itself was installed, and updating it the same way |
| `gam_setup.py` | Set up GAM: installing GAM7, creating the project, authorizing, checking the service account |
| `HOW-TO-GUIDE.txt` | Plain-English guide for non-technical users |
| `README.txt` | Full reference and troubleshooting |
| `CHANGELOG.txt` | Version history |
| `NOTES.md` | Development notes, roadmap, known limitations |

---

## Contributing

Issues and pull requests are welcome. `GAMGUI.py` uses a data-driven task
catalog (the `TASKS` dictionary), so adding a task is a few lines and needs no
new code. Please keep the app dependency-free (standard library only) so it
stays easy to build and audit.

## License and disclaimer

Created by Gabriel Clifton. Licensed under the
[Apache License 2.0](LICENSE).

GAMGUI runs real administrative commands against a live Google Workspace through
GAM. Review the command preview before running, and test in a non-production
domain first. Provided **as-is, without warranty**. This is an independent
project and is **not affiliated with or endorsed by** the GAM project or Google.
