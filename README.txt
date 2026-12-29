================================================================================
  GAMGUI - A GRAPHICAL FRONT-END FOR GAM7
  Author: Gabriel Clifton
================================================================================

  This is the full reference manual. New, non-technical users should start
  with HOW-TO-GUIDE.txt (a plain-English walkthrough) and README.md (the
  illustrated overview with screenshots).

1. WHAT THIS PROGRAM DOES
   GAMGUI is a point-and-click front end for GAM7, the command line tool for
   Google Workspace administration (https://github.com/GAM-team/GAM).
   It presents almost 900 admin tasks as fill-in-the-blank forms across 41
   categories, plus a "Run ANY GAM command (advanced)" console that accepts
   any GAM command not built into a form. You get GAM's power without
   memorizing commands. It is built for anyone who uses GAM - schools,
   businesses, nonprofits, and resellers/MSPs alike.

   The categories are: OAuth Setup, Common Tasks, Users, Groups, Aliases,
   Org Units, Domains & Domain Aliases, Chromebooks, Chrome Browsers &
   Policies, Gmail, Calendars, Drive,
   Shared Drives, Classroom, Google Meet, Google Forms, Google Chat, Google
   Tasks & Keep, Google Sheets & Docs, Licenses, Vault, Public Information
   Requests, Mobile Devices, Cloud Identity Devices, Custom Schemas, Contacts,
   Admin Roles & Privileges, Data Transfers, Reseller / Channel, Marketing &
   Analytics, Chrome Printers, Buildings, Features & Rooms, Customer /
   Settings, Reports, Security, Access & Identity (SSO, CAA, Policies),
   Compromised Account, Email Cleanup, GAM Scripts (Ross Scroggs), Bulk /
   Batch, and Diagnostics.

   Not covered, because GAM itself does not manage them: Google Voice (only
   its license SKUs, which ARE covered under Licenses), Google Sites, and
   Cloud Storage buckets.

   BULK ACTIONS: many categories include BULK tasks that act on many objects
   at once. They share a target picker - point an action at an OU, an OU and
   its sub-OUs, a group, a search query, a CSV column, or everyone. Examples:
     - Users:       bulk create from a CSV; bulk suspend / unsuspend / move to
                    an OU / change any attribute across a scope.
     - Gmail:       set a signature, set/clear an auto-reply, turn OFF
                    auto-forwarding, add/remove a delegate across a scope.
     - Chromebooks: bulk move / disable / deprovision / reboot / powerwash /
                    wipe by OU, query, or CSV; import asset tags from a CSV.
     - Drive:       bulk transfer / share / unshare files matching a query;
                    empty trash; collect orphaned files; transfer a whole Drive.
     - Groups:      bulk add / remove members; add/remove one user across many
                    groups; create / delete groups from a CSV.
     - Classroom:   add students/teachers from a group, OU, or CSV; bulk create
                    courses; bulk invite guardians.
     - Licenses:    exact-match sync of a license to a scope (adds it to users
                    in the scope, removes it from everyone else).
     - Photos:      set profile photos for a whole scope from a folder of
                    images named after each user.
     - Email:       send the same message to every user in a scope.

   EVERYDAY TASKS ADDED IN 2.40 (by category):
     - Gmail:       restore messages from Trash; mark as spam; add/remove a
                    label on matching messages (remove UNREAD = mark read,
                    remove INBOX = archive); forward matching messages; export
                    them to .eml files; import an .eml; rename a label;
                    rename/merge labels by pattern; send email as a user.
     - Drive:       restore a trashed file or every trashed file matching a
                    query; permanently purge a trashed file; create a nested
                    folder path; create a shortcut; rename; replace a file's
                    contents from this PC (keeps its ID, link, and sharing).
     - Users:       download / set / delete a profile photo; check whether an
                    address is an unmanaged (personal) account on your domain;
                    invite it to join; check or cancel the invitation.
     - Calendars:   swap one attendee for another on every matching event;
                    purge selected events (a selector is REQUIRED - see the
                    safety note below); import an event by iCalUID; create
                    out-of-office, working location, and focus time entries,
                    and remove them.
     - Groups:      check whether a user is in one or more groups (optionally
                    through nested groups); a user's role in a group.
     - Org Units:   OU info (details and users, optionally sub-OUs).
     - Classroom:   sync a student's guardians to an exact list; clear a
                    student's guardians or pending invitations.
     - Contacts:    remove duplicate addresses; list / add / remove contact
                    delegates.
     - Admin Roles: a role's privileges; rename/edit or delete a custom role.
     - Buildings, Features & Rooms: building info and update; rename a
                    feature; room/resource info and update.
     - Chrome Printers: update a printer.
     - Reports:     usage reports (per user or whole organization) for a date
                    range; list the usage-report parameter names.
     - Security:    Alert Center alert details; delete or restore an alert.
     - Google Tasks & Keep (NEW category): list, create, complete, rename, and
                    delete tasks and task lists; clear completed tasks; list,
                    create, delete, and share Keep notes; download a note's
                    attachments.
     - Google Sheets & Docs (NEW category): read a range or a spreadsheet's
                    tabs (to screen, Sheet, or CSV); append rows or write
                    values from a JSON file; clear a range.

   SECURITY AND IDENTITY TASKS ADDED IN 2.41 (by category):
     - Chrome Browsers & Policies (NEW category): show / set / remove Chrome
                    policies for an OU; look up policy schemas; managed
                    Chrome browsers (info, move, annotate, delete); browser
                    enrollment tokens (create, list, revoke); managed Chrome
                    profiles (list, info, delete, clear cache / cookies);
                    installed apps and extensions and which devices have one;
                    wallpaper / avatar images; managed networks from JSON.
     - Access & Identity (SSO, CAA, Policies) (NEW category): SAML SSO
                    profiles (create, update, delete), IdP signing
                    certificates, SSO on/off for an OU or group; Context-
                    Aware Access levels (IP ranges, countries, custom rule);
                    Cloud Identity policies (list, info, create/update from
                    JSON, delete); allowlisted domains.
     - Groups:      Cloud Identity view - security groups, dynamic groups
                    (members by query), lock / unlock, members that EXPIRE on
                    a date, member lists with expirations.
     - Security:    S/MIME certificates (list, upload, default, delete);
                    Gmail client-side encryption key pairs and identities;
                    Alert Center Pub/Sub settings and feedback; email
                    monitors (Email Audit API); delete backup codes.
     - Drive:       Drive labels (classification labels) and who can use them.
     - Shared Drives: copy one drive's members to another, or sync them to
                    an exact match.
     - Chromebooks: download device files (logs, screenshots).
     - Domains:     get a verification token; verify a domain.
     - OAuth Setup: show GAM's service-account keys; rotate the key (you
                    choose whether old keys are kept, replaced, or deleted).
                    COPY oauth2service.json FIRST (3.09): with GAM older than
                    7.55.00, if your organization blocks service account key
                    uploads, GAM empties the key in that file, and the replace
                    choices still delete the old keys (GAM issue #2075).
                    GAMGUI warns before these commands on those versions.

   COLLABORATION AND RESELLER TASKS ADDED IN 2.42 (by category):
     - Google Chat: list every space in the organization (admin, 'asadmin'),
                    a space's members, its messages, and search messages;
                    create / rename / delete spaces; add / remove members and
                    change roles; post / edit / delete messages as a user or
                    as GAM's Chat bot; show / set Chat status; custom emoji.
                    NOTE: Google requires GAM's Chat bot for ANY Chat task -
                    run  gam setup chat  once (GAM wiki: Users - Chat).
                    FIXED: the v2.38 'admin' space/member lists used the bot
                    form (only spaces the bot is in) and 'List a user's Chat
                    messages' left out the required space.
     - Google Meet: create a meeting space with join rules; change its
                    settings; space info; end a running meeting.
     - Google Forms: create a form (optionally a quiz); rename; open or close
                    it for responses.
     - Google Sheets & Docs: download a Google Doc as JSON (Docs API).
     - Reseller / Channel: customer info / create / update; subscription
                    info / create; change seats, plan, or renewal; suspend,
                    activate, start paid service; cancel, downgrade, or
                    transfer to direct.
     - Marketing & Analytics: Tag Manager containers, workspaces, tags, and
                    permissions; share / unshare Looker Studio assets (now
                    called Data Studio again, 2.79);
                    Search Console sites; verified web resources; Business
                    Profile accounts.
     - Vault:       download or copy a Google Takeout export bucket; download
                    one Cloud Storage file.
     - Chrome Browsers & Policies: Chrome version history.
     - Gmail:       show a user's signature; Gmail filter details.

   COMPLETENESS SWEEP IN 2.43 (by category):
     - Users:       hide / show a user in the shared directory; is a user
                    shown; list directory profiles; is a user suspended.
     - Aliases:     move an alias to another user or group.
     - Groups:      sync a user's groups to an exact list (removes them from
                    every other group - optionally limited to one domain).
     - Gmail:       create a draft in a user's mailbox; archive matching
                    messages into a Google Group.
     - Calendars:   show out-of-office / working location / focus time;
                    event details.
     - Drive:       upload a file from this PC (optionally converting to a
                    Google Doc / Sheet / Slides); full file details with
                    folder path; a file's folder tree; apply or remove a
                    Drive label on a file.
     - Shared Drives: Shared Drive details (admin).
     - Chromebooks: device telemetry (battery, storage, CPU, memory); the
                    result of a remote command; count devices in a scope.
     - Cloud Identity Devices: delete a device user.
     - Org Units:   is this OU empty? (check before deleting).
     - Custom Schemas: add or remove a field on an existing schema.
     - Buildings, Features & Rooms: delete a feature.
     - Contacts:    replace an old domain in a user's contacts; copy or move
                    Other contacts into My Contacts.
     - Contacts (3.02): clean up users' contacts (departed accounts, a name,
                    listed addresses - find, then clean); remove a person
                    from everyone's contacts (also a box on Delete user and
                    Suspend user, and a hand-off step).
     - Classroom:   list student-group members; delete all student groups.
     - Vault:       copy a saved search to another matter.
     - Google Tasks & Keep: task details; move a task; Keep note details.
     - Google Sheets & Docs: create a spreadsheet from JSON.
     - Domains:     domain alias info; make a domain the primary domain.
     - Google Chat: message details.

   WHAT IS STILL CONSOLE-ONLY (use "Run ANY GAM command"): GAM's own setup
   and plumbing - creating GCP projects and service accounts, OAuth
   create / refresh / export, enabling APIs, YubiKey keys, and 'gam setup
   chat'. Plus a few rarely used variants (Chat sidebar sections, Gmail label
   operations by internal label ID, domain shared-contact photos).

   TEMPORARY ADMIN ROLES (2.45): Admin Roles & Privileges > "Assign a
   TEMPORARY admin role" (whole domain or one OU) grants a role that Google
   removes automatically at the expiration.
     - Type the expiration DATE as YYYY-MM-DD, MM-DD-YYYY, or M/D/YYYY.
     - Type the TIME as 24-hour (17:30) or 12-hour (5:30 PM), or leave it
       blank for midnight at the START of that date.
     - Both are in THIS computer's time zone. GAMGUI converts them to UTC
       ("Zulu", e.g. 2026-10-31T22:00:00Z) - the format Google's API needs -
       using the daylight-saving offset in effect on the date you enter. The
       converted time is what you see in the command preview.
     - The expiration must be in the future and within one year; GAMGUI
       refuses to build the command otherwise.
     - Requires GAM 7.48.06 or newer ('gam create admin ... expires').
     - 2.46: the same local date/time entry is now used by Groups > Add a
       member who expires on a date, Chrome Browsers & Policies > Create a
       browser enrollment token (optional expiration), Calendars > Create
       focus time (a date plus local start and end times), and Google Tasks
       & Keep > Create a task (the due date is date-only and is written as
       midnight UTC with NO time-zone shift, so it never moves a day).
     - "List admin role assignments" shows the end time in the
       expirationDetails.expireTime column (in gam.cfg's time zone - UTC
       unless you changed it).

   PASSWORDS ARE MASKED IN THE LOG: the value after any "password" keyword
   (new-user and reset passwords, S/MIME certificate passwords) is written to
   the session log as ******** . The command that runs is not changed.

   REQUIRED FREE-TEXT BOXES: a few tasks have a required free-text box (for
   example "Which events" on Purge specific events, or "Changes" on Update a
   building). Time values follow GAM's formats: a full time needs a time
   zone, e.g. 2027-01-05T09:00:00-06:00 (or Z for UTC); a Google Tasks due
   date is written 2027-01-15T00:00:00Z; many time fields also accept a
   relative value such as +90d. GAMGUI refuses to build the command if that box is empty,
   because leaving it off could change what GAM does (purge events with no
   selector purges EVERY event on the calendar). When a value in one of these
   boxes contains spaces, wrap it in DOUBLE quotes, e.g. query "Old Meeting".

   INCIDENT RESPONSE (Email Cleanup category): search every mailbox (or a
   domain / OU / group) for a malicious message (read-only preview), then
   trash or permanently delete matches with a per-mailbox limit as a seatbelt.
   The "Full incident-response workflow" runs the complete cleanup: 1) a scoped
   search saved to an evidence CSV, 2) a confirmation showing the hit count and
   requiring you to type DELETE, 3) deletion by exact Message-ID when available
   (falling back to the From+Subject query), 4) optional Drive sweep of the
   attachment, and 5) Gmail/Drive audit report pulls for the lookback window.
   All evidence is saved to a timestamped Incident folder under Logs, and
   canceling at the confirmation keeps the evidence while deleting nothing.

   For every task GAMGUI:
     - Builds the exact gam command from your form entries
     - Shows it in an editable preview BEFORE anything runs (so you learn the
       command, and can tweak it)
     - Runs it through YOUR gam executable and streams the output live
     - Requires an extra typed/dialog confirmation for destructive actions
     - Offers "Preview (dry run)" on 41 tasks (2.66): GAM shows what a real
       run would change, and changes nothing
     - Logs everything to a session log file

   GAMGUI never talks to Google itself and holds no credentials. All authority
   comes from your existing GAM authorization. If GAM is not set up, GAMGUI
   cannot do anything.

2. REQUIREMENTS
   - Windows 10/11 (prebuilt app). From source: any OS with Python 3.10+ and
     tkinter (macOS/Linux work too; see item 3).
   - GAM7 installed and authorized for your domain.
   - Admin rights: only whatever your gam commands themselves need. (Updating
     the Setup.exe install also needs Windows administrator rights - see item 9.)
   - Network access: what gam itself uses, plus api.github.com / github.com for
     the optional update check.

   FOR NON-TECHNICAL USERS: see HOW-TO-GUIDE.txt in this folder - a full
   plain-English walkthrough written for coworkers who have never used GAM or a
   command line. Hand that file to new users before their first use.

3. HOW TO GET AND RUN IT
   From the Releases page (https://github.com/GuruGabe/GAM-GUI-Overlay/releases)
   choose ONE Windows option:

   INSTALLER (RECOMMENDED):
     a. Download GAMGUI-<version>-Setup.exe and run it (needs admin rights).
     b. It installs to C:\Program Files\GAMGUI, which only administrators can
        change, creates Start-Menu and desktop shortcuts, and registers in
        Add/Remove Programs. Launch it from the shortcut. Settings and logs
        go to each person's own %LOCALAPPDATA%\GAMGUI.

   PORTABLE:
     a. Download GAMGUI-<version>-Windows.zip and unzip it.
     b. Keep the whole GAMGUI\ folder together (GAMGUI.exe needs the _internal\
        folder next to it). Keep it in a folder only you can change,
        such as C:\Users\<you>\GAMGUI\ - NOT a folder made at the top of
        C: (like C:\GAM7) or a shared network folder, which other people
        can change.
     c. Launch GAMGUI.exe. gam.exe is found automatically when GAM is installed
        normally (C:\Program Files\GAM7 with newer GAM
        installers - GAM issue #2091 - or C:\GAM7). If not, click "Locate gam.exe..." (top right); the
        choice is saved in gamgui.ini.

   WHY THE INSTALLER IS THE SAFER CHOICE
     A program is only as safe as the folder it runs from. C:\Program Files
     can be changed only by administrators. A folder made at the top of C:
     (C:\GAM7, C:\Tools...) gives every signed-in user (Authenticated Users)
     permission to change it, and a network share can be changed by anyone
     who can write to the share.
     GAMGUI runs GAM, and GAM signs in to Google as YOU - usually a super
     administrator. Anyone who can change the folder can replace GAMGUI.exe
     or gam.exe, or add a file the program loads at start (a portable copy
     loads Python from its _internal\ folder). Nothing looks different; the
     next time an administrator starts it, their code runs with that
     administrator's Windows rights and Google sign-in. On a school computer
     that can be any student or staff account, or a compromised one.
     The installer also: keeps each person's settings and logs in their own
     %LOCALAPPDATA%\GAMGUI; updates by re-running the new Setup.exe (checked
     against the release's SHA-256, one administrator prompt); uninstalls
     from Add/Remove Programs. Since 3.11 an elevated update starts only the
     Program Files copy, never a portable one.
     Portable is still fine in a folder only you can change (your profile, a
     USB drive you keep).

   THE FOLDER WARNING (3.13, Windows)
     A moment after it starts, GAMGUI checks whether other people can change
     the folder GAMGUI or GAM runs from (it only READS the permissions). If
     they can, a window names the folder and the group and offers:
       How to fix...        two ways: install with Setup.exe (for GAM: the
                            GAM installer that uses Program Files), or keep
                            the folder and secure it - five icacls commands
                            for a Command Prompt opened with "Run as
                            administrator" ("Copy the commands" button).
       Remind me next time  closes the window.
       Don't warn me about these folders
                            accept the risk for these folders (remembered
                            in gamgui.ini, folder_warning_ignore); a
                            different folder still warns.
     Help > Warn at startup about folders other people can change: on/off for
     good (gamgui.ini folder_warning). Help > Check for folders other people
     can change...: check any time. After securing a folder, anything that
     writes into it (a portable copy's updater, scripts that save logs there)
     needs "Run as administrator". The browser version shows a banner.

   Windows may warn about an unrecognized app because it is not code-signed;
   choose "More info -> Run anyway".

   macOS (.dmg) and Linux (.deb / .rpm / .tar.gz) builds are attached to each
   release as well.

   MACOS FIRST LAUNCH: GAMGUI is not signed with a paid Apple Developer ID or
   notarized, so macOS warns once ("cannot be verified"):
     - macOS 15 Sequoia and later: open it, click Done, then System Settings
       -> Privacy & Security -> "GAMGUI was blocked..." -> Open Anyway, and
       enter your password.
     - macOS 14 and earlier: right-click (Control-click) GAMGUI -> Open ->
       Open.
     - Or in Terminal: xattr -dr com.apple.quarantine /Applications/GAMGUI.app
   Releases 2.49 and earlier had a packaging bug that made macOS say the app
   is "DAMAGED" - fixed in 2.50; download 2.50 or later.

   MACOS: POINTING GAMGUI AT GAM AND gam.cfg (2.52): an app opened from
   Finder or the Dock does not get the Terminal's PATH or a GAMCFGDIR set in
   ~/.zshrc. GAMGUI now also looks for gam in GAM7's default ~/bin/gam7/gam.
   If your gam.cfg is not in ~/.gam, click Locate gam.cfg... (top right,
   2.54) and pick it (Cmd+Shift+. shows hidden folders; Cmd+Shift+G types a
   path). Check any download
   against the SHA-256 in its release notes (shasum -a 256 <file>).

   FROM SOURCE (Windows/macOS/Linux):
     a. Install Python 3.10+ (python.org; on Linux also install python3-tk).
     b. python GAMGUI.py

   BUILDING THE APP YOURSELF (Windows):
     a. py -m pip install pyinstaller
     b. Run Build-EXE.bat. It first runs extract_tcl.py (which pulls the
        Tcl/Tk 9 libraries out of the DLL's zip filesystem - required on
        Python 3.14, or the build crashes with "_tcl_data not found"), then
        builds the one-folder app with those libraries bundled.
     c. The result is dist\GAMGUI\ - copy the whole folder to its home.
     The one-folder (not single-file) layout is intentional: the single-file
     build crashed intermittently on Python 3.14 (Tcl/Tk 9).

4. OPTIONS AND SETTINGS
   GAMGUI takes no command line parameters. Settings live in gamgui.ini (next
   to the program for a portable copy, or in %LOCALAPPDATA%\GAMGUI for an
   installed copy that cannot write to Program Files):
     - gam_path       : the gam executable to use (set via Locate gam.exe...).
                        If blank or missing, GAMGUI looks next to itself, on
                        the PATH, then in GAM7's default install folder
                        (C:\GAM7 on Windows; ~/bin/gam7 on macOS/Linux).
     - SIGNS IN AS (2.65): the status line under the top buttons shows the
                        gam program, the gam.cfg in use, and the Google
                        account GAM signs in as (from 'gam [select
                        <section>] oauth info', run in the background at
                        start-up and whenever the gam.cfg or Section
                        changes). Uploads to Google Sheets land in that
                        account's Drive, and GAM emails it a link unless
                        todrive_noemail = true in gam.cfg.
     - gam_cfg_dir    : Locate gam.cfg... (top right, or the Settings menu)
                        - the folder holding the gam.cfg you picked (GAM only
                        reads a file named exactly gam.cfg). When set, GAMGUI sets the
                        GAMCFGDIR environment variable for every gam it starts
                        and writes it into saved scripts (which stop with exit
                        code 3 if gam.cfg is missing there). Blank = GAM's own
                        default: GAMCFGDIR if set, else ~/.gam (checked in
                        GAM's source). The top bar shows the folder in use and
                        why; Settings -> Where is my gam.cfg? explains it.
     - dark_mode      : View -> Dark mode (a soft low-contrast dark theme).
     - check_updates  : Help -> Check for updates at startup (on by default).
     - auto_install_updates : Help -> Install updates automatically (no
                        question) (3.04, off by default). Updates found at
                        startup - GAMGUI's and GAM's - are installed without
                        asking where no administrator prompt is needed.
                        silent_update_pending / silent_update_failed are kept
                        by GAMGUI to notice an automatic update that did not
                        finish (it then asks before trying that version again).
     - text_size      : View -> Larger text / Smaller text / Normal text size
                        (Ctrl +, Ctrl -, Ctrl 0). A step number from 0 to 6;
                        1 is normal size.
   Favorites and the Recent list are kept in gamgui_tasklists.json in the same
   folder as gamgui.ini. Deleting that file simply empties both lists.

   BROWSER VERSION (gam_web.py) - 2.48 CHANGES:
     - SECURITY: only GAM Web's own page can use it. A random session token
       is created at each start and written into the page; every API request
       must send it (X-GAMWeb-Token header), must be JSON, and must arrive
       with an expected Host (localhost, 127.0.0.1, a Google Cloud Shell
       preview host, or one listed in the GAMWEB_ALLOWED_HOSTS environment
       variable). Before this, another web page open in the same browser
       could have sent commands to http://127.0.0.1:<port>/api/run.
     - FIX: typing quickly could leave an OLDER build of the command in the
       preview - and Run would use it. Each build is now numbered and only
       the newest one counts.
     - Date/time tasks convert in the VIEWER's time zone (sent by the
       browser), not the server's. If the server cannot resolve that zone and
       its own offset differs, it refuses with a clear message instead of
       producing a wrong time (install Python's 'tzdata' package to fix).
     - Added a task search box, a GAM docs link per task, and pre-filled
       defaults (Windows-only default paths are left blank on Linux).

   RUN ANY TASK FOR EVERY ROW OF A CSV (2.47): open a task, click "Run for
   each CSV row...", and pick a CSV whose first row holds column names. For
   each box choose the CSV column that holds its value, or keep the form
   value (same for every row). GAMGUI builds ONE command -
     gam csv <file> [maxrows N] gam <the task, with ~Column for mapped boxes>
   - shows it in the preview, and you click Run (destructive tasks still
   confirm). Details:
     - A mapped box becomes ~Column, or ~~Column~~ when the value sits inside
       a larger argument (GAM's documented CSV substitution).
     - "Test run: only the first N rows" adds maxrows N - try a few rows first.
     - Output: Screen, or ONE CSV file / ONE Google Sheet for all rows (GAMGUI
       uses GAM's 'redirect csv ... multiprocess' outside the loop).
     - The Section dropdown is applied INSIDE the loop ('gam select <section>'
       on each row), because GAM does not carry an outer select into it.
     - Dropdowns, the advanced box, and boxes GAMGUI translates (license
       names, dates/times, scope pickers) cannot vary per row.
     - Changing a box in the form afterwards rebuilds the single-run command;
       click "Run for each CSV row..." again to rebuild the bulk one.

   STAFF DEPARTURE HAND-OFF (2.57): Users -> Staff departure hand-off. One
   run hands a departing staff member's account to the person taking over.
   Each step is a Yes/No choice:
     - mailbox delegation      gam user <old> delegate to <new>
     - calendar editor         gam calendar <old> add editor <new>
     - forwarding (keep copy)  gam user <old> add forwardingaddress <new>
                               gam user <old> forward on keep <new>
     - auto-reply              gam user <old> vacation on subject ... message
                               ... (#old# / #new# filled in; \n = new line)
     - Drive transfer          gam create datatransfer <old> drive <new> all
                               (Google Data Transfer: private + shared files,
                               runs in the background at Google)
     - remove from ALL groups  gam user <old> delete groups   (default No)
   Afterwards the old account is one of:
     - Kept ACTIVE but locked: gam update user <old> password random, then
       gam user <old> deprovision popimap signout (no turnoff2sv: it fails
       where 2SV is enforced, and the password already locks the account -
       found in the live test). Forwarding and
       the auto-reply keep working; it still uses a license. The random
       password is not shown or logged (GAM only writes it out with
       'logpassword').
     - SUSPENDED: gam update user <old> suspended on. Google's help page
       "Suspend a user temporarily" says new email to a suspended user is
       blocked, so forwarding and the auto-reply stop - the confirmation
       says so when forwarding / auto-reply are on.
     - Put back the way it was.
   Delegation, calendar sharing, forwarding and the auto-reply act AS the old
   user, so a suspended / archived old account is enabled first (only when
   one of those steps is on). If the run stops early (Stop, an error), the
   account is put back to its original state. The preview lists every gam
   command; you type HANDOFF to run it; a summary shows OK / FAILED per step.
   Both accounts are looked up before anything changes.
   LIVE-TESTED (2.58) on two throwaway accounts in a test OU (created and
   deleted for the test): delegation "accepted", calendar ACL "writer" (GAM's
   name for editor), forwarding + auto-reply (blank line from \n kept), the
   Drive file changed owner (transfer "completed"), and a real test message
   reached the new account both forwarded and with the auto-reply. Found and
   fixed by that test:
     - 'turnoff2sv' FAILS where 2-Step Verification is ENFORCED by policy, so
       the lock step no longer uses it (the random password locks the
       account; app passwords, backup codes, tokens and POP/IMAP are still
       removed and the user is signed out).
     - Right after an account is switched back on, Gmail can answer
       "Delegator user is disabled" for a moment: the step is retried every
       15 seconds, up to 4 times.
     - Running a hand-off again: "already exists" (delegate / forwarding
       address already there) is shown as "OK (was already set)".

   REPORT BUILDER (2.53): Reports -> Report builder... writes ONE script
   that runs any mix of ready-made reports: a Windows batch file for Task
   Scheduler, or (2.55) a macOS / Linux bash script for cron.
   Each report is saved as CSV files in
       <output folder>\<report name>\<MM-DD-YYYY>\
   Reports: Admin activity (one file per admin, plus automatic-... files for
   SYSTEM / Security Center / device actions, plus _all-admin-activity.csv),
   Group membership changes, Password changes, Sign-ins from outside your
   countries, Accounts disabled for a leaked password, Suspicious sign-ins,
   Users with many failed sign-ins, Storage used per user, Active accounts
   not signed in lately, Accounts without 2-Step Verification, Suspended
   accounts, Chromebooks not used lately.
   COUNTERMEASURE (2.61): Drive -> Remove outside sharing listed in a report.
     1. Open the report's CSV (e.g. ...\Files shared outside\<date>\
        shared-outside.csv) and DELETE the rows you want to KEEP. Save it.
     2. Pick it in the task and choose what to remove: everything listed,
        only outside people, or only 'anyone with the link' / public links.
     3. The preview shows the counts; Run asks you to type REMOVE.
   It saves <report>-undo-<MM-DD-YYYY_HH-MM-SS>.csv next to the report FIRST,
   then runs, as each file's owner:
       gam csv <list> gam user ~owner delete drivefileacl ~doc_id ~perm
   (perm = the outside address, anyonewithlink, or anyone). Rows are skipped
   (with the reason shown) for shared-drive files, access that was already
   removed, and rows without a file ID or owner. "Delete Failed: Does not
   exist" means the file or that access is already gone.
   Drive -> Put back sharing from an undo file re-adds it (type RESTORE):
       gam user ~owner add drivefileacl ~doc_id user ~target role ~role
       gam user ~owner add drivefileacl ~doc_id anyone role ~role withlink
       gam user ~owner add drivefileacl ~doc_id anyone role ~role
           allowfilediscovery true
   People get back the role the audit log recorded (can_edit = writer,
   can_comment = commenter, can_view = reader); links come back view-only
   (the audit log does not record a link's role). No emails are sent.
   The report itself (2.61) now leaves out events where outside access was
   REMOVED, and keeps the new_value (role) column the undo file needs.
   LIVE-TESTED (2.62) on throwaway accounts with a REAL report from the Drive
   audit log (it showed the test shares about 6 minutes after they were
   made): a file shared with a person, one with 'anyone with the link' and
   one public on the web were all un-shared (3 of 3 'Deleted', then only the
   owner left), and the undo file put back exactly the same sharing (person
   as editor, link and public as viewer). Found by that test and fixed:
   creating a file logs the OWNER being given access to it (new_value
   'owner'); the report now drops those events and the remove step never
   touches the file owner's own access. The put-back summary now counts
   what was added per kind.

   Added in 2.59: Files shared outside your domains (Drive audit log,
   change_document_visibility + change_user_access). You list your own
   domains (sub-domains are included, so example.org also covers
   students.example.org) and, optionally, partner domains to ignore. A row
   is kept when a PERSON outside those domains got access, or (optional)
   when a file was opened to anyone with the link / the web. GAMGUI does not
   rely on Google's 'visibility_change = external' flag: in a live test it
   also marked many shares to people inside the domain. It uses the plain
   list form of GAM's row filters - the JSON form of
   csv_output_row_drop_filter was silently ignored in the same test.
   Added in 2.56: Admin role changes, App access and SSO changes (both
   alert reports), Account changes, and Accounts using the default profile
   picture (one OU and its sub-OUs, or all active accounts - uses the _ns
   selectors so suspended accounts are skipped). Every event name in these
   reports was checked one by one against the live Reports API: an unknown
   name makes the whole report fail ("Event ... not found in manifest").
     - Every command starts with "config timezone local", so "Yesterday" is
       the local calendar day (GAM's default is the UTC day) and times in
       the CSVs are local.
     - "One file per admin" = one GAM call for the whole day, then PowerShell
       splits it by the admin's email (actor.email), so the per-admin files
       always add up to the day. (A per-admin GAM loop was tested and
       rejected: GAM's csv loop does not pass the local time zone to its
       child processes, so those files covered the UTC day instead.)
     - The out-of-country report uses networkInfo.regionCode, the country
       Google records for each sign-in. No IP addresses go to any third
       party.
     - Folder dates come from PowerShell, so they do not depend on the PC's
       regional date format.
     - Output folder: blank = a Reports folder next to the script. Clean-up
       (optional): dated folders older than N days are deleted - only
       folders named MM-DD-YYYY inside this script's own report folders.
     - Log: Logs\<script name>.log next to the script. A failed report is
       logged and the rest still run. Exit codes: 0 all worked, 1 a report
       failed, 2 gam.exe missing, 3 gam.cfg missing (when a GAM config folder
       is set), 4 could not read the date.
     - The script's first comment block holds its settings (one base64
       line); "Open a saved report script..." reads it back for editing.
     - The window remembers your last choices (gamgui.ini report_builder).
     - Scheduling: Task Scheduler > Create Task; "Run whether user is logged
       on or not" as an account that can read the GAM config folder; Daily
       trigger after midnight; Action = Start a program > the .bat.
     - Keep the .bat in a folder whose path has no & ( ) % ^ ! - cmd.exe,
       which Task Scheduler uses to start it, drops the quotes around such a
       path. GAMGUI warns before saving there (Save as script too).
     - SECURITY: the reports hold names, emails, sign-in IPs and locations.
       Keep the output folder readable only by IT.
     - GOOGLE SHEETS (2.54): each report can also replace one tab of an
       existing Google Sheet (paste the sheet's link or file ID; tab blank =
       the report's name). GAM arguments: todrive tdfileid <id> tdretaintitle
       true tdsheet <tab> tdupdatesheet true tdnobrowser true tdnoemail true
       tdlocalcopy true [tduser <Sheets account>]. tdlocalcopy matters: with
       todrive, GAM writes no local CSV without it (checked in GAM's source).
       A wrong file ID fails that report before any data is read ("Drive
       File ID: ..., Not Found", exit 2) - check the log after the first run.
       Tested live: the tab read back from Google matched the local CSV.
     - EMAIL SUMMARY (2.54): Never / Every run / Only when an alert report
       finds something (alert reports: sign-ins outside your countries,
       leaked-password lockouts, suspicious sign-ins, many failed sign-ins;
       a failed report also triggers it). Body = Logs\<name>-summary.txt (row
       count per report). Optional attachments: each report's main CSV when
       it has rows and is 5 MB or less. Sent with 'gam sendemail <to>
       [from <addr>] subject ... file <summary> attach ...' as GAM's admin
       account (or From), so no SMTP password is stored. Tested live.
     - Every run writes Logs\<name>-summary.txt, emailing or not.
     - MACOS / LINUX (2.55): Script type = "macOS / Linux shell script (.sh)"
       writes a bash script that does the same things. It uses only what a
       stock Mac has: bash 3.2, the system awk, and date (it tries GNU
       'date -d' first, then BSD 'date -v'). "One file per admin" is split
       by a small awk CSV reader (quoted commas, doubled quotes and line
       breaks inside values are handled; records are copied unchanged).
       Schedule it with cron, e.g. crontab -e, then add this line:
           0 1 * * * '/full/path/GAM-Daily-Reports.sh'
       The .sh can be made on any system (e.g. on Windows for a Linux
       server). Tested with real bash, awk in strict POSIX mode, and a
       stand-in for BSD date; a live run on a real tenant split 67,048 admin
       events into 13 files with every event in the right file.

   SAVE AS SCRIPT (2.51): the "Save as script..." button (next to Copy)
   saves the command in the preview as a script that runs it exactly:
     - Windows: a .bat with a standard header block, @ECHO OFF / SETLOCAL, a
       GAM path line you can edit, and a log at Logs\<script name>.log next
       to the script (MM-DD-YYYY HH:MM:SS start/end lines, GAM's output, and
       the exit code). The script exits with GAM's exit code, so Task
       Scheduler can report failures. CRLF line endings. 3.20: GAM ends with
       0 after a run over a list even when rows failed, so the script counts
       the lines that report a problem and adds NOT EVERYTHING WORKED to the
       log and the window.
     - macOS / Linux: a .sh (bash) with the same logging; schedule with cron.
     - Special characters (& | < > ^ % quotes) are escaped so cmd.exe passes
       every argument to GAM unchanged - proven by running generated scripts
       through the real cmd.exe (tests/test_script_export.py).
     - WARNINGS before saving: a command containing a password (it would be
       stored in plain text in the script), and destructive tasks (a script
       runs without the confirmation GAMGUI normally shows).
     - The Section dropdown's choice is included in the script.
     - Multi-step workflows (incident response, bulk license, etc.) cannot be
       saved as one script.

   2.90 - PUBLIC INFORMATION REQUESTS (spec docs/2026-10-15-public-
          information-requests-design.md, internal):
     - Section 'Public Information Requests' (gam_catalog._pir_tasks):
       workflows pirstart / pircheck / pirclose / pirlist in
       gam_workflows. pir_criteria(values, tz) checks the form: the
       request name becomes a folder name (no < > : " / \ | ? *); local
       dates -> UTC with local_to_zulu(rule 'any'); the To date is
       included (next day 00:00 local). The browser sends its IANA time
       zone (values['tz'], Start only).
     - GAM forms (7.48.26, checked with gam.exe against a real matter +
       'zzgamguiparsecheck', nothing created): create vaultmatter name
       description [collaborators .. sendemails false] returnidonly;
       create vaultquery <M> name corpus mail|drive|hangouts_chat|
       calendar|groups|gemini (accounts|orgunit|everyone) [terms] [start]
       [end] [includeshareddrives true] [includerooms true] returnidonly;
       create vaulthold matter <M> ... (no 'everyone' - orgunit /; terms
       and dates only for mail / groups); print vaultcounts matter <M>
       VAULTQUERY <Q> (the keyword is required - GAM source
       doPrintVaultCounts); create vaultexport matter <M> name vaultquery
       <Q> [format mbox|pst] returnidonly; print vaultexports matters <M>
       fields id,name,status,createtime,stats; download vaultexport <E>
       matter <M> targetfolder <F>; delete vaulthold <H> matter <M>;
       close vaultmatter <M>. 'returnidonly' prints only the new ID.
     - LESSON: GAM reads a BARE matter / query / hold / export ID as a
       NAME (UID_PATTERN 'u?id: ?(.+)'). Every stored ID goes as id:<ID>
       (_pir_id); a typed matter is looked up read-only by name or ID
       first (_pir_find_matter).
     - request.json (pir_record_*) is written after EVERY step (tmp file
       + os.replace); a failure stops further changes and the record
       lists what was made. Check downloads only exports not recorded as
       downloaded; a retried export replaces the old one in the record.
       The admin is read from 'oauth info' (Google Workspace Admin:).
     - LIVE-TESTED 10-16-2026 (GAM 7.48.28, throwaway test user,
       deleted after): Start (matter, 3 searches, 3 holds, Gmail count 2
       = the 2 test messages, 3 exports; Vault's 'Export Writes per
       minute' quota hit once - GAM backed off and retried), Check (all 3
       downloaded, checksums verified, GAM unzips - the record listed
       exactly the files on disk; a second Check downloaded nothing),
       List, Close with a record and Close by matter ID (holds found by
       print vaultholds). Not exercised live: Finish / redo, Groups.
     - GAM RELEASE TAGS (2.90): GAM 7.48.29's GitHub tag is
       '20261015.233203' (name 'GAM 7.48.29', files gam-7.48.29-...).
       gam_install.release_version(release) reads the version from the
       tag only when it IS one, else the name, else the file names; used
       by pick_asset, update_steps, the desktop update check and the
       browser's. Test: tests/test_v290_gamtag.py.
     - 2.91 (after Gabe's first real request): Start's 'after' choice
       (default wait) runs _pir_wait_and_download - io.wait(60) then
       run_pir_check (which now returns True when COMPLETE), up to
       PIR_WAIT_MINUTES (120). A COMPLETED export with a blank or 0
       stats.exportedArtifactCount found nothing (real Chat / Calendar
       exports: blank count, ~600 bytes of metadata) - shown as 'nothing
       found'; if Vault sends no files it is recorded as done. _pir_tag
       logs only the matter ID (a request NAME can be a person's name).
     - 2.91 DESKTOP DROPDOWN DEFAULTS: the form did var.set(choices[0] if
       required else default) - a required dropdown ignored its default
       (38 fields, mostly the 2.87 Ross sharing reports' where / what).
       gam_catalog.dropdown_start(field, current) keeps the remembered /
       default value when it is a choice. Found by the PIR README
       screenshot (tests/make_shot_291.py fakes the gam.cfg folder - the
       real one is internal). Test: tests/test_v291_defaults.py.
     - 2.92 BROWSER OPTIONAL DROPDOWNS: tasks_json now puts a blank first
       option on an optional dropdown whose default is not a choice - an
       HTML <select> otherwise starts on its first real option (16 tasks;
       'Change a group's settings' sent all 7 settings). Checked in the
       real page (preview gam-web-8093). Test: tests/test_v292_websel.py.
     - 2.92 BROWSER 'RUN FOR EACH CSV ROW': /api/bulk/columns, /api/bulk/build,
       /api/bulk/upload (gam_web bulk_*). Shared rules moved to gam_catalog:
       bulk_unavailable(task) and bulk_guess_column(field, columns) - the
       desktop dialog uses them too. Upload: JSON {name, data: base64},
       .csv only, MAX_UPLOAD 10 MB (the body limit is raised only for that
       path), saved as <records>\uploads\<safe name>-<stamp>.csv. The page
       keeps window._bulk {display, dry} so Preview (dry run) uses the
       per-row twin while the bulk command is the current preview. Checked
       in the real page (upload -> columns -> build; nothing run). Test:
       tests/test_v292_webbulk.py.
     - 2.92 UPLOAD CLEAN-UP: gam_web.clean_uploads() deletes *.csv in
       <records>\uploads older than UPLOAD_DAYS (7) at start-up (main) and
       after each upload; other files are never touched.
     - 2.92 PIR Files.csv: _pir_download stores sha256 + sha256_taken per
       file; _pir_write_files writes Files.csv (service, file, bytes,
       sha256, checksum_taken, downloaded, export) at the end of every
       Check, BEFORE the record save, filling in a missing checksum (older
       downloads) dated when it was taken.
     - 2.92 PIR PACKAGE / OPEN FOLDER: pircheck mode 'package' ->
       _pir_package (refused until every service is COMPLETED and
       downloaded; zip = downloads + Request summary.txt + Files.csv, no
       request.json; <zip>.sha256.txt + a record step). WorkflowIO
       .offer_folder(path) (no-op; desktop asks on the UI thread, then
       os.startfile) - called once at the end of Start, and of a Check /
       Finish / Package the admin started (plan['offer'] from prepare; the
       minute-by-minute checks of a waiting Start do not offer).
       _pir_download records files through sub-folders (os.walk).
       GAM wiki links: all 86 distinct pages fetched 10-19-2026 - all exist
       (a missing page redirects to the wiki front page). Test:
       tests/test_v292_pirpack.py.
     - 2.94 LIST DEVICES: owner (company / personal), device type and
       nodeviceusers choices. The type is 'config csv_output_row_filter
       deviceType:regex:<TYPE>' on GAM's rows, never 'query type:...'
       (type:CHROMEOS pages forever - GAM issue #2015; 644 ChromeOS rows
       returned live 10-21-2026). No ^/$ anchors (cmd.exe eats '^').
       Test: tests/test_v294_devices.py.
     - 2.94 REDIRECT ORDER: GAM reads select, config, redirect in that
       order; build_command now puts 'redirect csv <file>' after a leading
       'config ...' block (gam_catalog.redirect_position, using
       gam_config.CFG_VARS for the variable names). Before, every
       row-filter task with CSV output failed 'Invalid choice (config)'.
       Test: tests/test_v294_redirect_order.py.
     - 2.93 LOOK-ALIKE CHARACTERS: gam_catalog.clean_identifier_values runs
       first in build_command (so desktop, browser and bulk): for
       identifier boxes only (IDENTIFIER_KEYS or a Pick... list; never
       NEVER_CLEAN_KEYS like password / subject / message), drop U+200B-D,
       U+2060, U+FEFF anywhere and strip quotes (straight or curly) and
       non-breaking spaces wrapped around each comma-separated item.
       Test: tests/test_v293_lookalike.py.
     - 3.10 CURLY QUOTES IN TYPED TEXT (GAM 7.56.00 refuses an argument wrapped
       in curly quotes): gam_catalog.win_split groups words that start with a
       curly double quote (CURLY_DOUBLE_QUOTES) up to the next curly double
       quote, like straight quotes, and drops both. Only when it OPENS an
       argument outside straight quotes and a closing one exists; curly single
       quotes are untouched. GAM_ERROR_HELP has hints for GAM's curly-quotes
       refusal and for the YubiKey "prompt" PIN with no terminal.
       Test: tests/test_v310_gam756.py.
     - 3.11 GAM IN PROGRAM FILES (GAM issue #2091): gam_setup.windows_gam_candidates
       = GAM's uninstall-entry InstallLocation, program_files_gam_dir()
       ({autopf}\GAM7), then {sd}\GAM7; find_windows_gam = the first that exists.
       common_gam_locations, Locate gam..., perform_install and the browser's
       setup commands use them; GamGui._gam_moved_check / gam_web._gam_moved
       find gam again after Update GAM when the old path is gone.
       Test: tests/test_v311_gam_folder.py.
     - 3.12 VAULT MATTER + OPERATOR NOTE: gam_catalog._matter_tasks (Vault,
       first; TASK_GROUPS 'Matters') run the PIR engine with kind "matter":
       workflows matterstart / mattercheck / matterclose = prepare_matter_*
       + run_pir_start / run_pir_check / run_pir_close. pir_words(kind) gives
       each run's words and files (request.json / Request summary.txt vs
       matter.json / Matter summary.txt; log prefix PIR / Vault matter); a
       record without 'kind' (before 3.12) is a request. pir_criteria(kind=)
       adds kind, description and exports ('after' = wait / later / none);
       a matter's 'create vaultmatter' gets the typed description and NO
       PIR_MARKER, so List requests never lists it; the request-number
       duplicate rule is for requests only. _pir_finish makes missing
       exports and sets criteria exports True. _vault_search_fields() = the
       boxes both forms share. VAULT_OPERATOR_NOTE (AND / OR / NOT / AROUND
       only in capitals - Google's 'Use operators to refine a search in
       Vault') on Create hold / saved search / Count / Create export / both
       starts; vault_lowercase_operators() adds a 'CHECK THE SEARCH WORDS'
       paragraph to the Start / Create question (quoted phrases ignored).
       Test: tests/test_v312_vault_matter.py.
     - 3.13 FOLDER WARNING: folder_safety.py (the same file ships with
       M365GUI and Chromebook Toggle) reads a folder's DACL as SDDL
       (GetNamedSecurityInfoW, ctypes - not affected by PowerShell
       Constrained Language Mode) and reports 'allow' entries that give a
       group of other people (Everyone, Authenticated Users, Users,
       INTERACTIVE, Domain Users, Guests...) a right that changes things
       (write / add a file or folder, delete, delete-child, change
       permissions, take ownership; read-and-run 0x1200a9 is fine; CREATOR
       OWNER is ignored). Checked: the program's folder (inherit-only entries
       too - they apply to the files inside), the program file, and every
       folder above it below the drive root (only DELETE / DELETE_CHILD /
       full control on the folder itself - renaming it lets someone put a
       new folder in its place). 'secure' = the highest folder that needs
       securing. secure_commands(): icacls /setowner Administrators,
       /inheritance:r, /remove:g the groups found, /grant:r SYSTEM +
       Administrators F, Users RX, then /reset everything inside (SIDs, so
       any Windows language). Any error = no finding (never a false alarm,
       never a crash). GamGui._check_folders_async (thread + after() poll),
       _folder_window, _folder_fix_window, _folder_fix_text, settings
       folder_warning / folder_warning_ignore ('%' doubled for configparser).
       gam_web: /api/foldersafety + folderCheck() banner (localStorage
       gamwebFolderIgnore). Tests: tests/test_v313_folder_safety.py (real
       icacls on a test folder in the profile), test_v313_folder_warning.py.
     - 3.14 GAM 7.57.00: Vault corpus gemini_in_workspace (GAM 7.57.00
       VAULT_CORPUS_ARGUMENT_MAP 'geminiinworkspace' -> GEMINI_IN_WORKSPACE;
       VAULT_CORPUS_EXPORT_FORMATS JSON, GAM's default when no format is
       given) on Create hold / saved query / export and PIR_SERVICES (so
       PIR Start + Create a matter offer it, off by default; holds take the
       scope only, like the other non-Gmail/Groups corpora). Rotate sakey
       localkeysize 3072 (GAM 7.56.03 getChoice 2048|3072|4096). Both in
       GAM_VERSION_NEEDS. GAM_ERROR_HELP: 'YubiKey - Is YubiKey inserted?'
       (GAM 7.56.04 yubikey.py, YUBIKEY_NOT_FOUND_RC). Test:
       tests/test_v314_gam757.py.
     - 3.15 SUSPEND + MOVE: 'Suspend / unsuspend user' (Users + Common
       Tasks) template 'update user {email} suspended {state} [org {ou}]';
       optional box key 'ou', label 'Also move to OU (optional) ...' ->
       ou_picker_mode 'ou' (Browse OUs...). GAM's update user takes
       suspended and org together. rmcontacts logic unchanged (keys on
       'suspended {state}'). BULK suspend / unsuspend users: '[org
       {moveou}]' (key moveou - the scope fields are usertype / userval).
       Test: tests/test_v315_suspend_ou.py.
     - 3.16 FILE VERSION: 'Download a file' template '... get drivefile
       {fileid} [revision {revision}]'. old_revision_warning (called by
       known_gam_bug, so desktop + browser + bulk + typed commands) warns
       when GAM is older than GAM_REVISION_FIXED (7.57.01) or unknown: it
       saved the CURRENT version of a Google Doc / Sheet / Slides (GAM pull
       request 2155). Not a GAM_VERSION_NEEDS rule - that message says GAM
       stops with 'Invalid argument', and here it does not. Test:
       tests/test_v316_file_version.py.
     - 2.93 CALENDAR CSV COLUMN: idcol default 'calendarId' in the 3 Calendar
       bulk tasks (real 'gam user X print calendars' header checked 10-20:
       primaryEmail, calendarId, ... - no 'id'). Shared Drive bulk tasks keep
       'id' ('print shareddrives' header: User, id, name, ...). GAM_SKUS
       refreshed to GAM 7.48.31 (77); GOOGLE_ONLY_SKUS now always go as
       nv:101043:<sku> (works on GAM before 7.48.31 too).
       Test: tests/test_v293_calcol.py.
     - 2.92 LICENSES: gam_catalog.GAM_SKUS = GAM 7.48.30's gamlib/glskus.py
       _SKUS (sku -> product, displayName, aliases; 75). translate_license:
       GAMGUI's friendly names, then GAM's table matched like GAM's
       getProductAndSKU (lower case, no '-'/spaces/quotes: id, display name,
       alias); GOOGLE_ONLY_SKUS (1010430002/3, Google's product list,
       checked 10-19-2026) -> 'nv:101043:<sku>'. Parse-checked with gam.exe.
       GAM-Change-Watch v1.5 compares GAM's newest glskus.py with GAM_SKUS
       in every change report. Test: tests/test_v292_licenses.py.
     - 2.92 force_http11 (GAM issue #2009, GAM 7.48.30 HTTP/2 via
       modern-httplib2): added to gam_config COMMON (next to no_verify_ssl)
       and CFG_VARS by hand - the GAM wiki does not list it yet, so
       gen_cfg_vars.py would drop it; keep it when regenerating. Test:
       tests/test_v292_cfg_http11.py.
     - 2.92 ACTIVITY REPORTS: 'Activity report (advanced)' app list = GAM
       7.48.30 REPORT_CHOICE_MAP minus usage / usageparameters and the
       retired gplus / jamboard (customer / user kept); all 25 new names
       parse-checked with gam.exe. Test: tests/test_v292_reportapps.py
       (holds a copy of GAM's list - refresh it when GAM adds a report).
     - 2.92 BROWSER RUN QUESTION: /api/build returns 'ask' =
       gam_web.run_question(task, argv) (classify_command destructive on a
       task not marked destructive, + known_gam_bug) and run() confirms it -
       the desktop GamGui._run rule. Test: tests/test_v292_webask.py.
     - PRIVATE LOG: gam_workflows.PRIVATE_WORKFLOWS (pir*). The desktop
       sets _private_log in _run_shared_workflow; _workflow_run_line logs
       only 'gam <verb> <noun> (details not logged - private)' and
       _append_output stops copying screen text to the log until the
       run's end marker. io.log lines name the request number (or the
       matter ID - a matter NAME can hold the requestor).
     - LESSONS from the 10-15-2026 review: 'create vaultmatter' prints the
       ID and THEN may fail to add a collaborator (exit 50) - the ID is
       read from the first ID-only line whatever the exit code. Export
       names are unique in a matter, so a redo is '<name> (retry N)' and
       Check matches exports to services by the recorded export ID. A
       re-download overwrites partial files, so files are recorded by
       modified time, not 'new name'. A count GAM did not make is 'not
       counted', never 0. All addresses go in ONE argument - over 20,000
       characters is refused (Windows' command line is 32,767).
       'Finish the request' (pircheck mode retry) makes missing searches,
       holds and exports in Start's order.
       Test: tests/test_v290_pir.py.

   2.89 - ROSS SCROGGS' SCRIPTS GABE PICKED 10-14-2026 (school-useful):
     - browserexts (BrowserExtensions): 'print browsers [ou X] fields
       browsers,machinename formatjson' -> browser_exts_report: one row per
       extension (or extension+version), machines counted once, install
       types ADMIN=forcedByPolicy, NORMAL=userInstalled, SIDELOAD /
       DEVELOPMENT=sideloaded, else otherInstall. GAM's CSV OUTPUT escapes a
       backslash as two by default (csv_output_no_escape_char False) while
       its CSV INPUT does not (csv_input_no_escape_char True): JSON's \"
       came back as \\" and a vacation reply's \n as \\n. Every 2.89
       'redirect csv' therefore says 'noescapechar true' (_redirect) and
       every 'gam csv' loop too (CSV_LOOP_PLAIN). browser_json still tries
       the \\" -> \" fix as a fallback for a gam.cfg that forces escaping.
       Lists longer than 32,000 characters continue in machineNames_2...
       Live-checked read-only 10-14-2026: 157 browsers, 80 extensions.
     - lastgroupmail (GetLastGroupEmail): 'gam csv <list> gam group_ns ~email
       print messages query list:~~email~~ max_to_print 1 showdate headers
       from,to,cc,subject addcsvdata Group ~email'. showdate puts the local
       ISO time in Date (GAM source: formatLocalTimestamp(internalDate)), so
       the newest is found by parsing it. Only messages with the group in
       To / Cc count (Ross: To == group). 'Every group' runs 'print groups'
       first and asks before starting.
     - eventattendees (MakeOneAttendeePerRowEvents): 'print events <cal>
       after X [before Y] [matchfield attendeesdomainlist D] [matchfield
       attendees E] fields id,summary,start,end,status,organizer,attendees';
       attendees.N.* columns -> one row per attendee. Domains are EXACT, the
       same as GAM's attendeesdomainlist (GAM source checks 'domain in
       list').
     - GetGuardianStudentEmails: GAM's 'print guardians showstudentemails'.
       List guardians gained {which} and [{studentemails}].
     - oldcontacts (DeleteOldContacts): [ou X print users] then '<users>
       print contacts fields emailaddresses,names' (People API columns
       User, resourceName, emailAddresses.N.value, names.0.displayName -
       GAM source _printPerson / flattenJSON); delete = gam csv <work> gam
       user ~User delete contacts ~resourceName after typed DELETE.
     - contactclean (3.02): departed = 'print domains', 'print
       domainaliases', 'print users fields primaryemail,aliases,suspended'
       (aliases.N / nonEditableAliases.N hold the addresses), 'print groups
       fields email,aliases'; then '<users> print contacts
       selectmaincontacts' and 'print othercontacts' (fields
       emailaddresses,names). An address in your domains that is not an
       active user / alias / group is departed. Clean (typed CLEAN): gam
       csv <work> gam user ~User delete othercontacts ~resourceName, and
       user ~User clear contacts ~resourceName emailclearpattern ~pattern
       delete_cleared_contacts_with_no_emails.
     - rmcontacts (3.02): per address, '<users> delete othercontacts query
       A emailmatchpattern P' and '<users> clear contacts query A
       emailmatchpattern P delete_cleared_contacts_with_no_emails'; P =
       ^(escaped address)$ (GAM matches patterns case-insensitively, from
       the start only). Exit 60 = nothing found.
     - vacationhtml (UpdateVacationToHTML): 'print vacation compact
       [enabledonly]' writes newlines as the characters \n / \r (GAM
       escapeCRsNLs). Convert = html.escape + <div>, \r dropped; GAM's
       'vacation htmlmessage' turns \n into <br/> and keeps subject / dates
       / on-off (setVacation reads the old settings and updates only what
       was given). Put back = 'vacation message ~text' (\n -> newline).
     - sheetprotect (Delete/ExtractProtectedRanges): 'print sheet <query or
       drivefile> sheetsfields properties,protectedranges formatjson';
       remove = deleteProtectedRange per range, put back = addProtectedRange
       with the same range JSON (requestingUserCanEdit dropped - output
       only), one 'update sheet ~spreadsheetId json ~JSON' per Sheet;
       copyeditors = updateProtectedRange (fields editors) for the ranges
       the copy has under the same protectedRangeId ('update sheet <copy>
       json file <work>' after typed COPY).
     - csvtools: ten tasks share one workflow; task["csvop"] picks the tool
       (prepare gets the task - WORKFLOWS extra "task"). Pure functions
       csv_join / csv_combine / csv_count / csv_dedupe / csv_common /
       csv_json_list / csv_explode in gam_catalog; values matched without
       regard to case. addou = 'print users fields primaryemail,ou'
       (primaryEmail, orgUnitPath), addcrosid = 'print cros fields
       serialnumber' (deviceId, serialNumber), both read-only.
     - GAM group asks (10-2026): 'delete labels regex:<p>|--ALL_LABELS--'
       (wiki Users-Gmail-Labels); 'print filelist choose sharedwithme fields
       id,name,mimetype,owners.emailaddress filepath' (Ross, thread
       tunnoU637s4 - owners.0.emailAddress is the file's owner, the Owner
       column is the user listed); sdempty = wiki Users-Drive-Cleanup
       "Delete contents of a Shared Drive" with 'trash' instead of 'purge':
       record of everything (select shareddriveid <id> fullpath), top-level
       list (query "'<id>' in parents"), typed EMPTY, gam csv ... trash
       drivefile ~id; putback untrashes the record. Workflow boxes can ask
       for the Shared Drive Pick... list with F(..., picker="shareddrive").
     - Compromised Account (MOREnet's investigation tips, 10-15-2026):
       compromised_plan saves 9 more read-only evidence files (report
       useraccounts / takeout / saml / contacts / mobile; report gmail filter
       event_info.mail_event_type==15 range -<=30d today; drafts; in:trash
       includespamtrash; Sites by mimeType); compromised_findings(folder)
       writes SignInIPs.csv from Logins.csv (columns as GAM 7.48.26 writes
       them: ipAddress, is_suspicious, networkInfo.regionCode, id.time,
       login_type, name=login_failure) and the FINDINGS lines - both front
       ends call it. iptrace = 'report <log> user all ip <IP>' for login,
       saml, takeout, drive, gmail (30 days max), token, useraccounts, admin.
       linkclicks = Gmail log types 15 (body link) and 16 (attachment link);
       subject / rfc2822_message_id come from the flattened message_info
       name/value pairs (gmail_log_value). lockmany = record ('<who> print
       users'), then 'update users <who> password blocklogin', '<who>
       signout', optional 'update users <who> suspended on' after LOCK; ALL
       users refused. COMPROMISED_CHECKLIST grouped A-E (27 steps).
       tests/test_no_duplicate_defs.py: a second top-level def of the same
       name (_parse_local_time 10-14, _csv_rows 10-15) silently replaced a
       new helper twice.
     - All commands read by gam.exe 7.48.26. Tests: tests/test_v289_school.py,
       tests/test_v289_cleanup.py, tests/test_v289_csvtools.py,
       tests/test_v289_groupasks.py, tests/test_v289_compromised.py,
       tests/test_no_duplicate_defs.py.

   2.88 - GAM 7.48.25 / 7.48.26 (GAM-Change-Watch report 10-13-2026):
     - Gmail label counts: 'Labels with message counts' = user <x> print
       labels [onlyuser true] showcounts (Gmail's own totals, any GAM 7);
       'Count matching messages per label' = print messages query <q>
       [max_to_print n] showlabels countsonly oneitemperrow [showlabelids]
       (7.48.25 / 7.48.26). 'Add or remove a label' gained addlabelid /
       removelabelid (7.48.25). GAM_VERSION_NEEDS has all four, so an older
       GAM gets the "needs GAM x" question before running. Read by gam.exe
       7.48.26.
     - GAM 7.48.26 also split 'print messages|threads' into two commands
       and dropped maxmessagesperthread (source, not in the notes) - no
       GAMGUI task used it. 7.48.23 / .24 fixed attach / embedimage in
       sendemail (GAMGUI's report emails benefit; nothing to change).
     - Test: tests/test_v288_labels.py.
     - Find sharing 'suspended' / 'onlysuspended' (Ross's GetSuspendedUser-
       SharedDriveACLs, GetTeamDriveSuspendedUsersACLs, GetSharedWithListOf-
       DisabledUsers(Shared)DriveACLs): a first step 'print users isdisabled
       true fields primaryemail,aliases' (GAM 7.45+; GAM has no pm for
       "suspended"), then pm type user em ('suspended') or pm notrole owner
       em ('onlysuspended'); find_disabled = primary + aliases.N; run_find_
       sharing keeps user rows of those addresses, or (find_only_disabled)
       a file only when EVERY row is one. Report = SD_REPORT_COLUMNS, so it
       feeds Remove outside sharing. Test: tests/test_v287_findsharing.py.
       'nonaccount' (GetSharedWithNonAccountUsersDriveACLs): first 'print
       users fields primaryemail,aliases' (every account), pm type user em,
       keep user rows NOT in that set (an empty account list = empty
       report, never "everyone"). GetSharedOnlyExternallyDriveACLs = the
       'outside' choice (Ross's own notes do it with pm clauses).
     - fileroles ('Who has access to each file', GetSharedFilePermissions-
       TypeRoleLists): <who> print filelist showownedby me fields id,name,
       mimetype,webviewlink,basicpermissions pm notrole owner em pmfilter
       oneitemperrow -> file_roles_report: one row per file, a column per
       FILE_ROLE_TYPES x FILE_ROLE_NAMES (domain / anyone: Viewer,
       Commenter, Editor only), optional counts. Test: tests/test_v288_
       fileroles.py.
     - Groups (_group_script_tasks, Ross's Groups scripts): GAM's
       csv_output_row_filter replaces the Python step - empty groups
       (TotalCount:count=0 on print groups memberscount managerscount
       ownerscount totalcount; live check 10-13-2026: every kept row had
       TotalCount 0), users in no / many groups (GroupsCount from print
       users groups), only-outside groups ('TotalInternalCount:count=0',
       'TotalExternalCount:count>0' with internal external internaldomains).
       Others: print groups showownedby, print users groups, <users> print
       grouptree, print group-members external internaldomains, print
       groups memberscount showmembertypes, print groups domain
       showitemcountonly. Column names checked against real GAM output.
       groupcompare: <users> print users fields primaryemail + print
       group-members fields email,type [recursive noduplicates] select
       <groups> -> group_compare_report (an empty side stops - it would list
       everyone). Test: tests/test_v288_groups.py.
     - oucounts (GetOrgUnit*Counts): print ous fields orgunitpath (all OUs,
       so empty ones show) + print users fields orgunitpath,suspended + print
       cros fields orgunitpath,status -> ou_counts_report (direct counts per
       OU, Chromebook status columns, ACTIVE first; root '/' added). GAM's
       print usercountsbyorgunit only does users. Share counts: <users>
       print filesharecounts internaldomains <own> [summary plus|only];
       license holders: <users> print users licenses onelicenseperrow.
       Test: tests/test_v288_oucounts.py.
     - filterforwards (GetNonDomainFilterForwards): find = config
       auto_batch_min 1 redirect csv <raw> multiprocess ... <users> print
       filters -> filter_forward_rows keeps 'forward x@domain' (GAM source
       _printFilter) whose domain is not one of yours or a sub-domain
       (a look-alike like yours.org.evil.net is NOT yours); delete = the
       report (User,id) -> typed DELETE -> csv <work> gam user ~User delete
       filter ~id, 'Deleted' counted. Not run live (no outside-forwarding
       test filter); both shapes read by gam.exe 7.48.26.
       Test: tests/test_v288_filterforwards.py.
     - Calendar (_calendar_script_tasks): DeleteFutureEvents = user <x>
       delete events primary after <time> matchfield organizeremail <x>
       {doit} (dry run offered - 43 tasks now); DeleteCalendarAttendees =
       <mailscope> update events primary after <time> matchfield attendees
       <a> removeattendee <a>; DESTRUCTIVE_COMBOS gained (update, events,
       removeattendee|selectremoveattendees) so a typed one asks too
       (test_completion270). Test: tests/test_v288_calendar.py.
     - mailfroms (CountFroms): <users> print messages query <q> [max_to_print
       n] headers from (column 'From' - SMTP_HEADERS_MAP) -> mail_froms_
       report counts per lower-case address, keeps the first display name.
       Test: tests/test_v288_mailfroms.py.
     - dupfiles (DeleteDuplicateFiles, made safer): <users> print filelist
       showownedby me fields id,name,mimetype,createdtime,webviewlink
       filepath [showmimetype not gfolder] -> dup_files_rows (Ross's key:
       owner + name + mimeType + set of paths; newest kept) -> report;
       trash = csv <work> gam user ~Owner trash drivefile ~id (typed
       TRASH, 'Trashed' counted); untrash = same with untrash (RESTORE,
       'Untrashed'). drivedaily / driveaccess: one filelist command each,
       pivoted (MIME_NAMES for the common types; access counts per role,
       deleted + anyone left out). Test: tests/test_v288_drivefiles.py.
     - UPDATE GAM THE WAY IT WAS INSTALLED (Gabe 10-13-2026), gam_install.py:
       detect(): 'gam version' first line says pyinstaller (installer / zip
       / archive) or pythonsource (pip / source). Windows: the uninstall
       entry of GAM's Inno Setup installer (AppId {D86B52B2-EFE9-4F9D-8BA3-
       9D84B9B2D319}_is1 - src/gam.iss; the same GUID is the old GAM7 MSI's
       upgrade code, which the new installer uninstalls) whose
       InstallLocation = gam.exe's folder -> win-installer; else win-zip.
       pip: gam in this Python's Scripts. macOS / Linux: unix-archive
       (Homebrew / nix paths -> unknown, left alone).
       Update: win-installer = download gam-<v>-windows-<x86_64|arm64>.exe,
       SHA-256 vs GitHub's asset 'digest', run via PowerShell Start-Process
       -Verb RunAs -Wait -PassThru with /SILENT /SUPPRESSMSGBOXES /NORESTART
       (Inno reuses the old folder). win-zip = download + verify the .zip,
       apply_zip_update: refuse unsafe names, extract to a staging folder in
       the GAM folder, rename gam.exe + lib aside, copy the zip's gam7/*
       in, roll back on error, delete the old copies; files not in the zip
       (gam.cfg, oauth2.txt, GAMGUI) untouched. unix-archive = GAM's own
       src/gam-install.sh -l -p false -d <parent of gam7 | folder -s> (the
       script checks no hash - GAM's documented way; said so in the
       question). pip = _install_gam_pip(ask=False).
       When: after GAMGUI's own startup update check (so the two questions
       never overlap), at most once a day (gam_update_checked), not again
       for a version answered No (gam_update_skip); Settings > Update GAM...
       always asks; _gam_new_enough offers it (Yes update / No run anyway /
       Cancel). Never while a command runs (_gam_busy).
       Checked for real 10-13-2026: this PC = win-installer (C:\GAM7, GAM
       7.48.26, up to date); a throwaway folder with GAM 7.48.25 from its
       zip updated to 7.48.26 with the verified zip (gam.cfg + a GAMGUI.exe
       beside it kept). The installer run itself waits for the next GAM
       release (it changes the real GAM install).
       Shared: gam_install.perform_update (download_verified, installer,
       apply_zip_update, script, pip) - the desktop worker and the browser
       job both call it (desktop pip still goes through _install_gam_pip,
       which also offers to switch to the new gam).
       Browser (Gabe 10-13-2026 "all versions"): GET /api/gamupdate ->
       gam_update_info (GitHub answer kept 6 h; ?refresh=1), POST
       /api/gamupdate/start -> a _start_job job (pollWorkflow output + Stop
       via job["proc"]), refused while any job runs; _GAM_VERSION cleared
       afterwards. pip on the server = sys.executable (detect only says pip
       when gam is in THIS Python's Scripts). Page: checkGamUpdate in boot
       (button in the #gam line), showGamUpdate pane. Page script checked
       in the browser pane (no console errors, 791 tasks).
       Tests: tests/test_v288_gaminstall.py, tests/test_web_gamupdate.py.

   2.87 - ROSS SCROGGS' GAM-SCRIPTS, PART 1 (Find sharing):
     - Ross OK'd building GAM-team/GAM-Scripts into GAMGUI (10-08-2026:
       'some of them have been superceded by commands'). Shared Drive and
       Drive sharing scripts filter print filelist output in Python; GAM
       now does it: gam_catalog.find_pm / find_sharing_steps build
       <PermissionMatch> clauses + pmfilter oneitemperrow. Checked in GAM's
       source: 'withlink true' = allowFileDiscovery False; allowfilediscovery
       / withlink need type anyone|domain in the same clause; pm clauses
       are ORed by default. All 29 command shapes read by gam.exe 7.48.23
       (non-existent user + nonsense last word).
     - Shared Drives: print shareddriveorganizers domainlist <own> ->
       (members-type choices) print shareddriveacls <pm> oneitemperrow ->
       csv <organizers> gam user ~organizers print filelist select
       teamdriveid ~id ... <pm> pmfilter oneitemperrow. My Drive: config
       auto_batch_min 1 ... <entity> print filelist showownedby me ...
       (Ross's own pattern). Report = SD_REPORT_COLUMNS via
       sd_build_report(keep_deleted=) - so unshare / reshare work as is.
     - GAM_SCRIPT_FINDS: 17 'GAM Scripts (Ross Scroggs)' entries = the
       findsharing workflow with preset defaults; desc names Ross's .py.
       SCRIPTS-PLAN.md (internal) tracks all 121 scripts.
     - _sd_script_tasks(): the single-command supersessions (print
       shareddriveacls oneitemperrow | pm notdomainlist | pm deleted true;
       print shareddrives query organizerCount/memberCount = 0 via a
       dropdown so the query stays one argument) - in Shared Drives AND
       (the 3 script ones) in GAM Scripts.
     - sdeach ('Shared Drive reports'): print shareddriveorganizers ->
       csv <organizers> gam user ~organizers <print filecounts ... showsize
       showsizeunits | print drivelastmodification | print filelist ...
       filepath> select shareddriveid ~id addcsvdata driveName ~name. GAM
       writes the report; NotScanned lists drives with no organizer.
     - _drive_script_tasks(): GetSharedFiles = print filelist showownedby
       me ... pm notrole owner em; GetNonSharedFiles = the same + 'pma
       skip' (without pmfilter a file matches when ANY permission matches;
       pma skip inverts it - GAM source CheckPermissionMatches). In Drive
       and GAM Scripts. Plus 'Sharing with folder paths': print filelist
       showownedby me|any fields id,name,mimetype,permissions,owners.
       emailaddress filepath oneitemperrow [pm notrole owner em pmfilter]
       (GAM source printFileList: the path columns go into the row before
       it is split per permission). GetTeamDriveNameACLs = print
       shareddriveacls (its rows already carry the drive name and
       createdTime).
     - Find sharing 'guests' (GetTeamDriveGuestMembers): files step uses
       pm typelist domain,group,user permtype file em (= Ross's
       permissionDetails.0.permissionType pre-filter; GAM adds
       permissionDetails to the request when a pm needs it); an extra step
       reads every member (print shareddriveacls oneitemperrow
       basicpermissions) and find_guests drops rows whose user / group /
       domain is a member of that drive. Never combined with 'inherited'
       (GAM checks the two permissionDetails tests in turn on a trimmed
       list). Shared Drives only. Rows feed Remove outside sharing as is.
     - sdwriters ('Upgrade Shared Drive Contributors to Content managers',
       UpgradeWritersToContentManagers): redirect csv <gam file> print
       shareddriveacls role writer oneitemperrow [matchname .*<text>] ->
       sd_writers_record (one row per drive_id + permission; GAM repeats a
       member per permissionDetails entry) written as the record BEFORE the
       typed UPGRADE -> csv <record> gam update drivefileacl shareddriveid
       ~drive_id ~perm role contentmanager nodetails (perm = id:<permission
       id>). Put back = same with role writer, typed RESTORE. GAM source:
       doUpdateDriveFileACLs uses admin access; success line says
       'Updated'. Both shapes read by gam.exe 7.48.23. LIVE-TESTED
       10-13-2026 on a throwaway drive + user (name filter): writer ->
       fileOrganizer -> writer, 1 of 1 'Updated' each way. Note: a NEW
       Shared Drive refuses members (403 sharedDriveInitializationInProgress)
       until Google applies the org policy - took ~50 minutes here.
       sdroles and sdexpand (with a test group) also run live, correct.
     - sdroles ('Shared Drive members by role', GetTeamDriveMembersByRole):
       redirect csv <raw> print shareddriveacls [matchname] oneitemperrow
       shownopermissionsdrives true -> sd_roles_report pivots (columns =
       SD_ROLES, GUI or API names; domain members by domain; deleted left
       out). Ross's script used the built-in 'id' as the drive key and had
       no 'domain' in INCLUDE_TYPES (KeyError) - both fixed here.
     - sdexpand ('Shared Drive members with groups expanded'): print
       shareddriveacls oneitemperrow -> the live groups among the members
       (sd_expand_groups) -> print group-members fields email,type
       recursive select csvfile <groups>:group ('select csvfile' must be
       LAST - a csvfile selector has its own 'fields' option and eats a
       later one; found with gam.exe) -> sd_expand_report: a group becomes
       one row per USER (level, subgroup from GAM's recursive columns); an
       empty / unreadable group keeps its own row.
     - Tests: tests/test_v287_findsharing.py, tests/test_v287_sdwriters.py,
       tests/test_v287_sdroles.py, tests/test_v287_sdexpand.py.

   2.86 - EDIT GAM.CFG (Settings > Edit gam.cfg..., gam_config.py):
     - Saving goes THROUGH GAM (Gabe): 'gam select <section> config
       <setting> <value> ... save'. Checked with gam.exe 7.48.23 in a
       throwaway GAMCFGDIR: save REWRITES gam.cfg (every setting written
       into [DEFAULT], comments dropped, other sections kept) -> a backup
       (gam.cfg.backup-<stamp>, never overwritten) before every save; a
       bad value -> exit 2, 'ERROR: Invalid argument: Expected ...', file
       unchanged (the backup is then deleted). 'select default' = [DEFAULT].
     - The setting list is GAM's own ('config verify' - 139 names in
       7.48.23); CFG_VARS (facts only: default, range, allowed values,
       env var - from the wiki by tests/gen_cfg_vars.py) adds details. The
       wiki misses enable_gcloud_reauth and no_update_check.
     - _gam_plain runs these WITHOUT the Section prefix (they name their
       section) and never logs output; smtp_password is masked everywhere
       and an empty box can never wipe it.
     - Expert: configparser check (error = do not save; unknown names =
       ask), backup, write with the file's own line endings, then GAM
       'config verify' - offers the backup back if GAM fails.
     - Tests: tests/test_v286_cfg.py (real GAM round trip in a throwaway
       folder when C:\GAM7\gam.exe exists), tests/test_v286_cfg_gui.py.
     - pip (Gabe: 'GAMGUI installable as a Python library, and able to use
       the GAM installed as a Python library'): pyproject.toml - flat
       py-modules (all 7 GAMGUI modules), gui-script gamgui = GAMGUI:main,
       script gamgui-web = gam_web:main, extra [gam] = gam7, version =
       GAMGUI.APP_VERSION, CHANGELOG.txt as data-files share/gamgui
       (resource_path looks there). pip_installed() (GAMGUI.py inside
       site-packages/dist-packages) -> data_dir() per-user (LOCALAPPDATA /
       mac_data_dir / XDG_DATA_HOME) and the updater runs 'pip install
       --upgrade "gamgui @ <tag zip>"' after GAMGUI closes (no git
       needed), then 'python -m GAMGUI'. find_gam step 4 = this Python's
       Scripts folders (python_scripts_dirs). Settings > Install or update
       GAM as a Python library (pip): this Python, or (GAMGUI.exe) py /
       python3 / python on the PATH; Python 3.10+ checked; streams pip;
       offers that Python's Scripts\gam. Real check 10-08-2026: pip
       install gam7 on Python 3.14 -> Scripts\gam.exe, 'GAM 7.48.24 ...
       pythonsource'. Release-GAMGUI.ps1 v1.3 publishes pyproject.toml.
       Test: tests/test_v286_pip.py (wheel -> throwaway venv, offline).

   2.85 - YEAR-END AND BULK IN THE BROWSER VERSION:
     - gam_workflows gained archivecourses, retire (prepare gets the
       task - retire_plan needs it; plan 'check_argv' = commands whose GAM
       version is checked: desktop asks via _gam_new_enough in
       _run_shared_workflow, browser puts the warning on top of the
       confirmation), bulklicense_csv / bulklicense_sheet (one shared
       _bulk_license_core). Desktop _run_* are one line each;
       GamGui._bulk_license_core removed.
     - Rollovers: gam_workflows.run_classof / run_gradeou (typed ROLLOVER,
       steps, record CSV; run_gradeou calls mark_done after EACH step).
       The desktop windows keep their own UI and call these. Browser:
       WEB_SCREENS gained classof / gradeou -> showRollover. POST
       /api/rollover/years | scan (a job: print orgs + print cros fields
       orgunitpath, collected quietly - not dumped on the page) | plan |
       start (the plan is worked out AGAIN on the server; page choices
       naming unknown OUs are ignored). Memory: gamweb-rollover.json in
       the records folder (classof_year; gradeou_done {year, done}).
       pollWorkflow calls WFDONE afterwards (refresh the plan / years).
     - Built in a separate GAMGUI-next copy while 2.84 waited for its
       5 PM release, then copied back.
     - Tests: tests/test_web_yearend.py, tests/test_web_rollover.py.

   2.84 - GMAIL MESSAGE TASKS WITHOUT SEARCH SYNTAX:
     - The 8 Gmail-category message tasks (show / trash / untrash / spam /
       modify / forward / export / archive messages) use _mail_fields()
       and {mailquery:from:subject:msgid:more} like Email Cleanup (Gabe:
       "build it as 2.84"). _mail_fields(more_example) gives Archive the
       example before:2026/01/01. Restore uses {mailquery:...:intrash}: a
       5th part 'intrash' puts in:trash in front (never twice); a blank
       search is still refused - in:trash alone would restore everything.
     - Browser version: Compromised account response. The plan and the
       step wording moved to gam_catalog (compromised_plan,
       compromised_step_state) so the desktop app and gam_web.py run the
       SAME steps. gam_web: POST /api/compromised/start (validates the
       address, mode, 1-180 days, and requires word CONTAIN unless
       contain=none - checked on the server, not only in the page), a
       background job, GET /api/compromised/status. Evidence folder under
       GAMWEB_EVIDENCE_DIR (default: GAMGUI's Logs), never reused; reports
       get the same 10-minute limit. The status returns the From / Subject
       so the page's button can open Incident response filled in. The
       Pick... window no longer calls build() when no task form is open.
       The checklist is its own item (GET /api/compromised/checklist ->
       gc.COMPROMISED_CHECKLIST; text only, needs the session token).
       Test: tests/test_web_compromised.py (stand-in gam, temp folder).
     - Browser version: targeted cleanup = the incident job with
       mode "targeted" (gam_catalog.mail_query from from / subject /
       msgid / more; blank refused; no Drive sweep; no audit reports;
       never the scope-wide fallback delete; Cleanup_ folder). Its form
       reuses the incident ids (istart / iconfirm / iout) so pollIncident /
       confirmIncident are shared. Incident and Cleanup folders now use
       GAMWEB_EVIDENCE_DIR too and are never reused. Mailbox takeover
       audit: POST /api/audit runs gam_catalog.mailbox_audit_checks (also
       used by the desktop app now) with a 5-minute limit per command.
       Test: tests/test_web_email_security.py.
     - Drive sharing workflows moved OUT of GamGui into gam_workflows.py
       (transferdrive, shareddrive, sdscan, unshare, reshare, drivewipe,
       removeextaccess): prepare_<name>(values) checks + plans (raises
       ValueError, same messages as before), run_<name>(io, plan) runs it.
       Desktop: each _run_<name> is one line -> _run_shared_workflow
       (prepare, the plan's Yes / No 'ask', a worker thread) with
       _DesktopIO, which calls the SAME GamGui methods as before
       (_stream_gam(argv, label) without collect unless needed,
       _capture_gam, _ask_delete_confirm for DELETE, _ask_typed_confirm,
       _user_state, _restore_state) so GUI-test stubs still apply.
       Browser: these tasks are in the normal task list (tasks_json
       'workflow'); /api/build returns {workflow: true} and the form's
       problem; POST /api/workflow/start | confirm | stop, GET
       /api/workflow/status (questions numbered 'n'). _WebIO runs gam in
       its own process group (POSIX) and Stop kills the whole tree
       (taskkill /T on Windows) - GAM is a packaged program with a child
       process that keeps the output open otherwise. Folders:
       GAMWEB_EVIDENCE_DIR, else LOG_DIR / RECORDS_DIR; the scan's blank
       folder = that folder. Tests: tests/test_web_drive_workflows.py
       (33 checks, stand-in gam), tests/test_v284_workflows.py (no
       window). Release-GAMGUI.ps1 v1.2 publishes NEW top-level .py files
       (it only copied files the repo already tracked).
     - Accounts and admins in the browser version. Hand-off: run_handoff in
       gam_workflows (+ WorkflowIO.wait, desktop -> _handoff_wait); the
       desktop _run_handoff is one line. Set up an administrator:
       gam_workflows.new_admin_confirm / run_new_admin (desktop
       _run_new_admin keeps its version check, Yes / No box and sign-in
       window). Browser: WEB_SCREENS (newadmin, dlpedit) appear in their
       categories and open showAdmin / showDlp. POST /api/admin/lists
       (roles + privmodes, privileges), /api/admin/preview, /api/admin/
       start (a job via _start_job). The SERVER reads the roles (Super
       Admin flags) and refuses unknown role names; picked privileges ->
       gc.privilege_tokens. The password is masked in every echo
       (_WebIO uses gg.redact_secrets) and handed over ONCE by
       workflow_status (job 'signin', popped). DLP: /api/dlp/list |
       preview | save (records written first, never overwritten). Pick...
       gained onpick (add to a list). Test: tests/test_web_accounts.py
       (28 checks).
     - Groups > 'Who can post to a group' (Gabe, 10-07-2026): one group
       (info group <g> fields whocanpostmessage), every group (print
       groups [matchsetting whocanpostmessage <v>] settings fields
       whocanpostmessage {todrive}), change (update group <g>
       whocanpostmessage <v>), BULK from a CSV / a Sheet (csv [gsheet ...]
       gam update group ~email whocanpostmessage <v | ~whoCanPostMessage>).
       Values: gam_catalog.WHO_CAN_POST (GamCommands.txt 7.48.22). Checked
       against gam.exe with a non-existent group + a nonsense last word
       (GAM read every word); the report's columns are exactly
       email,whoCanPostMessage (read-only print with an empty match).
       Test: tests/test_v284_whopost.py.
     - Groups > 'Group settings (join, see, contact, find, post)' (Gabe):
       gam_catalog.GROUP_SETTINGS = (option, report column, label,
       choices) for whocanjoin, whocanviewmembership, whocanviewgroup,
       whocancontactowner, whocandiscovergroup, messagemoderationlevel,
       whocanpostmessage. One optional dropdown per setting
       ([option {option}]); the bulk ones add "Each row's own setting" =
       ~<report column>. NEW task rule: _need_one(task, keys, message) ->
       task['needone']; build_command refuses when every listed box is
       blank. Checked with gam.exe: names, the report's columns (empty
       emailmatchpattern print) and UPPER-CASE report values fed back
       through 'gam csv' (non-existent group + nonsense last word).
       Test: tests/test_v284_groupsettings.py.

   2.83 - COMPROMISED ACCOUNT SECTION; PICK... FOR COURSES, DEVICES, ROOMS;
          GAM 7.48.21 CHECKED:
     - Compromised Account (Gabe's idea): workflow "compromised"
       (GamGui._run_compromised / _compromised_plan, pure and tested) and
       "compromisedchecklist". Order: CONTAIN (update user <u> password
       blocklogin - GAM's unusable random password; user <u> signout),
       EVIDENCE (read-only; .txt from 'show' output, CSV via 'redirect csv'
       for print / report: info user, show filters / forward /
       forwardingaddresses / delegates / sendas / vacation / imap / pop /
       asps, print tokens, print mobile query email:<u>, print messages
       query "in:sent newer_than:<n>d" max_to_print 500, report login /
       drive / gmail user <u> start -<n>d), REMOVE (user <u> deprovision =
       app passwords + backup codes + tokens; imap off; pop off; optional
       turnoff2sv), SUSPEND last (GAM cannot remove backup codes from a
       suspended user). Typed confirm CONTAIN; mode 'none' = evidence only,
       no question. Folder Logs\Compromised_<user>_<stamp> with Summary.txt
       and NEXT-STEPS.txt (gam_catalog.COMPROMISED_CHECKLIST). Report steps
       get a 10-minute limit (_capture_gam timeout - kills the process
       tree): a real busy account had 50,000+ token events a week, so the
       app-authorization log is NOT collected ('print tokens' shows the
       apps that have access); its Drive log took 80 s for 7 days. Every
       command passes GAM's parser; the evidence steps were run read-only
       on a real account (temp files deleted). If From / Subject are given,
       _offer_email_cleanup opens the Full incident-response workflow
       filled in (_open_task_filled). LIVE TEST 10-06-2026 on a throwaway
       user in a test OU with a planted filter, auto-reply and IMAP/POP
       on: every step worked (lock, sign out, 15 evidence files - the
       planted filter and auto-reply were captured - deprovision, IMAP and
       POP off, suspended last); turnoff2sv was refused because that OU
       ENFORCES 2-Step Verification ("required by admin policy") - the
       workflow now says so in plain words. The test user was deleted.
       F(..., picker="user") gives a
       workflow box the Pick... list. Search: hacked / compromised /
       breach / takeover / phished.
     - Email Cleanup boxes: _mail_fields() (from, subject, msgid, more) on
       Search / Trash / Delete from mailboxes, Delete from ONE mailbox and
       the targeted workflow; token {mailquery:from:subject:msgid:more} ->
       ONE argument, mail_query() = incident_query (from:x subject:(words))
       + rfc822msgid:<id> (< > removed) + more; blank = refused. The
       Gmail category's own trash / spam keep a general query box.
     - Course picker (gam_catalog.course_picker / parse_course_list,
       GAMGUI._pick_course): every box whose GAM word is 'course',
       'courses', 'course-studentgroups' or 'course-studentgroup-members'
       gets 'Pick...' (38 boxes). Columns: name, section, teacher (owner),
       state, ID; Find searches all of them; the course ID goes in the box.
       Lists (read-only, kept per Section like the other pickers):
         courses     - print courses states active,provisioned
                       fields id,name,section,coursestate owneremail
         courses_all - the same without 'states' (every course) - ticked
                       by 'Include archived courses'; Delete course and
                       Reactivate open with it ticked.
       Checked read-only in a real district: 1,623 active + provisioned
       courses in about 35 seconds; all 14,332 courses in about 130
       seconds. GAM exits 56 ('does not exist') when a course's owner
       account was deleted (the row says 'Unknown user') - the list is
       complete, so _gam_list now takes per-list accepted exit codes and
       timeouts (courses 600 s, courses_all 1800 s; others unchanged:
       exit 0 only, 300 s). A newer load always wins over an older one
       still running. Screenshot: docs/img/course_picker.png
       (tests/make_shot_283.py, made-up data).
     - More ID pickers (gam_catalog.id_picker / parse_id_list): 'Pick...'
       on the box of 'info|update|delete browser|printer|building|resource|
       alias {x}' (15 boxes; create commands and the course-alias tasks get
       none). Lists: print browsers fields deviceid,machinename,orgunitpath,
       lastactivitytime; print printers; print buildings; print resources;
       print aliases (GAM walks every user and group for this one - about
       40 seconds in a real district).
     - Calendar list (gam_catalog.calendar_picker / calendar_rows;
       PICK_TABLES 'calendars' combine=('users','resources')): every
       'calendars {x}' box except 'remove calendars' (secondary delete) and
       calendar transfer - 20 boxes. combine_rows(kind, parts) now builds
       every combined table (members, calendars) on both apps. Real
       district: 8,226 people + 234 rooms in 17 s.
     - Chromebooks are SEARCHED too (gam_catalog.chromebook_picker, 13
       'cros_sn {x}' boxes): SEARCHED_LISTS holds each searched list's
       allowed text (lower-cased; letters, digits, . _ @ -, 3+), its fixed
       queries and its 'bad text' message. Chromebooks run 'print cros
       fields deviceid,serialnumber,annotatedassetid,annotateduser,
       orgunitpath,status,lastsync query <q>' for id:<t>, asset_id:<t> and
       user:<t> (2-5 s together in a real district; a bare word is refused
       by GAM - every query must be field:value), merged by serial
       (merge_search_rows). The serial number goes in the box. Device ID is
       a width-0 column: searched by Find, not shown.
     - Mobile devices are SEARCHED, not listed: 'print mobile' took 6
       minutes for 43,000 devices in a real district, but 'print mobile
       fields resourceid,email,model,os,status,lastsync query
       email:<start>*' answers in about 2 seconds. The window opens empty;
       type the start of the address and press Enter / Search
       (gam_catalog.mobile_search_query: letters, digits and . _ @ + -
       only, at least 3 - so the text can only ever be an address search).
       Typing more narrows the rows already found; Enter with new text
       searches again; Refresh list repeats the last search. 5 boxes.
     - address_picker also covers teacher(s) / student(s) / delegate /
       contactdelegate (users: 282 boxes now) and cigroup(s) (groups: 28),
       never 'create cigroup'. member / admin / owner stay typed - they may
       be a user, a group or an outside address.
     - FIX - "name or ID" boxes: GAM's Matter/Query/Hold/Export items are
       a name or id:<ID> (<UniqueID> ::= id:<String>) and <RoleItem> is
       id:<RoleID>|<RoleName>; a BARE ID is looked up as a name ("Does not
       exist" - checked on 7.48.20 for a matter, a saved query and a role).
       _mark_unique_id_boxes gives each box an idform and build_command
       turns each matching comma item into id:<ID> (unique_ids; names and
       id:/uid: values untouched): uuid (Vault matters + saved queries, 25
       boxes; every real ID is a UUID) and roleid (all digits, 10+; 7
       boxes; all 43 real role IDs are 15 digits, no role name is all
       digits). Hold / export IDs: no real example to check the shape, so
       their labels now say '(name, or id:<ID>)' instead of guessing.
       Verified: the built 'info matter id:<ID> basic' finds the matter.
       ssoid (4 SSO profile boxes): GAM 7.48.20 wants id:<ID> and adds
       'inboundSamlSsoProfiles/' itself; a bare ID and the printed
       'inboundSamlSsoProfiles/<ID>' are looked up as display names ("No SSO
       profile matches display name"), and the WIKI's documented
       id:inboundSamlSsoProfiles/<ID> failed before GAM 7.48.22 ("does not
       match the pattern"; fixed in 7.48.22) - all three now become
       id:<ID>, which every GAM version accepts; real IDs are 15 lower-case
       letters /
       digits starting with 2 digits. Verified with real profiles.
     - SAFETY (3.08, 12-07-2026): matchfield organizeremail is a SEARCH in
       GAM, so GAMGUI sends ^address$ (template conversion {key!exact}) and
       requires a full address. Fields marked "eventsel" must start with an
       event selection; fields marked "noquery" take one device ID. Message
       change commands refuse sender/label match patterns.
       broad_target_warning() warns about GAM issue #2072 (empty event ID
       list or empty matchusers list = everything; 'query:' = every device).
       Set GAM_2072_FIXED in gam_catalog.py once GAM releases a fix.
     - Calendar events + doit (GAM issue #1997, opened 10-06-2026): GAM's
       'delete|purge events' delete NOTHING without doit (documented), but
       7.48.20's purge without doit still destroys the events (moved to a
       temporary calendar that is deleted). GAMGUI's Delete event(s) sent no
       doit (so it never deleted), and Purge relied on the bug. Both now
       carry a task 'tail' ("doit",) that build_command adds AFTER the typed
       selection (GAM reads calendar, selection, then options - a selector
       after doit is an unknown argument; verified by GAM's parser against a
       non-existent calendar / user). A tail task never offers a dry run.
       Delete event(s)' selector is now required (blank = every event). The
       old example 'events id:<eventId>' was wrong ('events' takes the next
       word as the ID): now query "Fire Drill" / eventid <id>.
       known_gam_bug(argv, gam_version) warns before a typed 'purge events'
       without doit (desktop Are you sure + web /api/classify 'warning') -
       only when the GAM is older than 7.48.21 or its version is unknown:
       GAM 7.48.21 (released 10-06-2026) fixed #1997, so from then on purge
       WITHOUT doit does nothing - GAMGUI's purge task needs its doit tail.
       gam_web asks 'gam version' once (gam_version(), cached).
     - Examples for raw (Extra arguments) boxes checked by GAM's parser:
       tests/parse_check_gam.py --examples puts each example from a raw
       box's label and its task's description ('e.g.  A  or  B', placeholders
       such as <id> / ... skipped, examples that a normal box's label shows
       skipped) into the raw box and runs it with the SAME safety rules as
       the parse check (non-existent targets, create/send never run).
       'EXAMPLE FAIL' = GAM stopped at the example's own word. Found and
       fixed: single quotes (win_split groups only "double quotes" - like
       cmd), contact email / organization need primary|notprimary, 'events
       id:<eventId>' / 'events query' (events takes an ID list), signature
       '&{name}' (GAM: {Tag} + replace <Tag> field:<name>), cigroups 'a
       query'. Result 10-06-2026: 31 PASS, 0 FAIL, 9 REVIEW (all stop at a
       stand-in value), 30 SKIPPED. test_v283 guards quotes / 'events id:'.
     - Meet conference boxes (3, field 'addprefix'): GAM passes the value
       straight to Google as the parent, which must be
       conferenceRecords/<ID> (_printShowMeetItems), so a bare ID (letters,
       digits, _ -) gets that prefix. No real conference to test with -
       from GAM's source.
     - Vault matter list (matter_picker): 'print vaultmatters fields
       matterid,name,state,description' (33 in 3 s in a real district);
       the ID goes in the box and is sent as id:<ID>.
     - Shared Drive list (gam_catalog.shareddrive_picker): every box behind
       a {shareddrive:KEY} token (14). 'print shareddrives fields
       id,name,createdtime,orgunit' (396 drives in 8 s in a real district,
       5 names used twice). The ID goes in the box; the token sends it as
       'shareddriveid' (all 396 real IDs match its 0A... pattern).
     - Users-and-groups list (gam_catalog.member_picker /
       MEMBER_PICKER_RULES / member_rows; PICK_TABLES 'members' with
       combine=('users','groups')): 22 boxes that take either (group
       members, create admin, drivefileacl, chatmember, Keep / Drive label
       {whotype}, update alias {ttype}); plus 10 user boxes (oauth
       create|update admin, transfer ownership / drive new owner, Classroom
       owner, 'delegate to') and 2 group boxes ('info member', 'archive
       messages'). Each rule is the command's exact shape - e.g. the File
       ID box of 'transfer ownership {fileid} {newowner}' gets nothing. The
       two lists load (and are kept) separately and are merged with a Type
       column; if either fails the error shows, never half a list.
     - Browser version (gam_web.py): the same lists. gam_catalog now holds
       PICK_LISTS (kind -> argv, parser, accepted exit codes, timeout -
       moved out of GamGui._gam_list) and PICK_TABLES (columns etc. - moved
       out of GAMGUI.py, plus 'ous' and 'roles' for the browser),
       pick_rows() and web_picker(task, field). /api/tasks gives each box
       its 'picker'; GET /api/picktables the layouts; POST /api/list
       {kind, all, text, refresh} runs only a PICK_TABLES list (anything
       else: 'Unknown list.'), validates mobile text on the server too,
       and keeps results in memory. 414 boxes there (OU boxes only when
       they always take an OU). tests/test_web_pickers.py runs it against
       a stand-in gam (GAM_PATH) that records every command: all 'print'.
     - One picker window for all of these (GamGui._pick_table, driven by
       PICK_TABLES): users, groups, courses, the five lists above and
       mobile devices.
     - GAM 7.48.19 / 7.48.20 checked (release notes, GAM's own source and
       every GAMGUI command parsed by the new gam.exe): nothing GAMGUI uses
       changed. 7.48.19 also brought back 'gam show browsers' (7.48.17 had
       dropped it by mistake; GAMGUI uses 'print browsers').
     - Linux installers: the GitHub build now names Ubuntu 24.04 instead of
       'ubuntu-latest', which GitHub moves to Ubuntu 26 from 10-19-2026.
     - HOW-TO-GUIDE.txt: 'Picking a user or group without typing the
       address' (the 2.82 Pick... button). README.md: the same, with a
       screenshot (docs/img/user_picker.png, made-up names -
       tests/make_shot_282.py).
     - Create a course: optional 'Grade level(s)' box -> 'levels <text>'
       (GAM 7.47.07). Free text: real Classroom courses hold values such as
       '5th Grade', '9-12', '6th/ 7th/ 8th Grade' (checked read-only with
       'print courses fields levels'). GAM_VERSION_NEEDS now has 'subject'
       and 'levels' with 'course' (7.47.07) - the existing Subject box
       needed that version too but had no warning.

   2.82 - PLAIN-ENGLISH CHOICES EVERYWHERE:
     - Every dropdown now shows plain English instead of GAM's own words
       (the GAM command is unchanged): group roles (Member / Manager (can
       manage the members) / Owner (full control of the group)), Create
       alias ('The alias is for' A user / A group / Let GAM work out
       which), out-of-office / working location / focus time, Classroom
       invitation roles, Count courses for each student / teacher, Vault
       matter detail, the Activity report list (e.g. 'Apps given access -
       OAuth (token)' - GAM's word stays in brackets), usage report
       parameters. tests/test_v282.py fails if a raw GAM word comes back.
     - 'Undo:' notes: 108 destructive tasks now end their description with
       how to undo them (the GAMGUI task that puts it back) or 'Undo: none
       in GAM' with what to export first. Facts only: GAM's own undo
       commands are undelete user / vault matter / alert and untrash Drive
       files / Gmail messages; tasks where Google's behaviour is not
       certain have no note (gam_catalog.UNDO_NOTES).
     - FIX: 'Who is GAM authorized as?' - 'show scope details' never
       reached GAM (the template's optional part had no field in it, so it
       was always dropped). A test now checks every template for this.
     - Search synonyms (gam_catalog.SEARCH_SYNONYMS / SEARCH_PHRASES): each
       typed word may also match a synonym - disable/lock/block = suspend,
       offboard = deprovision / departure / hand-off, mfa/2fa = 2-Step,
       ooo / 'out of office' = vacation / auto-reply, erase/wipe =
       powerwash, 'address book' = Global Address List / directory, 'new
       hire' = create user, seat = license, recover = undelete / untrash /
       restore, remove = delete / revoke. The browser version now asks
       the server (POST /api/search) so it searches exactly the same way -
       before, it only matched the typed text against task names.
     - User / group picker: boxes that take an EXISTING user ('user {x}' /
       'users {x}' in the command) or group get a 'Pick...' button
       (gam_catalog.address_picker). The list comes from the read-only
       'gam print users fields primaryemail,name' or 'gam print groups
       fields email,name', is kept for the session (Refresh list re-reads
       it), and shows at most 500 matches at a time - type part of a name
       or address to narrow. Enter picks the match when only one is left.
       Boxes that name a NEW user or group get no picker.
     - GitHub releases now come once a day (5 PM Central) with the day's
       changes together.

   2.81 - CLEAR ON/OFF CHOICES, ARCHIVE USERS:
     - Gabe: 'Suspend / unsuspend user' offered Action 'on' / 'off' - does
       'on' suspend the account (GAM's meaning) or turn it on? Every bare
       on/off choice now says what it does (the GAM command underneath is
       unchanged): Suspend / unsuspend (Users and Common Tasks), Hide/show
       in the Global Address List, Turn IMAP / POP on/off, Disable /
       re-enable a Chromebook (one and BULK). A test fails if a bare
       on/off or true/false choice comes back.
     - New: Archive / unarchive user ('update user <email> archived
       on|off'), BULK: archive / unarchive users, Archived users report
       ('print users isarchived'). The descriptions explain Archived User
       licenses.
     - FIX: a command built from the form was never checked for being
       destructive, so 'Suspend' chosen in the dropdown ran without "Are
       you sure?" (only typed/edited commands were checked). Every command
       is checked now; tasks already marked destructive keep their own
       confirmation. Newly asking: Suspend, Archive, a subscription's
       renewal set to cancel, disabling a CSE key pair.

   2.80 - TASKS GROUPED, CHROMEBOOKS IN GRADE-NAMED OUs:
     - Every category with more than 12 tasks now shows its tasks under
       headings that keep companion tasks together (gam_catalog.TASK_GROUPS:
       e.g. Drive > Look up a file / Look at a user's Drive / Sharing /
       Outside sharing & bad files / Ownership & transfers / Upload, create,
       copy & move / Trash, restore & delete / Drive labels). Smaller
       categories got a better order. Task names did not change, so
       Favorites, Recent and saved scripts are unaffected. The browser
       version shows the same headings. Headings are in italics.
     - Chromebooks > Move Chromebooks up a grade in grade-named OUs: for
       Chromebook OUs named 'Grade 5' / '5th Grade' / 'Kindergarten' /
       'PK'. Moves the Chromebooks DIRECTLY in each OU up one grade with
       'gam update org <new OU> move cros_ou <old OU>', highest grade first.
       Safety: never mixes two grades (an OU whose Chromebooks cannot move
       blocks the grade below), seniors need a graduated OU (or an explicit
       'leave them'), two possible next-grade OUs = a warning, OUs holding
       'Class of' OUs and student ACCOUNT OUs are not included by default,
       and finished steps are remembered per school year (gamgui.ini
       gradeou_done_<section>) and never run again; a failed step stops the
       steps below it.
     - Live-tested on empty OUs in a test OU (12 -> graduated, 11 -> 12,
       10 -> 11, then shown as done).

   2.79 - DATA STUDIO NAME, POLICY FIX VERSION:
     - Google renamed Looker Studio back to Data Studio (GAM 7.48.10). The
       four Marketing & Analytics tasks are now named 'Data Studio (Looker
       Studio)' - searching either name finds them. GAMGUI already sent
       GAM's datastudio... commands. Favorites and Recent saved under the
       old names are translated (gam_catalog.TASK_RENAMES).
     - Transfer data to another user: 'Data Studio' added to the examples
       (GAM 7.48.01+).
     - 'Create or update a Cloud Identity policy from JSON' aimed at an OU
       or group: GAMGUI warns before running on GAM older than 7.48.02,
       which always failed that way (GAM issue #1974, Error 7016).

   2.78 - GAM 7.48.17: CHAT MESSAGE SEARCH IS NO LONGER A DEVELOPER PREVIEW:
     - Chat > Search a user's Chat messages: the description now says it
       needs GAM 7.48.17+ (older GAM still needs the Developer Preview
       settings in gam.cfg). Checked with gam.exe 7.48.17: it runs without
       them now.
     - The 'Developer Preview is required' hint now suggests updating GAM
       first.
     - Full parse check of every task against GAM 7.48.17.

   2.77 - CHROMEBOOK ROLLOVER: TWO FIXES FROM THE LIVE TEST:
     - After a rollover the window still said the OUs were set up for LAST
       school year, so 'Find class OUs' planned a second rollover. GAMGUI
       now remembers the year it finished a rollover for (gamgui.ini,
       classof_year_<section>; saved only when every step worked) and shows
       it; 'Prepare for' defaults to next year only from March to August.
       The confirmation names both years.
     - Which OU holds a grade: whole OUs, most Chromebooks first (then fewest
       grades). Before, a small alternative high school holding grades
       10-12 would have taken them from the real high school (9-12).
       Double-click an OU to put it in the grade ladder or take it out.
     - Live tests 10-02-2026: rollover on a fake district inside a test OU
       (8 of 8 done, finding again plans nothing, real tree checked, then
       deleted); Shared Drive scan / remove / put back on a
       temporary Shared Drive with an 'anyone with the link' Doc (all
       passed, then deleted).

   2.76 - SHARED DRIVE SHARING, CHROMEBOOK ROLLOVER, RETIRE, DLP LISTS:
     - Drive > Find outside sharing on Shared Drives - CSV report (read-only):
       outside MEMBERS of each Shared Drive (print shareddriveacls) and
       outside sharing set on the files in it (gam csv <organizers> gam user
       ~organizers print filelist select teamdriveid ~id ... pm ...
       inherited false em pmfilter oneitemperrow - Ross Scroggs, GAM Public
       Chat). Drives with no organizer in your domains are listed in a
       NotScanned CSV (a non-member scan silently returns nothing).
     - Drive > Remove outside sharing listed in a report now also takes that
       Shared Drive report: files as the drive's organizer, a drive's own
       members with admin rights, by permission ID. The undo file has a new
       'scope' column; Put back handles groups, domains and drive members.
     - Chromebooks > Move 'Class of' Chromebook OUs up a grade: finds class
       OUs by their naming pattern (2- or 4-digit years, extras like
       Bluetooth inside or beside them), works out which OU holds which
       grade (grade = school year + 13 - class year), shows the plan, then
       moves (update org <path> parent <new>) and creates (create org <leaf>
       parent <parent>). Re-running only does what is left; the plan and
       results go to Records.
     - Chromebooks > Retire Chromebooks: powerwash, then deprovision; stops
       before deprovisioning if a powerwash fails. ALL devices not offered.
     - Access & Identity > Edit a DLP detector's URL or word list (window;
       old version saved to Records; update policy json file).
     - GAM 7.48.15 / 7.48.16: List a user's calendars can show only the
       organization's calendars (showownorganizationonly); Download a Google
       Doc as JSON has Suggested edits and Comments choices.
     - All new commands checked with the real gam.exe; full parse check of
       every task against GAM 7.48.16: no FAIL.

   2.75 - FROM THE GAM PUBLIC CHAT (questions people asked, Jul-Sep 2026):
     - Groups > List EVERYONE in a group, including nested groups: people
       through every nested group (each listed once), or the nested groups
       themselves - including EMPTY ones, which 'recursive' alone misses.
     - Calendar > Move a user's events to another calendar: the events a
       leaving user ORGANIZED move to a calendar their replacement owns
       (upcoming only by default; out-of-office / focus time / working
       location cannot move). The user needs edit access to the
       destination first - the description says so. Asks "Are you sure".
     - Calendar list tasks (add / show-hide / both BULK ones): new box
       "Name shown in their list" (GAM 'summary' = the user's own name for
       it; only the owner can rename the calendar itself).
     - Export all aliases: optional "Only aliases in this domain" box, to
       find (then bulk delete) the aliases of an old secondary domain.
     - File details: also shows the Shared Drive's name.
     - Deprovision (one / BULK): tip - powerwash FIRST if it should be
       wiped; a deprovisioned device no longer takes commands.
     - New "What this usually means" hints: damaged service account key
       (oauth2service.json), "Writer access required to both calendars",
       "owner access to this calendar", a class whose owner is suspended,
       a group chat listing its creator, "Service/App not enabled", and
       Google's "service is currently unavailable".
     - All new syntax checked with the real gam.exe (GAM read every word).

   2.74 - CLAIM OWNERSHIP OF A WHOLE FOLDER:
     - Drive > Claim ownership of a file/folder now has boxes for GAM's
       options (checked in GAM's source, claimOwnership, and with gam.exe):
         retainrole reader|commenter|none  (default: old owners keep EDIT)
         subdomains <domains>  (by default only owners in the claiming
                                user's own domain are included)
         includetrashed, filepath (paths in the Preview list)
       On a FOLDER, GAM claims everything inside it, every sub-folder down.
     - Marked DESTRUCTIVE ("Are you sure"), typed or from the form - it can
       move ownership of thousands of items. Preview (dry run) as before.
     - From a GAM-list question: a curriculum folder many teachers fill all
       year, handed to a role account at the end of the year.

   2.73 - COMMENTS (and ready for Google's new comment/suggestion APIs):
     - Google (09-30-2026) added WRITING comments and suggestions to the
       Docs, Sheets and Slides APIs. GAM 7.48.14 can only READ comments
       (print|show filecomments, Drive API). GAMGUI covers all of that:
         Drive > List comments on a file (new: include deleted comments)
         Drive > Which of a user's Docs, Sheets and Slides have comments?
                 (counts) - print filecomments my_commentable_items
                 positivecountsonly (GAM 7.01.02+)
       Both open the GAM wiki page Users-Drive-Comments.
     - When GAM adds the new commands, the GAM Change Watch report shows
       them FIRST (watch_topics.txt), and NOTES.md lists the tasks to add.
       Commands GAM has not published are NOT guessed.

   2.72 - EVERY COMMAND CHECKED AGAINST THE REAL GAM PARSER:
     - GamCommands.txt is not always what gam.exe accepts. tests\
       parse_check_gam.py asks the INSTALLED gam.exe about every task: it
       adds a nonsense last word, points every target (user, group, OU,
       file, device, ID) at something that does not exist, never runs a
       create/add/send-style command or a GAM setup command, and reads GAM's
       >>>word<<< marker to see how far GAM got. PASS = GAM read the whole
       command; FAIL = GAM stopped at one of the task's own words.
       (Lesson: a few GAM commands - delete alert, delete inboundssoprofile /
       assignment, empty drivetrash - call Google BEFORE rejecting the extra
       word, so the non-existent targets are what really keep it safe.)
     - Fixed (GAM 7.48.14 rejected them): print course-works -> course-work;
       print channelcustomercentitlements -> channelcustomerentitlements;
       print tagmanagerccounts -> tagmanageraccounts (NOT a GAM quirk as
       2.39 said - only GamCommands.txt / a source comment spell it that
       way); calendars <cal> transfer <user> -> transfer ownership <user>;
       print alertfeedback alert <id> -> alertid <id>.
     - Worked around a GAM bug: top-level 'gam sync shareddriveacls' crashes
       (TypeError: copySyncSharedDriveACLs() missing 'users'); the task now
       runs 'gam user <admin> sync shareddriveacls ... asadmin' (new Admin
       email box).
     - Search a user's Chat messages: its description now says it needs a
       Developer Preview key in gam.cfg (developer_preview_apis = chat,
       developer_preview_api_key).
     - Error hints: "invalid_grant: Invalid email or User ID" means the user
       does not exist (it was wrongly explained as an expired sign-in);
       "Developer Preview is required" explained.
     - GAM Change Watch reports now remind you to run the parse check after
       installing a new GAM.

   2.71 - "ARE YOU SURE" GAPS CLOSED (maintenance fix):
     - Checked every task GAMGUI marks DESTRUCTIVE against the typed-command
       check: 22 would NOT have asked when typed by hand. Added words (spam,
       turnoff2sv, obliterate, dedup, suspend, disable, accountwipe), prefixes
       (deprovision*, wipe* - Chromebook actions) and word pairs that are
       destructive only together (suspended on/true, end meetconference,
       update domain primary, update sheetrange, update license, audit
       monitor create, rotate sakey, update makesecuritygroup, transfer
       drive / ownership, calendars transfer, update calattendees). 'info
       transfer' and 'create ... makesecuritygroup' stay non-destructive.
     - _mark_destructive_by_words(): at load, a task whose FIXED command
       words are destructive gets destructive=True (15 tasks: Delete label,
       Delete filter, Remove member, Remove delegate, course removals,
       cancellations, ownership transfers...). Only adds the flag; names are
       unchanged (Favorites / Recent keys).
     - Error hint: GAM prints "Not Authorized to access this resource/api"
       AND "Reauthentication is needed" together when Google refuses a
       service (GAM issue #1991) - the hint now names the two real causes
       (service not in the sign-in / account lacks the admin role) instead
       of "sign in again".

   THE 2.70 COMPLETION RUN (from the GAM list, GitHub, and GamUpdate.txt):
     - Run ANY GAM command / an edited task command: gam_catalog.
       classify_command reads the words (whole words; GAM ignores case and
       '_') -> read-only / changes / DESTRUCTIVE (delete, del, purge, wipe,
       clear, empty, erase, trash, deprovision, remove, revoke, sync,
       powerwash, cancel...) / unknown (batch, tbatch). DESTRUCTIVE and
       unknown ask "Are you sure" (Gabe: ALWAYS). A task already marked
       DESTRUCTIVE keeps its own confirmation. The output shows "[What this
       command does: ...]". Same in gam_web.py (/api/classify).
     - Syntax button: the open task's blocks from GamCommands.txt next to
       gam (parse_gam_commands / syntax_blocks; 698 of 709 tasks match - the
       rest take their GAM word from a dropdown). Find searches every block.
     - Error hints (GAM_ERROR_HELP, GAM's own message texts): expired
       sign-in, No Client Access allowed, scopes not authorized, service
       account not approved, API not enabled, Not Authorized / 403, Service
       not applicable, Condition not met, rate limits, Invalid argument,
       Does not exist, Duplicate. Shown only when a run FAILS.
     - GAM version: 'gam version' is read with the "signs in as" check; the
       status line shows it. GAM_VERSION_NEEDS lists options that need a
       newer GAM (expires on create admin 7.48.06, extensionupdatecheck
       7.48.11, allowlisteddomains 7.48.00, chatavailability 7.47.00,
       showmembertypes 7.46.09, ownedsecondary / showenabled 7.46.08,
       configlicenseskus 7.46.07, isdisabled / disabledbefore /
       movefilepermissions 7.45.00, whocanaddexternalmembers 7.40.03). A too
       old GAM gets a question before the run, not an 'Invalid argument'.
     - No console window for ANY captured gam run (NO_WINDOW =
       CREATE_NO_WINDOW; interactive consoles keep theirs).
     - New / changed tasks: Deprovision candidates (print users isdisabled
       true [disabledbefore -30d..-2y]); Let a group have / Block outside
       members (allowexternalmembers true + whocanaddexternalmembers in ONE
       command - GAM list 09-21-2026); Move a file/folder (parentid, and
       movefilepermissions false); Create a course (subject); optional
       showmembertypes / ownedsecondary / showenabled dropdowns.
     - Move a user's Drive INTO a NEW Shared Drive: "Remove the files' old
       sharing" (default No). Yes = first 'gam redirect csv <Records\
       SharedDriveMove-<user>-<MM-DD-YYYY-HHMMSS>.csv> user <old> print
       filelist select root fields id,name,mimetype,webviewlink,permissions
       oneitemperrow filepath' (one row per file per person/link), then the
       move with movefilepermissions false. No record = nothing moved.
       Records\ is kept by both updaters (robocopy /XD, KEEP_ON_UPDATE).
     - Dry run wording: GAM's preview lists PLANNED changes, not whether
       Google accepts each one (Ross Scroggs, GAM list 09-01-2026).
     - GAM Change Watch (a separate tool, not in GAMGUI): weekly and
       on-demand check of GAM's newest release against the version GAMGUI
       was checked against - see NOTES / the GAM-Change-Watch folder.

   SET UP AN ADMINISTRATOR (2.68):
     - Admin Roles & Privileges > Set up an administrator (also in Users).
       Run opens a window with four parts:
         1. The account: an existing one, or create it (first/last name,
            password with a Generate button, must change at first sign-in,
            the account's OU, email the sign-in details to).
         2. Admin roles: tick roles from this domain's list (gam print
            adminroles), and/or create a new custom role (all_ou, all, or
            privileges picked from gam print privileges).
         3. Where: the whole organization, or only the OUs picked from the
            OU tree (or typed).
         4. Optional: an end date (expires, max one year), and the steps for
            letting that admin run GAM with only these rights.
     - The commands (new_admin_plan in gam_catalog.py), in order:
         gam create user <email> firstname .. lastname .. password ..
             changepassword on [ou ..] [notify ..]
         gam create adminrole "<name>" [description ..] privileges all_ou
         gam create admin <email> <role> customer | org_unit <OU>
             [expires <UTC>]      (one per role, per OU)
     - Refused before anything runs: a bad email, a password under 8
       characters, no role, an OU without a leading /, and Super Admin or a
       role with ALL privileges limited to OUs (Google's rule: an OU-limited
       role may only hold OU-level privileges).
     - Confirm: Yes/No; Super Admin or 'privileges all' needs ADMIN typed.
     - A role given right after the account was created may fail with GAM's
       "Does not exist" while Google finishes creating it: retried every 15
       seconds, up to 4 times. "Duplicate" / "already exists" = OK (was
       already set), so a re-run is safe. If the account or the new role
       fails, the run stops.
     - The password: masked in "Show the commands", in the command echo, and
       in the log; shown ONCE in a small Sign-in details window to copy. The
       window remembers its other values for the session, never the
       password.
     - "Run GAM themselves" prints the steps Ross Scroggs gave (gam oauth
       create as that admin, then gam user <email> update serviceaccount) -
       NOT run by GAMGUI, because 'oauth create' replaces the GAM sign-in of
       whatever config folder it runs in.

   PICKERS (2.68):
     - Browse OUs... on every box that takes an OU path: an OU tree (top
       level first, open an OU to see the OUs inside it; OUs sorted with
       numbers in number order, so Grade 9 comes before Grade 10) with a
       Find box that matches anywhere in the path. Scope boxes (email / OU /
       group / query) enable it only while their dropdown is an OU type.
     - Pick... on every box that takes an existing admin role, and on the
       privileges boxes (a privilege that exists in two services is written
       NAME:serviceId, the form GAM accepts for that).
     - The lists come from read-only commands (gam print orgs fields
       orgunitpath / print adminroles / print privileges), loaded in the
       background with no console window, kept per Section for the session;
       Refresh list reloads. If a list cannot load, the box can still be
       typed in.
     - FIXED: "Create custom admin role" had no privileges box, and GAM
       requires one ("Missing argument: privileges") - it never worked.

   PREVIEW (DRY RUN) (2.66):
     - The "Preview (dry run)" button next to Run runs the open task in GAM's
       own preview mode. GAM lists what a real run WOULD do and changes
       nothing. No confirmation is asked, because nothing changes.
     - Two kinds, both marked in the task's template (gam_catalog.py):
         {dryrun}  GAM has a 'preview' option. GAMGUI puts it where GAM
                   reads it - for group membership that is right before the
                   member list (e.g. update group X add member preview Y).
         {doit}    GAM only acts when 'doit' is given, so the dry run leaves
                   it out (Gmail message actions, calendar event removal and
                   attendee swap, file revisions, Chromebook powerwash and
                   wipe_users).
     - Every marked task was checked against GAM 7.48.14's source and then
       run for real against GAM (tests/live_dry_run.py) - each answer said
       "(Preview)" or "use doit". NOT marked, on purpose: Chromebook reboot,
       take_a_screenshot and set_volume (GAM runs them even without doit),
       and Cloud Identity device commands (without doit GAM only prints a
       count, so there is nothing useful to preview).
     - Safety: the dry run is always built from the FORM (an edited command
       box is ignored, and the output says so), and it refuses to run if
       'doit' was typed into Extra arguments (any case, with or without _).
     - After the exit code GAMGUI adds one plain-English line, because GAM
       ends many dry runs with a code that is not an error here: 30 orphans
       found, 51 action not performed (no doit), 60 nothing matched.
     - Same button in the browser version (gam_web.py).
     - "Run for each CSV row..." (2.67): when the bulk command is built for a
       task that has a dry run, GAMGUI also builds its dry-run twin (the same
       'gam csv <file> [maxrows N] gam ...' loop, each row in preview form).
       Preview (dry run) then previews EVERY row; Run does the real thing.
       The twin is used only while that bulk command is the current one - a
       change in the form rebuilds the single command and drops it. A bulk
       dry run always prints to the screen (preview lines are messages, so a
       Sheet or CSV output choice would only make an empty file). Tested
       against real GAM (tests/live_dry_run_bulk.py).

   SEARCH, SHORTCUTS, AND SAVING OUTPUT (2.49):
     - Search matches every word you type against the task's name, category,
       description, AND its GAM command - e.g. "cigroup" or "vacation".
     - Ctrl+F = search box; Enter (in the search box) = open the first match;
       Esc = clear the search; Ctrl+Enter = Run (same confirmations as the
       button); F1 = GAM docs for the open task.
     - "Save output..." writes the output pane to a .txt file exactly as
       shown - it may contain names, addresses, or a password GAM printed, so
       store it with care.

   DATES IN 2.49: Security > "Create an email monitor" now takes a local end
   date/time (converted to UTC 'YYYY-MM-DD HH:MM', the form GAM passes to the
   Email Audit API, which documents UTC dates). The dormant-users report date
   accepts MM-DD-YYYY as well as YYYY-MM-DD. Every date/time box in GAMGUI now
   takes normal local entries.

   WORKING FASTER (2.44):
     - FAVORITES: click "+ Favorite" (or right-click a task) to pin it at the
       top of the task list; "- Favorite" or right-click removes it.
     - RECENT: the last 10 tasks you ran appear under "Recent". Right-click
       the Recent heading to clear the list.
     - LIVE PREVIEW: the command preview rebuilds a moment after you type in
       any box. (If you hand-edit the preview and then change a box, the
       preview is rebuilt from the boxes.)
     - GAM DOCS: opens the GAM wiki page that documents the task you are on.
     - BROWSE...: file pickers for non-CSV files (.eml, .pem, .p12, images,
       JSON) now list All files instead of only CSV files.
   In a form, fields marked * are required; others are optional and are simply
   omitted from the command when left blank.

   OUTPUT DESTINATION: any task that lists or exports results has a "Save
   results to" dropdown - the screen, a Google Sheet, or a CSV file on your PC.

   MULTIPLE DOMAINS: the Section dropdown at the top (named "Domain" before
   2.54; renamed on the suggestion of GAM developer Ross Scroggs, since it
   picks a gam.cfg section) runs a command against a
   chosen gam.cfg section (tenant) without changing your saved default - handy
   for MSPs. Single-domain setups just see "(default)".

5. WHAT IT CHANGES / SIDE EFFECTS
   GAMGUI itself changes nothing except writing gamgui.ini,
   gamgui_tasklists.json (Favorites / Recent), and log files. The
   gam commands you run change whatever they say they change - the preview box
   always shows the exact command first. Destructive tasks (delete/suspend/
   deprovision a user; delete a group/OU/course; powerwash/wipe/deprovision a
   device; sync membership; trash/delete messages; transfer a Drive; remove
   access/licenses; and the bulk equivalents) pop a confirmation showing the
   full command before running.

6. LOG FILES
   BACKUP CODES ARE NEVER LOGGED (2.60): the output of any command that
   shows or generates 2-Step Verification backup codes (show / update /
   print backupcodes or verificationcodes) is shown on screen but NOT
   written to the session log; the log records "OUTPUT NOT LOGGED" instead.
   Backup codes are working second factors. Logs from GAMGUI 2.59 and
   earlier may contain codes if those tasks were used - search them for
   'backupcodes' and delete or edit those files.

   Logs\GAMGUI_MM-DD-YYYY_HH-MM-SS.log - one per session. Contains timestamps,
   every command run, all output, and exit codes. A password you type is written
   to the log as ******** but you can read it on screen in the form and the
   command preview. Treat any CSV that contains plaintext passwords as sensitive: store it
   safely and delete it after provisioning. Keep or purge logs per your
   organization's retention practice.

7. TROUBLESHOOTING
   "gam.exe not found"      - Click Locate gam.exe and browse to it.
   gam works in Terminal but not in GAMGUI (macOS), or the wrong tenant is
   used                     - Locate gam.cfg... (top right) and pick your
                              gam.cfg. Confirm with
                              Diagnostics > GAM version (Config File: line).
   Output shows auth errors - Run a Diagnostics task (e.g. Authorization check);
                              re-authorize GAM if scopes are missing.
   Window frozen            - It should never freeze (commands run on a
                              background thread); long commands just take long.
                              Use Stop to kill a runaway command.
   "(Missing required value)" in the preview - fill in the starred fields.
   After updating GAM the top bar shows another gam folder
                            - GAM's installer is moving GAM from C:\GAM7 to
                              C:\Program Files\GAM7 (GAM issue #2091). GAMGUI
                              finds and saves the new place itself. Updating
                              GAM there needs administrator approval; your own
                              scripts that call C:\GAM7\gam.exe need the new
                              path.
   "quoted with curly (smart) quotes" (GAM 7.56 and newer)
                            - A value was pasted with curly quotes. Retype them
                              as straight quotes in that box (or in the CSV /
                              batch file). GAMGUI fixes curly double quotes in
                              address boxes, the advanced box and Run ANY GAM
                              command by itself.
   "yubikey_pin is "prompt" but there is no terminal" (GAM 7.56 and newer)
                            - GAM's key is on a YubiKey that asks for its PIN,
                              and GAMGUI runs GAM without a terminal. Run the
                              command in a terminal, or in a Command Prompt run
                              set GAM_YUBIKEY_PIN=<your PIN>  and start GAMGUI
                              from that window (the PIN lasts until it closes).
                              Never save the PIN as a permanent variable.
   Bulk task did nothing    - Check the scope picker: it needs a value (an OU
                              path, a group, a query, or a file:column) unless
                              you chose "ALL".
   Update did not run       - See item 9. An installed copy needs an admin (UAC)
                              prompt; a portable copy must be closed first.

8. KNOWN LIMITATIONS
   - The guided forms cover the common options; the "Extra arguments (advanced)"
     box on each task and the "Run ANY GAM command (advanced)" console cover the
     long tail of GAM's thousands of command permutations.
   - Commands run WITHOUT a shell: arguments go straight to gam, so characters
     like & | > < and quotes inside subjects and queries are always safe. The
     trade-off: shell pipes (|) and > redirection do not work in the console -
     use GAM's own "redirect csv ./file.csv" or "todrive" instead.
   - GAM cannot create or grade Classroom assignments (a Classroom API limit),
     so those are not offered.
   - The preview is editable by design; treat it like a terminal and do not
     paste commands you do not understand.
   - English only.

9. KEEPING GAMGUI UP TO DATE
   IN-APP (easiest): GAMGUI checks for a newer release at startup (if online)
   and asks whether to update. Click Yes and it closes, updates itself, and
   reopens - it never updates without your OK. A portable copy updates in
   place (keeping gamgui.ini, gamgui_tasklists.json, and Logs); an installed
   copy re-runs the installer
   with a Windows administrator (UAC) prompt. You can also use Help -> Check
   for updates now..., and toggle the startup check under Help.
   WHAT'S NEW (2.64): the first time GAMGUI opens after an update it lists
   the changes since the version this computer had (from the CHANGELOG.txt
   built into the app - works offline). Help -> What's new... shows the five
   newest versions any time. A new install does not pop it up. The last
   version run is kept in gamgui.ini (last_run_version).
   TURN IT OFF / ON (2.69): untick "Show this after every update" in the
   What's new window, or Help -> "Show What's new after an update" (both
   are the same setting, show_whats_new in gamgui.ini; on by default; an
   unreadable value counts as on). While it is off, the version is still
   recorded, the log notes the update, and Help -> What's new... still
   works.

   MACOS AND LINUX (2.63+) - no PowerShell needed (gam_update.py):
     - macOS GAMGUI.app: downloads GAMGUI-<v>-macOS.zip, checks its SHA-256
       against the release notes, unpacks it with ditto, checks the new app
       with 'codesign --verify --deep --strict', and after GAMGUI closes a
       small bash script swaps the app (the old one is put back if the copy
       fails) and reopens it. Needs write access to the folder holding
       GAMGUI.app (normally /Applications); otherwise the Releases page opens.
     - Settings on macOS now live in ~/Library/Application Support/GAMGUI
       (not inside GAMGUI.app, where writing could break the app's
       signature and an update would erase them). Settings from older
       versions are copied there once.
     - Linux portable folder: downloads GAMGUI-<v>-Linux.tar.gz (unpacked with
       a check that nothing can land outside the work folder), then swaps
       the program files, keeping gamgui.ini, gamgui_tasklists.json and Logs;
       a failed copy puts the old files back. Relaunches GAMGUI.
     - Linux .deb / .rpm (/opt/GAMGUI, root-owned): downloads and verifies the
       package into ~/Downloads and shows the sudo apt / dnf install command
       (copied to the clipboard). GAMGUI never asks for root.
     - Nothing is installed unless the download's SHA-256 matches the value
       in the release notes (they are added right after each build - if they
       are not there yet, GAMGUI says so and changes nothing).
     - Log: Logs/gamgui-update.log.
     - Macs on 2.62 or older: install 2.63 by hand once (those versions only
       open the Releases page). Save settings first, in Terminal:
         mkdir -p ~/Library/Application\ Support/GAMGUI
         cp /Applications/GAMGUI.app/Contents/MacOS/gamgui* ~/Library/Application\ Support/GAMGUI/

   MANUAL (bundled script): updategamgui.ps1 in the app folder is what the
   in-app updater runs. Run it yourself, e.g. a weekly scheduled task:
       powershell -ExecutionPolicy Bypass -File "C:\Users\<you>\GAMGUI\updategamgui.ps1" -Quiet
   It auto-detects a portable copy, a Setup.exe install, or both, and updates
   each one that is behind. Switches: -InstallType auto|zip|exe|both,
   -InstallRoot "<path>", -Force, -Launch, -Quiet. Every download is verified
   against a SHA-256 published in the release notes; with no published hash
   nothing is installed. Update activity is logged to GAMGUI-Update.log in the
   Logs folder GAMGUI itself uses: the portable folder's Logs for a portable
   copy, %LOCALAPPDATA%\GAMGUI\Logs for the installed one. Run as
   administrator, it only ever reopens the installed (Program Files) copy -
   never a portable copy that other users could have changed.
================================================================================
