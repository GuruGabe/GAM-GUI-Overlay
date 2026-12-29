# =============================================================================
# Script:   GAMGUI.py
# Author:   Gabriel Clifton (built with Claude). Originally created for a K-12 Google
#           Workspace and generalized for public sharing.
# Created:  07-23-2026
# Modified: 09-25-2026
# Version:  2.82 (the running version is APP_VERSION below)
#
# Purpose:
#   A graphical front-end (GUI) for GAM7, the command line tool for Google
#   Workspace administration. GAMGUI presents common GAM tasks as fill-in
#   forms, builds the exact GAM command for you, shows it before running,
#   and displays live output. It is aimed at admins who want GAM's power
#   without memorizing its syntax.
#
# Usage:
#   python GAMGUI.py          (from source)
#   GAMGUI.exe                (PyInstaller build; place next to gam.exe)
#
# Requirements:
#   - Python 3.10+ with tkinter (included in the standard Windows installer)
#   - GAM7 installed and authorized (https://github.com/GAM-team/GAM)
#   - No third-party Python packages required (standard library only)
#
# Notes:
#   - GAMGUI never talks to Google directly. Every action is executed by
#     your own gam executable with your existing authorization. GAMGUI
#     holds no credentials.
#   - Commands are shown before they run and can be edited or copied.
#   - Actions marked DESTRUCTIVE require an extra confirmation.
#   - A session log is written to the Logs folder next to this program.
# =============================================================================

# --- Standard library imports only; this keeps the program dependency-free ---
import os                      # File paths, environment
import sys                     # Detect frozen (EXE) vs source execution
import shutil                  # shutil.which() finds gam on the PATH
import subprocess              # Runs the gam commands
import threading               # Runs gam without freezing the window
import queue                   # Thread-safe pipe from worker to the UI
import collections             # deque: the last lines of a run, to explain a failure
import re                      # Optional-segment parsing in command templates
import signal                  # Process-group kill on macOS/Linux (Stop button)
import datetime                # Timestamps for the log (MM-DD-YYYY HH:MM:SS)
import time                    # Short waits between workflow retries
import configparser            # Saves settings (gam path) between sessions
import csv                     # Parses discovery results in the incident workflow
import io                       # In-memory CSV parsing for the bulk-license tools
import json                    # Parses the GitHub release API for update checks
import hashlib                 # SHA-256 check of macOS/Linux update downloads
import tempfile                # Work folder for macOS/Linux updates
import urllib.request          # Fetches the latest release info (update check)
import webbrowser              # Opens the Releases page when self-update cannot run
import platform                # 2.88: OS and CPU, to pick GAM's matching download
import tkinter as tk           # The GUI toolkit that ships with Python
from tkinter import ttk, messagebox, filedialog, scrolledtext, simpledialog

APP_NAME = "GAMGUI"
APP_VERSION = "3.20"

# GitHub repo that publishes GAMGUI releases, and the API endpoint used by the
# built-in update check. The check only READS this public endpoint (no token).
UPDATE_REPO = "GuruGabe/GAM-GUI-Overlay"
UPDATE_API_URL = "https://api.github.com/repos/" + UPDATE_REPO + "/releases/latest"
UPDATE_RELEASES_URL = "https://github.com/" + UPDATE_REPO + "/releases/latest"
# 3.17: the manual - the GitHub wiki, and the same text as one PDF
# (Help > Manual / Manual as PDF, and the browser version's Manual link).
MANUAL_URL = "https://github.com/" + UPDATE_REPO + "/wiki"
MANUAL_PDF_URL = MANUAL_URL + "/" + APP_NAME + "-Manual.pdf"

# =============================================================================
# SECTION: Locating gam and application folders
# =============================================================================

def resource_path(name):
    # A file shipped INSIDE the built app (PyInstaller --add-data puts it in
    # sys._MEIPASS), or next to GAMGUI.py when running from source. 2.86: a
    # pip install keeps its files (CHANGELOG.txt) in <prefix>/share/gamgui
    # (pyproject.toml data-files) - looked for there when not found first.
    first = os.path.join(getattr(sys, "_MEIPASS", None) or app_dir(), name)
    if os.path.exists(first):
        return first
    for base in pip_data_bases():
        candidate = os.path.join(base, "share", "gamgui", name)
        if os.path.exists(candidate):
            return candidate
    return first


def pip_data_bases():
    # Where pip puts a package's data files: this Python's prefix (a venv,
    # or a system install) or the per-user base (pip install --user).
    bases = [sys.prefix]
    try:
        import site
        bases.append(site.getuserbase())
    except Exception:
        pass
    return bases


def pip_installed():
    # 2.86: True when THIS copy was installed with pip (GAMGUI.py inside a
    # site-packages / dist-packages folder) - its settings then live in a
    # per-user folder and it updates itself with pip.
    if getattr(sys, "frozen", False):
        return False
    parts = os.path.normcase(app_dir()).replace("\\", "/").split("/")
    return "site-packages" in parts or "dist-packages" in parts


def python_scripts_dirs():
    # The folders where pip puts commands ('gam' from 'pip install gam7')
    # for THIS Python - its own and the per-user one. Empty for the built
    # app (it has no pip of its own).
    if getattr(sys, "frozen", False):
        return []
    import sysconfig
    try:
        user = sysconfig.get_preferred_scheme("user")     # Python 3.10+
    except AttributeError:
        user = "nt_user" if os.name == "nt" else "posix_user"
    out = []
    for scheme in (None, user):
        try:
            path = sysconfig.get_path("scripts", scheme) if scheme else \
                sysconfig.get_path("scripts")
        except (KeyError, ValueError):
            continue
        if path and path not in out:
            out.append(path)
    return out

def app_dir():
    # When packaged by PyInstaller, sys.frozen is set and the EXE location is
    # sys.executable. From source, use this .py file's folder instead.
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def common_gam_locations():
    # Where GAM7's own installers put gam by default. Needed because a Mac
    # app opened from Finder or the Dock does NOT get the Terminal's PATH (or
    # its aliases), so 'gam' can work in Terminal yet be invisible here.
    #   Windows: the folder in GAM's uninstall entry, then C:\Program
    #   Files\GAM7 (the installer's new default, GAM issue #2091), then
    #   C:\GAM7 (the default up to GAM 7.56) - gam_setup.windows_gam_candidates.
    #   macOS / Linux: the gam-install script's default is ~/bin/gam7 (older
    #   GAM versions used ~/bin/gam); /usr/local/bin and /opt/homebrew/bin
    #   are where people commonly symlink it.
    if os.name == "nt":
        return gam_setup.windows_gam_candidates()
    home = os.path.expanduser("~")
    return [os.path.join(home, "bin", "gam7", "gam"),
            os.path.join(home, "bin", "gam", "gam"),
            "/usr/local/bin/gam", "/opt/homebrew/bin/gam"]

def find_gam(saved_path):
    # Search order (first hit wins):
    #   1. The path the user saved previously in gamgui.ini
    #   2. gam.exe / gam sitting in the SAME folder as GAMGUI (an older,
    #      portable setup - no longer recommended: 3.13 warns when that
    #      folder can be changed by other people)
    #   3. Anywhere on the system PATH
    #   4. (2.86) GAM installed as a Python library with pip ('pip install
    #      gam7') for the Python running GAMGUI - its 'gam' command
    #   5. GAM7's default install folders (see common_gam_locations)
    if saved_path and os.path.isfile(saved_path):
        return saved_path
    for name in ("gam.exe", "gam"):
        candidate = os.path.join(app_dir(), name)
        if os.path.isfile(candidate):
            return candidate
    hit = shutil.which("gam")
    if hit:
        return hit
    for folder in python_scripts_dirs():
        for name in ("gam.exe", "gam"):
            candidate = os.path.join(folder, name)
            if os.path.isfile(candidate):
                return candidate
    for candidate in common_gam_locations():
        if os.path.isfile(candidate):
            return candidate
    return ""

# GAMCFGDIR as it was when GAMGUI started (from the system/user environment).
# GAM reads its config from the folder named by GAMCFGDIR, or from ~/.gam when
# that variable is not set (verified in GAM's source). GAMGUI's own "GAM config
# folder" setting overrides it by setting GAMCFGDIR for every gam it starts;
# clearing the setting restores this original value.
ORIGINAL_GAMCFGDIR = os.environ.get("GAMCFGDIR", "")
# 2.97: GAMCFGSECTION (GAM's own environment variable) picks the gam.cfg
# section for every gam started from here, and GAM then REFUSES 'select'
# ("GAMCFGSECTION <name> select Not Allowed" - GAM 7.49 source). So with it
# set, the Section dropdown shows that section, locked, and adds no 'select'.
# (A way to give each computer its own section - e.g. DPoP keys per PC.)
ENV_CFG_SECTION = os.environ.get("GAMCFGSECTION", "").strip()

def _is_writable(path):
    # True only if we can actually CREATE a file in 'path'. os.access(W_OK) is
    # unreliable on Windows (it ignores ACLs and reports Program Files as
    # writable), so do a real write-and-delete probe.
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".gamgui_write_test")
        with open(probe, "w") as handle:
            handle.write("")
        os.remove(probe)
        return True
    except Exception:
        return False


def data_dir():
    # Where GAMGUI keeps its writable data: gamgui.ini and the Logs folder.
    # PORTABLE use (unzipped into a writable folder like C:\GAM7\GAMGUI): keep
    # the data right next to the app so everything travels together and the
    # updater/robocopy deploy can preserve it. INSTALLED use (Program Files):
    # that folder is read-only for standard users, so fall back to a per-user
    # folder under LocalAppData. This is what prevents the "Access is denied:
    # ...\Program Files\GAMGUI\Logs" crash on an installed copy.
    base = app_dir()
    if sys.platform == "darwin" and getattr(sys, "frozen", False):
        # macOS app (2.63+): ~/Library/Application Support/GAMGUI - never
        # inside GAMGUI.app (writing into a signed bundle can break its
        # signature, and an update replaces the bundle). Settings that older
        # versions kept inside the app are copied over once.
        import shutil as _sh
        from gam_update import mac_data_dir
        target = mac_data_dir()
        try:
            os.makedirs(target, exist_ok=True)
            for name in ("gamgui.ini", "gamgui_tasklists.json"):
                old = os.path.join(base, name)
                if os.path.isfile(old) and not os.path.exists(os.path.join(target, name)):
                    _sh.copy2(old, os.path.join(target, name))
        except Exception:
            pass
        return target
    if pip_installed():
        # 2.86: a pip install lives in Python's site-packages - never keep
        # settings and logs there (a pip upgrade or uninstall would lose
        # them). A per-user folder instead.
        if sys.platform == "darwin":
            from gam_update import mac_data_dir
            target = mac_data_dir()
        elif os.name == "nt":
            target = os.path.join(os.environ.get("LOCALAPPDATA")
                                  or os.path.expanduser("~"), "GAMGUI")
        else:
            target = os.path.join(os.environ.get("XDG_DATA_HOME")
                                  or os.path.join(os.path.expanduser("~"), ".local",
                                                  "share"), "GAMGUI")
        try:
            os.makedirs(target, exist_ok=True)
        except Exception:
            pass
        return target
    if _is_writable(base):
        return base
    fallback = os.path.join(
        os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "GAMGUI")
    try:
        os.makedirs(fallback, exist_ok=True)
    except Exception:
        pass
    return fallback

def _same_path(a, b):
    # True if two filesystem paths point at the same folder, ignoring case and
    # a trailing slash (Windows paths). Used to tell whether THIS running copy
    # is the registered Setup.exe install.
    if not a or not b:
        return False
    try:
        na = os.path.normcase(os.path.normpath(a)).rstrip("\\/")
        nb = os.path.normcase(os.path.normpath(b)).rstrip("\\/")
        return na == nb
    except Exception:
        return False


# Matches the GAM keyword "password" (as a whole word, any case) plus the
# value that follows it, in any of the shapes it reaches the log in:
#   gam create user a@b.com password Secret1!      (a plain command line)
#   gam ... password "Two Words"                   (a quoted value)
#   ['...', 'password', 'Secret1!']                (the repr() of an argv list)
#   Password: Secret1!                             (GAM echoing a password)
# Group 1 is the keyword and separator (kept); group 2 is the value (masked).
# "changepassword" / "changepasswordurl" do NOT match because \b needs a word
# boundary right before "password".
_SECRET_RE = re.compile(
    r"(?i)(\bpassword\b['\"]?[,:]?\s+)(\"[^\"]*\"|'[^']*'|\S+)")


# Commands whose OUTPUT is itself a secret: 2-Step Verification backup codes
# are working second factors (GAM prints them as "NN: 12345678"). Their
# output is shown on screen but never written to the session log.
SECRET_OUTPUT_WORDS = {"backupcodes", "verificationcodes"}

# Windows: start a captured gam (its output is read by GAMGUI) WITHOUT a
# console window of its own (2.70). The packaged GAMGUI has no console, so
# Windows would otherwise create one for gam - invisible (0x0) on a Windows
# 11 PC tested, but a flashing black window on other setups. 0 elsewhere.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)



def output_is_secret(argv):
    # True when running argv prints backup codes (show / update / print).
    return any(str(a).lower() in SECRET_OUTPUT_WORDS for a in argv)


def unique_path(path):
    # 'name.csv' if free, else 'name-2.csv', 'name-3.csv'... - a record is
    # never overwritten (two runs in the same second share a time stamp).
    base, ext = os.path.splitext(path)
    number = 1
    while os.path.exists(path):
        number += 1
        path = "%s-%d%s" % (base, number, ext)
    return path


def redact_secrets(text):
    # Returns text with every password value replaced by ********. Used ONLY
    # for what is written to the session log file on disk - the command that
    # actually runs, and the preview on screen, are never changed. Why: the
    # log is a plain-text file in the Logs folder, and passwords (new-user
    # passwords, reset passwords, S/MIME certificate passwords) must never be
    # stored there.
    try:
        return _SECRET_RE.sub(lambda m: m.group(1) + "********", text)
    except Exception:
        return text                   # never let redaction break logging


def registry_exe_install():
    # Reads the Setup.exe (Inno) install record that gamgui.iss writes to
    # HKLM\SOFTWARE\GAMGUI (Version + InstallLocation). Returns a dict
    # {"version", "location"} or None. Windows-only; winreg does not exist on
    # macOS/Linux (where gam_web imports this module), so it is imported lazily
    # and any failure just means "no installed copy found".
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except Exception:
        return None
    for subkey in (r"SOFTWARE\GAMGUI", r"SOFTWARE\WOW6432Node\GAMGUI"):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, subkey) as key:
                try:
                    location = winreg.QueryValueEx(key, "InstallLocation")[0]
                except OSError:
                    location = ""
                try:
                    version = winreg.QueryValueEx(key, "Version")[0]
                except OSError:
                    version = ""
                if location or version:
                    return {"version": str(version), "location": str(location)}
        except OSError:
            continue          # this view has no key; try the next
        except Exception:
            continue
    return None


DATA_DIR = data_dir()
INI_PATH = os.path.join(DATA_DIR, "gamgui.ini")
LOG_DIR = os.path.join(DATA_DIR, "Logs")
# Records a workflow saves before it removes something (2.70), e.g. who each
# file was shared with before a move into a Shared Drive dropped that sharing.
RECORDS_DIR = os.path.join(DATA_DIR, "Records")
# Favorites and Recent tasks are kept in their own small JSON file (not the
# .ini) because task names can contain characters such as % that the .ini
# reader treats specially.
TASKLISTS_PATH = os.path.join(DATA_DIR, "gamgui_tasklists.json")
RECENT_MAX = 10                  # how many recently run tasks to remember

# Text-size steps offered by View > Larger / Smaller text. 1.0 is the normal
# size; index 1 is the default. Larger steps help on projectors and high-DPI
# screens.
TEXT_SCALES = [0.9, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0]
TEXT_SCALE_DEFAULT = 1

# The command catalog and builder now live in gam_catalog.py so the desktop
# and web front-ends share one source. Re-exported here so gam_web.py's
# "import GAMGUI as gg" keeps finding gg.TASKS, gg.build_command, etc.
from gam_catalog import (
    T, F, quote_if_needed, build_command, incident_query, win_split,
    translate_license, TASKS, task_doc_url, bulk_field_modes, bulk_unavailable, bulk_guess_column,
    build_bulk_command, uses_local_time, contains_password, make_bat_script,
    random_password,                 # 3.07: blank password box -> shown once
    supports_dry_run, dry_run_note, ou_picker_mode, role_picker,
    privilege_picker, parse_ou_paths, ou_children, parse_admin_roles,
    role_label, parse_privileges, privilege_tokens, new_admin_plan,
    gam_setup_steps, NEWADMIN_PRIVS, OU_SCOPE_TYPES, WIKI_BASE,
    version_tuple, gam_version_needed, classify_command, command_kind_text,
    parse_gam_commands, syntax_blocks, explain_gam_error, failure_note, RunWatch,
    mail_search_note, mail_delete_result,
    make_sh_script, handoff_plan, HANDOFF_AFTER, unshare_plan,
    reshare_commands, UNSHARE_MODES, UNDO_COLUMNS,
    # 2.76 / 2.79
    RESHARE_NAMES, TASK_RENAMES, SD_REPORT_COLUMNS, sd_scan_steps, sd_build_report, find_sharing_steps, sd_each_steps,
    sd_writers_read_step, sd_writers_command, sd_roles_steps, sd_expand_steps,
    file_roles_steps, group_compare_steps, ou_counts_steps, filter_forward_steps,
    mail_copy_steps, mail_froms_steps, dup_files_steps, drive_daily_steps, drive_access_steps,
    browser_exts_steps, last_group_mail_steps, event_attendees_steps,
    old_contacts_steps, vacation_html_steps, sheet_protect_steps, sd_empty_steps,
    contact_clean_steps, rm_contacts_steps, contacts_followup,           # 3.02
    ip_trace_steps, link_clicks_steps, lock_many_steps, foreign_signins_steps,
    admin_review_steps, security_review_steps,
    pir_criteria, dropdown_start, dropdown_choices, retire_plan, GAM_ADMIN_KEY, detector_items, detector_lines, detector_with_items,
    detector_diff, school_year_now, school_year_label, grade_name,
    classof_default_years, gradeou_discover, gradeou_plan, task_groups,
    task_matches, address_picker, parse_user_list, parse_group_list,
    course_picker, parse_course_list, id_picker, parse_id_list,
    mobile_search_query, PICK_LISTS, PICK_TABLES, member_picker, member_rows,
    shareddrive_picker, matter_picker, chromebook_picker, search_queries,
    merge_search_rows, SEARCHED_LISTS, calendar_picker, combine_rows,
    known_gam_bug, mail_query, COMPROMISED_CHECKLIST, compromised_plan,
    serial_check_argv, serial_check_result, serial_checked_argv,           # 3.20
    SERIAL_CHECK_NOTE, SERIAL_SCRIPT_WARNING, sync_list_warning, SYNC_SCRIPT_WARNING,
    compromised_findings, flagged_signin_ips, IP_TRACE_NAME,
    compromised_step_state, compromised_ending, mailbox_audit_checks, mailbox_audit_ending,
    classof_templates, classof_main_and_variants, classof_discover,
    classof_grade_map, classof_plan,
    EMAIL_NO_QUOTES,                 # 3.16: what an email address looks like
)
# The Report builder's catalog and .bat generator (Reports menu).
import gam_reports
# macOS / Linux in-app updater (install detection, SHA-256, swap scripts).
import gam_update
# 2.84: the Drive sharing workflows (shared with the browser version).
import gam_workflows
# 2.86: Edit gam.cfg - GAM's settings file in plain words (shared with the
# browser version).
import gam_config
# 2.88: how GAM itself was installed, and updating it the same way.
import gam_install
# 2.97: the "Set up GAM" window - install GAM, create the project, authorize.
import gam_setup
# 3.13: is GAMGUI / GAM in a folder other people can change? (Windows; the
# same file ships with M365GUI and Chromebook Toggle.)
import folder_safety

# Characters that make Windows Task Scheduler (which starts a .bat through
# "cmd /c <path>") fail to launch a script saved in that folder: cmd strips
# the quotes around a path containing them and splits the command there.
RISKY_SCRIPT_PATH_CHARS = "&()%^!"

# =============================================================================
# SECTION: Color themes (light / dark)
#
# Dark mode is a SOFT, low-contrast dark gray - easy on the eyes for long
# sessions and deliberately NOT pure black on white, which is the "blinding"
# look we are avoiding. It is applied through ttk's "clam" theme because that
# is the one ttk theme that actually honors custom colors on Windows (the
# native "vista" theme ignores most color settings), plus direct coloring of
# the two classic Tk Text widgets (the command preview and the output pane),
# which do not follow ttk styles at all.
# =============================================================================
DARK_PALETTE = {
    "bg":            "#2b2b2b",   # window and frame background
    "fg":            "#e0e0e0",   # normal text: soft off-white, not pure white
    "entry_bg":      "#3c3f41",   # entries, dropdowns, tree, output background
    "select_bg":     "#4a6785",   # selection highlight: a muted blue
    "select_fg":     "#ffffff",   # text on a selection
    "button_bg":     "#3c3f41",   # button face
    "button_active": "#4a4f52",   # button face while hovered/pressed
    "disabled":      "#808080",   # disabled text
    "trough":        "#3c3f41",   # scrollbar / progress troughs
}
# Light mode restores the platform-native ttk theme, so these values only need
# to cover the root window and the classic Text widgets.
LIGHT_PALETTE = {
    "bg":            "#f0f0f0",
    "fg":            "#000000",
    "entry_bg":      "#ffffff",
    "select_bg":     "#0a64c8",
    "select_fg":     "#ffffff",
    "button_bg":     "#f0f0f0",
    "button_active": "#e0e0e0",
    "disabled":      "#a0a0a0",
    "trough":        "#e0e0e0",
}

class _DesktopIO(gam_workflows.WorkflowIO):
    # 2.84: how the shared workflows (gam_workflows) use this window: its
    # output box, gam runner, Stop button and typed-confirmation dialog.
    # Every call goes through the GamGui method of the same job, so the
    # tests that replace those methods still see every command.
    def __init__(self, app):
        self.app = app

    def out(self, text):
        self.app.output_queue.put(text)

    def stream(self, argv, label, collect=None):
        if collect is None:
            return self.app._stream_gam(argv, label)
        return self.app._stream_gam(argv, label, collect=collect)

    def capture(self, argv):
        return self.app._capture_gam(argv)

    def confirm(self, summary, word):
        if word == "DELETE":
            return self.app._ask_delete_confirm(summary)
        return self.app._ask_typed_confirm(summary, word)

    def cancelled(self):
        return self.app.workflow_cancel

    def clear_cancel(self):
        self.app.workflow_cancel = False

    def log(self, text):
        self.app._log(text)

    def offer_folder(self, path):
        # 2.92: at the end of a Public Information Request run - asks on the
        # UI thread (worker threads must not touch tkinter), then opens the
        # request's folder in Explorer (Finder / the file manager elsewhere).
        def ask():
            if not os.path.isdir(path) or not messagebox.askyesno(
                    APP_NAME, "Open the request's folder?\n\n" + path):
                return
            try:
                if os.name == "nt":
                    os.startfile(path)
                else:
                    subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])
            except OSError as exc:
                messagebox.showerror(APP_NAME, "Could not open the folder:\n" + str(exc))
        self.app.output_queue.put(ask)

    def wait(self, seconds):
        return self.app._handoff_wait(seconds)

    def user_state(self, user):
        return self.app._user_state(user)

    def restore_state(self, user, changed_suspend, changed_archive):
        return self.app._restore_state(user, changed_suspend, changed_archive)


# =============================================================================
# SECTION: Main application window
# =============================================================================

class GamGui(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME + " " + APP_VERSION + " - GAM7 Graphical Front-End")
        self.geometry("1100x720")
        self.minsize(900, 600)

        # ---- settings (gam path persisted in gamgui.ini) --------------------
        self.config_parser = configparser.ConfigParser()
        self.config_parser.read(INI_PATH)
        saved = self.config_parser.get("gamgui", "gam_path", fallback="")
        self.gam_path = find_gam(saved)
        # Optional "GAM config folder" (the folder holding gam.cfg). Blank =
        # let GAM use its own default (GAMCFGDIR, else ~/.gam). Applied to
        # this process's environment so every gam GAMGUI starts inherits it.
        self.gam_cfg_dir = self.config_parser.get("gamgui", "gam_cfg_dir",
                                                  fallback="").strip()
        self._apply_gam_cfg_dir()

        # ---- theme (light default; dark remembered in gamgui.ini) -----------
        # A single ttk.Style drives every ttk widget. Remember the platform
        # default theme so light mode can restore the native look exactly.
        self.style = ttk.Style(self)
        self._default_theme = self.style.theme_use()
        self.dark_mode = self.config_parser.getboolean(
            "gamgui", "dark_mode", fallback=False)

        # ---- automatic update check (remembered in gamgui.ini) --------------
        # When on, GAMGUI quietly asks GitHub once at startup whether a newer
        # release exists and, if so, offers to update itself. It NEVER updates
        # without the user saying yes, and any network failure is ignored so an
        # offline machine still starts normally.
        self.check_updates = self.config_parser.getboolean(
            "gamgui", "check_updates", fallback=True)
        self._update_in_progress = False     # guards against double-launching
        # 2.88: the same for GAM itself - at most once a day GAMGUI asks GitHub
        # for GAM's newest release and offers to update GAM the way it was
        # installed (gam_install.py). Never without a yes.
        self.check_gam_updates = self.config_parser.getboolean(
            "gamgui", "check_gam_updates", fallback=True)
        self._gam_update_running = False
        # 3.04 (Gabe 11-11-2026): 'Install updates automatically'. When on, an
        # update the startup checks find is installed with NO question wherever
        # that needs no administrator prompt (gam_update.silent_update_blocker,
        # gam_install.silent_update_ok); everywhere else GAMGUI still asks.
        self.auto_install_updates = self.config_parser.getboolean(
            "gamgui", "auto_install_updates", fallback=False)
        # ---- "What's new" after an update (2.69) -----------------------------
        # On by default: the first start after an update shows the changes.
        # Help > "Show What's new after an update" (or the tick box in that
        # window) turns it off and back on. Help > What's new... always works.
        try:
            self.show_whats_new = self.config_parser.getboolean(
                "gamgui", "show_whats_new", fallback=True)
        except ValueError:
            self.show_whats_new = True       # a hand-edited, unreadable value
        # ---- folders other people can change (3.13, Windows) -----------------
        # Gabe 12-10-2026: warn at startup when GAMGUI or GAM runs from a
        # folder every signed-in user can change (like C:\GAM7), but let a
        # person who accepts the risk turn it off: for good (Help menu) or
        # just for the folders found (folder_warning_ignore, '|'-separated
        # folder_safety.key values; a NEW folder warns again).
        try:
            self.folder_warning = self.config_parser.getboolean(
                "gamgui", "folder_warning", fallback=True)
        except ValueError:
            self.folder_warning = True
        try:
            ignored = self.config_parser.get("gamgui", "folder_warning_ignore",
                                             fallback="")
        except (ValueError, configparser.Error):
            ignored = ""
        self.folder_ignore = [k for k in ignored.split("|") if k]

        # ---- session log ----------------------------------------------------
        os.makedirs(LOG_DIR, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
        self.log_path = os.path.join(LOG_DIR, "GAMGUI_" + stamp + ".log")

        self.output_queue = queue.Queue()   # worker thread -> UI text box
        self.running_proc = None            # currently running gam process
        self.workflow_cancel = False        # set by Stop during the workflow
        self.field_vars = []                # (key, tk variable) of current form
        self.field_maps = {}                # key -> valuemap (friendly->gam value)
        self.current_task = None
        self.current_key = None             # (category, task name) of current_task
        self.domain_section = ""            # "" = run against the saved default
        self._preview_after_id = None       # pending live-preview refresh

        # ---- text size (remembered in gamgui.ini) ---------------------------
        # An index into TEXT_SCALES. Out-of-range or bad values fall back to
        # the normal size so a hand-edited .ini can never break the window.
        try:
            idx = self.config_parser.getint("gamgui", "text_size",
                                            fallback=TEXT_SCALE_DEFAULT)
        except ValueError:
            idx = TEXT_SCALE_DEFAULT
        self.text_scale_index = (idx if 0 <= idx < len(TEXT_SCALES)
                                 else TEXT_SCALE_DEFAULT)
        self._base_font_sizes = {}          # named font -> its original size

        # ---- Favorites and Recent tasks (gamgui_tasklists.json) -------------
        # Each entry is [category, task name]. Names (not positions) are
        # stored so the lists survive catalog updates that reorder tasks.
        self.favorites, self.recent = self._load_tasklists()

        self._build_layout()
        self._populate_tree()
        self._apply_theme()                  # paint light or dark on first show
        self._apply_text_scale()             # apply the remembered text size
        self.after(100, self._poll_output)
        cfg_folder, cfg_source = self._effective_cfg_dir()
        self._log("Session start. gam path: " + (self.gam_path or "NOT FOUND")
                  + " | GAM config folder: " + cfg_folder + " (" + cfg_source + ")")
        if not self.gam_path:
            self._append_output("WARNING: gam was not found. Use Settings > Set up "
                                "GAM (install / authorize)... or Locate gam...\n")
            # 2.97: offer the setup window straight away (it can install GAM).
            self.after(1200, lambda: self._open_gam_setup(
                reason="GAMGUI could not find GAM on this computer."))
        if self.gam_cfg_dir and not os.path.isfile(
                os.path.join(self.gam_cfg_dir, "gam.cfg")):
            self._append_output("WARNING: no gam.cfg in the GAM config folder "
                                "set in GAMGUI (" + self.gam_cfg_dir + "). Use "
                                "Locate gam.cfg... (top right).\n")

        # Kick off the silent startup update check a moment after the window is
        # up, so it never delays the app appearing. Runs in a background thread.
        # 2.88: the daily GAM check rides on the same startup check (right
        # after it), so it runs when either switch is on.
        # 3.04: first, did an automatic update from last time finish?
        self._check_silent_update_result()
        if self.check_updates or self.check_gam_updates:
            self.after(1500, lambda: self._check_updates_async(auto=True))
        # First start after an update: show what changed since the version
        # this computer ran last (from the changelog built into the app).
        self.after(800, self._maybe_show_whats_new)
        # Which Google account GAM signs in as (shown in the top bar).
        self.after(300, self._refresh_gam_account)
        # 3.13: a folder other people can change? (after the window is up)
        if os.name == "nt" and self.folder_warning:
            self.after(2500, lambda: self._check_folders_async(auto=True))

    # ---- layout -------------------------------------------------------------
    def _build_layout(self):
        # Menu bar: a "View" menu with a Dark mode toggle. Kept minimal so it
        # does not crowd the window; the checkbutton reflects the saved state.
        menubar = tk.Menu(self)
        # "Settings" menu: where gam is, and which folder GAM reads gam.cfg
        # from. The config folder matters most on macOS, where apps opened
        # from Finder never see a GAMCFGDIR set in ~/.zshrc.
        settings_menu = tk.Menu(menubar, tearoff=0)
        # 2.97: install GAM, create its project and authorize it, in one window.
        settings_menu.add_command(label="Set up GAM (install / authorize)...",
                                  command=self._open_gam_setup)
        settings_menu.add_separator()
        settings_menu.add_command(label="Locate gam...", command=self._locate_gam)
        # 2.86: GAM installed as a Python library (pip install gam7).
        settings_menu.add_command(label="Install or update GAM as a Python "
                                  "library (pip)...", command=self._install_gam_pip)
        # 2.88: check for a newer GAM and update it the way it was installed.
        settings_menu.add_command(label="Update GAM...",
                                  command=lambda: self._check_gam_update(auto=False))
        settings_menu.add_separator()
        settings_menu.add_command(label="Locate gam.cfg...",
                                  command=self._choose_cfg_dir)
        settings_menu.add_command(label="Use GAM's default gam.cfg location",
                                  command=self._clear_cfg_dir)
        settings_menu.add_command(label="Where is my gam.cfg?",
                                  command=self._show_cfg_info)
        # 2.86: change GAM's settings without editing the file by hand.
        settings_menu.add_command(label="Edit gam.cfg...",
                                  command=self._open_cfg_editor)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        # "Reports" menu: the Report builder writes one scheduled .bat that
        # runs several ready-made reports into dated folders.
        reports_menu = tk.Menu(menubar, tearoff=0)
        reports_menu.add_command(label="Report builder...",
                                 command=self._open_report_builder)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        view_menu = tk.Menu(menubar, tearoff=0)
        self.dark_var = tk.BooleanVar(value=self.dark_mode)
        view_menu.add_checkbutton(label="Dark mode", variable=self.dark_var,
                                  command=self._toggle_dark)
        # Text size: bigger text for projectors / demos and high-DPI screens.
        # The accelerator text is only a label; the real key bindings are
        # set just below with bind_all so they work from any widget.
        view_menu.add_separator()
        view_menu.add_command(label="Larger text", accelerator="Ctrl++",
                              command=lambda: self._change_text_scale(+1))
        view_menu.add_command(label="Smaller text", accelerator="Ctrl+-",
                              command=lambda: self._change_text_scale(-1))
        view_menu.add_command(label="Normal text size", accelerator="Ctrl+0",
                              command=lambda: self._change_text_scale(0))
        menubar.add_cascade(label="View", menu=view_menu)
        # Ctrl+= is the unshifted "+" key on US keyboards; the keypad keys are
        # bound too. Returning "break" stops the key reaching the focused box.
        for seq, step in (("<Control-plus>", 1), ("<Control-equal>", 1),
                          ("<Control-KP_Add>", 1), ("<Control-minus>", -1),
                          ("<Control-KP_Subtract>", -1),
                          # "Key-0": a bare digit in a Tk event pattern means a
                          # MOUSE button, so the 0 key must be spelled Key-0.
                          ("<Control-Key-0>", 0), ("<Control-KP_0>", 0)):
            self.bind_all(seq, lambda _e, s=step: (self._change_text_scale(s),
                                                   "break")[1])

        # "Help" menu: manual update check, a toggle for the startup check, and
        # an About box. The checkbutton reflects/stores the saved preference.
        help_menu = tk.Menu(menubar, tearoff=0)
        # 3.17: the manual first - what most people open the Help menu for.
        help_menu.add_command(label="Manual", command=lambda: self._open_manual(pdf=False))
        help_menu.add_command(label="Manual as PDF", command=lambda: self._open_manual(pdf=True))
        help_menu.add_separator()
        help_menu.add_command(label="Check for updates now...",
                              command=lambda: self._check_updates_async(auto=False))
        self.check_updates_var = tk.BooleanVar(value=self.check_updates)
        help_menu.add_checkbutton(label="Check for updates at startup",
                                  variable=self.check_updates_var,
                                  command=self._toggle_check_updates)
        self.check_gam_updates_var = tk.BooleanVar(value=self.check_gam_updates)
        help_menu.add_checkbutton(label="Check for new GAM versions (once a day)",
                                  variable=self.check_gam_updates_var,
                                  command=self._toggle_check_gam_updates)
        self.auto_install_var = tk.BooleanVar(value=self.auto_install_updates)
        help_menu.add_checkbutton(label="Install updates automatically (no question)",
                                  variable=self.auto_install_var,
                                  command=self._toggle_auto_install)
        help_menu.add_separator()
        help_menu.add_command(label="What's new...",
                              command=lambda: self._show_whats_new(None))
        # Shared with the tick box inside the What's new window, so both
        # always agree.
        self.whats_new_var = tk.BooleanVar(value=self.show_whats_new)
        help_menu.add_checkbutton(label="Show What's new after an update",
                                  variable=self.whats_new_var,
                                  command=self._toggle_whats_new)
        # 3.13 (Windows): folders other people can change - check now, and
        # the startup warning on / off.
        if os.name == "nt":
            help_menu.add_separator()
            help_menu.add_command(
                label="Check for folders other people can change...",
                command=lambda: self._check_folders_async(auto=False))
            self.folder_warning_var = tk.BooleanVar(value=self.folder_warning)
            help_menu.add_checkbutton(
                label="Warn at startup about folders other people can change",
                variable=self.folder_warning_var,
                command=self._toggle_folder_warning)
            help_menu.add_separator()
        help_menu.add_command(label="About " + APP_NAME, command=self._show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        self.config(menu=menubar)

        # Top bar: gam path display + settings buttons.
        top = ttk.Frame(self, padding=(4, 4, 4, 0))
        top.pack(side="top", fill="x")
        ttk.Button(top, text="Locate gam.exe..." if os.name == "nt" else "Locate gam...",
                   command=self._locate_gam).pack(side="right")
        # Point GAM at a gam.cfg in another place (sets GAMCFGDIR for every
        # gam GAMGUI starts). Suggested by GAM developer Ross Scroggs.
        ttk.Button(top, text="Locate gam.cfg...",
                   command=self._choose_cfg_dir).pack(side="right", padx=(0, 4))

        # Section selector (named 'Section' - GAM's own term, suggested by GAM
        # developer Ross Scroggs): multi-tenant admins (e.g. MSPs) pick which gam.cfg
        # section a command runs against. "(default)" injects nothing and runs
        # against the saved default. A section is applied per-command via a
        # leading "select <section>" that GAM treats as a one-shot (verified
        # non-persistent), so the user's saved default is never disturbed.
        ttk.Button(top, text="+", width=2, command=self._add_domain).pack(side="right", padx=(0, 4))
        self.domain_var = tk.StringVar(value="(default)")
        self.domain_combo = ttk.Combobox(top, textvariable=self.domain_var,
                                          state="readonly", width=18,
                                          values=self._domain_choices())
        self.domain_combo.pack(side="right")
        self.domain_combo.bind("<<ComboboxSelected>>", self._on_domain_change)
        ttk.Label(top, text="Section:").pack(side="right", padx=(8, 2))
        if ENV_CFG_SECTION:
            # 2.97: GAMCFGSECTION chooses the section; show it, locked.
            self.domain_section = ENV_CFG_SECTION
            self.domain_var.set(self._domain_choices()[0])
            self.domain_combo.config(state="disabled")

        # Status line on its OWN row under the buttons: which gam, which
        # gam.cfg (and why), and which account GAM signs in as. Long network
        # paths and addresses used to push the Section dropdown off screen
        # when this shared the buttons' row (2.65).
        status = ttk.Frame(self, padding=(6, 2, 4, 4))
        status.pack(side="top", fill="x")
        self.path_label = ttk.Label(status, text="")
        self.path_label.pack(side="left")
        self._update_path_label()

        main = ttk.PanedWindow(self, orient="horizontal")
        main.pack(fill="both", expand=True)

        # Left: a search box above the category/task tree. The search filters
        # the tree live so a large command catalog stays navigable.
        left = ttk.Frame(main)
        main.add(left, weight=1)
        search_row = ttk.Frame(left, padding=(0, 0, 0, 4))
        search_row.pack(side="top", fill="x")
        ttk.Label(search_row, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_row, textvariable=self.search_var)
        self.search_entry.pack(side="left", fill="x", expand=True)
        # Enter opens the first match; Esc clears the search.
        self.search_entry.bind("<Return>", self._search_enter)
        self.search_entry.bind("<Escape>", lambda _e: self.search_var.set(""))
        # Rebuild the (filtered) tree whenever the search text changes.
        self.search_var.trace_add("write", lambda *_: self._populate_tree())
        self.tree = ttk.Treeview(left, show="tree", selectmode="browse")
        # 2.80: the group headings inside a category are shown in italics so
        # they read as headings, not tasks. A NAMED font, so the text-size
        # setting scales it with everything else (see _apply_text_scale).
        import tkinter.font as tkfont         # imported here: gam_web stubs tkinter
        try:
            normal = tkfont.nametofont("TkDefaultFont")
            base = getattr(self, "_base_font_sizes", {}).get(
                "TkDefaultFont", int(normal.cget("size")) or 9)
            # Kept on self: tkinter deletes a named font as soon as its
            # Python object is garbage-collected (seen: headings fell back
            # to a large default font).
            self._group_font = tkfont.Font(name="GamguiGroupFont",
                                           family=normal.cget("family"),
                                           size=base, slant="italic")
        except tk.TclError:
            pass                              # already made in this Tk
        self.tree.tag_configure("group", font="GamguiGroupFont")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.pack(side="top", fill="both", expand=True)
        # Right-click a task to add it to (or remove it from) Favorites.
        # Button-3 is the right button on Windows/Linux; macOS Tk reports the
        # right button as Button-2, so both are bound.
        self.tree_menu = tk.Menu(self, tearoff=0)
        self.tree.bind("<Button-3>", self._on_tree_right_click)
        self.tree.bind("<Button-2>", self._on_tree_right_click)

        # Right: form on top, command preview, output below.
        right = ttk.Frame(main, padding=6)
        main.add(right, weight=3)

        self.desc_label = ttk.Label(right, text="Select a task on the left.",
                                    wraplength=700, justify="left")
        self.desc_label.pack(anchor="w", fill="x")
        # Re-wrap the description to the panel's real width whenever it is
        # resized (or the text size changes), instead of a fixed 700 pixels.
        self.desc_label.bind(
            "<Configure>",
            lambda e: self.desc_label.config(wraplength=max(200, e.width - 8)))

        self.form_frame = ttk.Frame(right)
        self.form_frame.pack(fill="x", pady=6)

        preview_bar = ttk.Frame(right)
        preview_bar.pack(fill="x")
        ttk.Label(preview_bar, text="Command preview (editable):").pack(side="left")
        ttk.Button(preview_bar, text="Build", command=self._preview).pack(side="right")
        ttk.Button(preview_bar, text="Copy", command=self._copy).pack(side="right")
        # Saves the command as a .bat (Windows) / .sh (macOS, Linux) script
        # with logging - to double-click later or schedule (Task Scheduler).
        ttk.Button(preview_bar, text="Save as script...",
                   command=self._save_script).pack(side="right", padx=(0, 4))
        # "GAM docs" opens the GAM wiki page for the selected task in the web
        # browser (the right page is chosen by gam_catalog.task_doc_url).
        ttk.Button(preview_bar, text="GAM docs",
                   command=self._open_task_docs).pack(side="right", padx=(0, 4))
        # "Syntax" (2.70): the open task's command in GamCommands.txt - the
        # syntax file that comes WITH the installed GAM, so it matches that
        # version exactly and works offline.
        ttk.Button(preview_bar, text="Syntax",
                   command=self._show_syntax).pack(side="right", padx=(0, 4))
        # Adds / removes the selected task from Favorites. Its label flips
        # between "+ Favorite" and "- Favorite" (see _refresh_fav_button).
        self.fav_button = ttk.Button(preview_bar, text="+ Favorite",
                                     command=self._toggle_favorite_current)
        self.fav_button.pack(side="right", padx=(0, 4))

        self.preview_box = tk.Text(right, height=6, wrap="word")
        self.preview_box.pack(fill="x", pady=4)

        run_bar = ttk.Frame(right)
        run_bar.pack(fill="x")
        self.run_button = ttk.Button(run_bar, text="Run", command=self._run)
        self.run_button.pack(side="left")
        # Runs the open task in GAM's preview mode - shows what WOULD change
        # and changes nothing. Enabled only for tasks that support it (see
        # _refresh_dry_button).
        self.dry_button = ttk.Button(run_bar, text="Preview (dry run)",
                                     command=self._dry_run, state="disabled")
        self.dry_button.pack(side="left", padx=(4, 0))
        ttk.Button(run_bar, text="Stop", command=self._stop).pack(side="left", padx=4)
        # Turns the open task into a bulk job: pick a CSV, map fields to its
        # columns, and GAM runs the task once per row (gam csv ... gam ...).
        ttk.Button(run_bar, text="Run for each CSV row...",
                   command=self._open_bulk_dialog).pack(side="left", padx=4)
        ttk.Button(run_bar, text="Clear output", command=lambda:
                   self.output_box.delete("1.0", "end")).pack(side="right")
        ttk.Button(run_bar, text="Save output...",
                   command=self._save_output).pack(side="right", padx=(0, 4))
        # Keyboard shortcuts (work from anywhere in the window):
        #   Ctrl+F      jump to the task search box
        #   Ctrl+Enter  Run (exactly like the Run button - same confirmations)
        #   F1          open the GAM docs for the open task
        self.bind_all("<Control-f>", self._focus_search)
        self.bind_all("<Control-F>", self._focus_search)
        self.bind_all("<Control-Return>", lambda _e: (self._run(), "break")[1])
        self.bind_all("<F1>", lambda _e: (self._open_task_docs(), "break")[1])

        self.output_box = scrolledtext.ScrolledText(right, height=18, wrap="word",
                                                    state="normal")
        self.output_box.pack(fill="both", expand=True, pady=4)

        # Custom command entry lives as a synthetic tree item (see below).

    def _populate_tree(self):
        # Rebuild the whole tree from scratch (search filters it live). The
        # task's ORIGINAL index within its category is preserved in the item
        # values so _on_select still resolves TASKS[category][index] correctly.
        for item in self.tree.get_children():
            self.tree.delete(item)
        needle = ""
        if getattr(self, "search_var", None) is not None:
            needle = self.search_var.get().strip().lower()
        # Favorites and Recent sit at the very top (see _insert_special_nodes).
        self._insert_special_nodes(needle)
        for category, tasks in TASKS.items():
            # 2.80: tasks are shown under headings that group companion
            # tasks together (gam_catalog.TASK_GROUPS). While searching,
            # the matches are a plain list (in the same order).
            groups = task_groups(category)
            if needle:
                matches = [(index, task) for _heading, items in groups
                           for index, task in items
                           if self._task_matches(needle, category, task)]
                if not matches:
                    continue                # hide categories with no match
                parent = self.tree.insert("", "end", text=category, open=True)
                for index, task in matches:
                    self.tree.insert(parent, "end", text=task["name"],
                                     values=(category, index))
                continue
            parent = self.tree.insert("", "end", text=category, open=False)
            for heading, items in groups:
                holder = parent
                if heading:
                    holder = self.tree.insert(parent, "end", text=heading,
                                              open=False, tags=("group",))
                for index, task in items:
                    self.tree.insert(holder, "end", text=task["name"],
                                     values=(category, index))
        # The raw console is always available when not filtering.
        if not needle:
            self.tree.insert("", "end", text="Run ANY GAM command (advanced)",
                             values=("__custom__", 0))

    def _insert_special_nodes(self, needle=""):
        # Inserts the "Favorites" and "Recent" groups at the TOP of the tree.
        # Hidden while searching so search results are not shown twice. Each
        # entry shows "Category > Task" so e.g. "Create user" is unambiguous.
        # Entries whose task no longer exists (renamed in a newer version) are
        # skipped quietly. The groups are tagged "special" so they can be
        # refreshed later without rebuilding (and deselecting) the whole tree.
        if needle:
            return
        position = 0
        for title, entries in (("Favorites", self.favorites),
                               ("Recent", self.recent)):
            found = [(cat, name, self._task_index(cat, name))
                     for cat, name in entries]
            found = [f for f in found if f[2] is not None]
            if not found:
                continue
            parent = self.tree.insert("", position, text=title, open=True,
                                      tags=("special",))
            position += 1
            for cat, name, index in found:
                self.tree.insert(parent, "end", text=cat + " > " + name,
                                 values=(cat, index), tags=("special",))

    @staticmethod
    def _task_matches(needle, category, task):
        # Search rule: every WORD typed must appear somewhere in the task's
        # name, category, description, or GAM command template - so
        # "vacation", "cigroup", or "reset password" all find the right
        # tasks even when the exact words are not in the task's name.
        # 2.82: a word may also match its synonyms ("disable user" finds
        # Suspend, "mfa" finds 2-Step Verification) - gam_catalog.task_matches.
        return task_matches(needle, category, task)

    def _search_enter(self, _event=None):
        # Enter in the search box opens the FIRST matching task (the first
        # item that is a task, not a category or group heading).
        todo = list(self.tree.get_children(""))
        while todo:
            item = todo.pop(0)
            if self.tree.item(item, "values"):
                if self.tree.item(item, "values")[0] == "__custom__":
                    continue
                self.tree.selection_set(item)
                self.tree.see(item)
                self.tree.focus(item)
                return "break"
            todo[0:0] = list(self.tree.get_children(item))
        return "break"

    def _focus_search(self, _event=None):
        # Ctrl+F: jump to the search box with its text selected.
        self.search_entry.focus_set()
        self.search_entry.select_range(0, "end")
        return "break"

    def _save_output(self):
        # Saves everything in the output pane to a text file the user picks.
        # The output can contain names, email addresses, or a generated
        # password GAM printed - the file is saved exactly as shown, so store
        # it with care (see README "Safety and security").
        text = self.output_box.get("1.0", "end-1c")
        if not text.strip():
            messagebox.showinfo(APP_NAME, "The output pane is empty.")
            return
        path = filedialog.asksaveasfilename(
            title="Save output as", defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(text)
            self._log("Output saved to " + path)
        except OSError as exc:
            messagebox.showerror(APP_NAME, "Could not save the output:\n" + str(exc))

    def _save_script(self):
        # Writes the command in the preview to a script file: a .bat on
        # Windows (house-style header, Logs\ file with MM-DD-YYYY timestamps,
        # GAM's exit code, CRLF line endings) or a .sh on macOS/Linux. The
        # script runs EXACTLY the argument list GAMGUI would run - the
        # escaping is proven against the real cmd.exe in
        # tests/test_script_export.py.
        task = self.current_task
        if task and (task.get("workflow") or task.get("audit")
                     or task.get("external") or task.get("interactive")):
            messagebox.showinfo(APP_NAME, "This is a multi-step workflow run "
                                "by GAMGUI itself, so it cannot be saved as a "
                                "single script.")
            return
        command_text = self.preview_box.get("1.0", "end").strip()
        if not command_text or command_text.startswith("("):
            messagebox.showerror(APP_NAME, "Build a command first (fill in the "
                                 "required boxes).")
            return
        if command_text == getattr(self, "generated_display", None):
            argv = list(self.generated_argv)
        else:
            stripped = command_text[4:] if command_text.lower().startswith("gam ") \
                else command_text
            argv = win_split(stripped)
        argv = self._domain_prefix() + argv
        if not argv:
            return
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > Locate gam...")
            return
        warnings = []
        if contains_password(argv):
            warnings.append("This command contains a PASSWORD. The script would "
                            "store it in plain text - anyone who can read the "
                            "file can see it.")
        if task and task.get("destructive"):
            warnings.append("This task is marked DESTRUCTIVE. A script runs "
                            "WITHOUT asking for confirmation.")
        if serial_check_argv(argv):                              # 3.20
            warnings.append(SERIAL_SCRIPT_WARNING)
        if sync_list_warning(argv):                              # 3.20
            warnings.append(SYNC_SCRIPT_WARNING)
        if warnings and not messagebox.askyesno(
                APP_NAME + " - Save as script",
                "\n\n".join(warnings) + "\n\nSave the script anyway?",
                default="no"):
            return
        windows = os.name == "nt"
        ext = ".bat" if windows else ".sh"
        base = re.sub(r"[^A-Za-z0-9]+", "-", (task or {}).get(
            "name", "gam-command")).strip("-")[:60] or "gam-command"
        path = filedialog.asksaveasfilename(
            title="Save as script", defaultextension=ext,
            initialfile=base + ext,
            filetypes=[("Batch files" if windows else "Shell scripts", "*" + ext),
                       ("All files", "*.*")])
        if not path:
            return
        if windows and not self._script_path_ok(path):
            return
        name = os.path.splitext(os.path.basename(path))[0]
        title = (task or {}).get("name", "Custom GAM command")
        today = datetime.datetime.now().strftime("%m-%d-%Y")
        try:
            maker = make_bat_script if windows else make_sh_script
            text = maker(argv, self.gam_path, name, title, APP_VERSION, today,
                         cfg_dir=self.gam_cfg_dir)
            with open(path, "w", encoding="ascii", errors="replace",
                      newline="") as handle:
                handle.write(text)
            if not windows:
                os.chmod(path, 0o755)         # make the .sh executable
        except (OSError, ValueError) as exc:
            messagebox.showerror(APP_NAME, "Could not save the script:\n" + str(exc))
            return
        self._log("Saved script " + path + " for: " + title)
        messagebox.showinfo(
            APP_NAME, "Saved " + path + "\n\nRun it by double-clicking it, or "
            "schedule it (Windows Task Scheduler / cron). Its output and exit "
            "code are logged in a Logs folder next to the script.")

    def _refresh_special_nodes(self):
        # Re-draws only the Favorites / Recent groups. The rest of the tree -
        # and the task currently open in the form - are left alone, so adding
        # a favorite or running a task never wipes what the user typed.
        for iid in self.tree.get_children(""):
            if self.tree.tag_has("special", iid):
                self.tree.delete(iid)
        self._insert_special_nodes(self.search_var.get().strip().lower())

    def _task_index(self, category, name):
        # Position of a task (by name) within its category, or None if that
        # category or task no longer exists.
        for index, task in enumerate(TASKS.get(category, [])):
            if task["name"] == name:
                return index
        return None

    # ---- Favorites / Recent persistence -------------------------------------
    def _load_tasklists(self):
        # Reads gamgui_tasklists.json. Anything missing or malformed simply
        # yields empty lists - a damaged file must never stop GAMGUI starting.
        def clean(value):
            out = []
            if isinstance(value, list):
                for item in value:
                    if (isinstance(item, list) and len(item) == 2
                            and all(isinstance(x, str) for x in item)):
                        # 2.79: a task GAMGUI renamed keeps its place.
                        item = [item[0], TASK_RENAMES.get(item[1], item[1])]
                        if item not in out:
                            out.append(item)
            return out
        try:
            with open(TASKLISTS_PATH, encoding="utf-8") as handle:
                data = json.load(handle)
            return clean(data.get("favorites")), clean(data.get("recent"))[:RECENT_MAX]
        except Exception:
            return [], []

    def _save_tasklists(self):
        # Writes Favorites and Recent back to disk. A failure (read-only
        # folder, disk full) is logged but never interrupts the user.
        try:
            with open(TASKLISTS_PATH, "w", encoding="utf-8") as handle:
                json.dump({"favorites": self.favorites, "recent": self.recent},
                          handle, indent=1)
        except Exception as exc:
            self._log("Could not save Favorites/Recent: " + str(exc))

    def _remember_recent(self):
        # Moves the current task to the front of the Recent list (keeping the
        # newest RECENT_MAX), saves, and refreshes that part of the tree.
        if not self.current_key:
            return
        entry = list(self.current_key)
        self.recent = [entry] + [e for e in self.recent if e != entry]
        self.recent = self.recent[:RECENT_MAX]
        self._save_tasklists()
        self._refresh_special_nodes()
        self._remember_fields()

    def _remember_fields(self):
        # 2.90 (Gabe): boxes marked remember="name" keep what was typed when
        # the task ran (gamgui.ini 'remember_<name>'), e.g. the countries of
        # 'Sign-ins from outside your countries'. Blank is not saved.
        task = self.current_task or {}
        marked = [f for f in task.get("fields", []) if f.get("remember")]
        if not marked:
            return
        values = self._collect_values()
        for field in marked:
            text = (values.get(field["key"]) or "").strip()
            if text and text != self._remembered(field):
                self._save_setting("remember_" + field["remember"], text)

    def _remembered(self, field):
        # The value a remember="name" box starts with: the saved one, else
        # the field's default.
        if field.get("remember"):
            saved = self.config_parser.get("gamgui", "remember_" + field["remember"],
                                           fallback="")
            if saved.strip():
                return saved
        return field.get("default", "")

    def _is_favorite(self, key):
        return key is not None and list(key) in self.favorites

    def _toggle_favorite(self, key):
        # Adds the task to Favorites, or removes it if it is already there.
        if key is None:
            return
        entry = list(key)
        if entry in self.favorites:
            self.favorites.remove(entry)
        else:
            self.favorites.append(entry)
        self._save_tasklists()
        self._refresh_special_nodes()
        self._refresh_fav_button()

    def _toggle_favorite_current(self):
        # The "+ Favorite / - Favorite" button acts on the open task.
        if self.current_key is None:
            messagebox.showinfo(APP_NAME, "Select a task first.")
            return
        self._toggle_favorite(self.current_key)

    def _refresh_fav_button(self):
        # Keeps the button's label in step with the open task's state.
        if getattr(self, "fav_button", None) is None:
            return
        self.fav_button.config(
            text="- Favorite" if self._is_favorite(self.current_key)
            else "+ Favorite")

    def _on_tree_right_click(self, event):
        # Right-click menu for the task tree: add/remove a favorite and open
        # the task's GAM docs; on the Recent header, clear the Recent list.
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        menu = self.tree_menu
        menu.delete(0, "end")
        vals = self.tree.item(iid, "values")
        if not vals:
            if (self.tree.item(iid, "text") == "Recent"
                    and self.tree.tag_has("special", iid)):
                menu.add_command(label="Clear the Recent list",
                                 command=self._clear_recent)
            else:
                return                    # a category header: nothing to offer
        elif vals[0] == "__custom__":
            return
        else:
            category, index = vals[0], int(vals[1])
            task = TASKS[category][index]
            key = (category, task["name"])
            menu.add_command(
                label=("Remove from Favorites" if self._is_favorite(key)
                       else "Add to Favorites"),
                command=lambda k=key: self._toggle_favorite(k))
            menu.add_command(
                label="Open GAM docs for this task",
                command=lambda c=category, t=task: self._open_docs_url(
                    task_doc_url(c, t)))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _clear_recent(self):
        self.recent = []
        self._save_tasklists()
        self._refresh_special_nodes()

    # ---- CSV bulk runs ("Run for each CSV row...") ---------------------------
    def _open_bulk_dialog(self):
        # Lets ANY ordinary task run once per row of a CSV file. The user
        # picks the CSV, then chooses, field by field, whether each value
        # comes from a CSV column or from the form. The finished command (gam
        # csv <file> gam <task>) is put in the preview; the user still clicks
        # Run, so the normal destructive confirmation still applies.
        task = self.current_task
        # 2.92: the same rule as the browser version (gam_catalog).
        why_not = bulk_unavailable(task)
        if why_not:
            messagebox.showinfo(APP_NAME, why_not)
            return
        modes = bulk_field_modes(task)
        path = filedialog.askopenfilename(
            title="Select the CSV file to run this task for each row",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        # Read ONLY the header row - the data rows are read by GAM itself.
        # utf-8-sig drops the byte-order mark Excel adds to "CSV UTF-8" files.
        try:
            with open(path, newline="", encoding="utf-8-sig") as handle:
                header = next(csv.reader(handle), [])
        except Exception as exc:
            messagebox.showerror(APP_NAME, "Could not read the CSV file:\n"
                                 + str(exc))
            return
        columns = [col.strip() for col in header if col and col.strip()]
        if not columns:
            messagebox.showerror(APP_NAME, "The CSV file has no header row. "
                                 "The first row must hold the column names.")
            return
        self._build_bulk_dialog(task, modes, path, columns)

    def _build_bulk_dialog(self, task, modes, path, columns):
        form_choice = "(use the value in the form)"
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        dlg = tk.Toplevel(self)
        dlg.title(APP_NAME + " - Run for each CSV row")
        dlg.configure(bg=palette["bg"])
        dlg.transient(self)
        body = ttk.Frame(dlg, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, wraplength=620, justify="left", text=(
            "Task: " + task["name"] + "\nCSV: " + path + "\nColumns: "
            + ", ".join(columns) + "\n\nFor each box, choose the CSV column "
            "that holds its value (it changes every row), or leave it on the "
            "form value (the same for every row). Boxes shown as 'form value "
            "only' cannot change per row.")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        combos = {}
        row = 1
        for field in task["fields"]:
            key = field["key"]
            if key in ("todrive", "csvout"):
                continue                      # output is set in the main form
            ttk.Label(body, text=field["label"]).grid(row=row, column=0,
                                                      sticky="w", pady=2)
            if modes.get(key):
                combo = ttk.Combobox(body, state="readonly", width=34,
                                     values=[form_choice] + columns)
                # Pre-select a column whose name matches the field, e.g.
                # "Email" for an email box - the user can change it. 2.92:
                # the same guess as the browser version (gam_catalog).
                combo.set(bulk_guess_column(field, columns) or form_choice)
                combo.grid(row=row, column=1, sticky="we", pady=2, padx=6)
                combos[key] = combo
            else:
                ttk.Label(body, text="(form value only)").grid(
                    row=row, column=1, sticky="w", pady=2, padx=6)
            row += 1
        ttk.Label(body, text="Test run: only the first N rows (optional)").grid(
            row=row, column=0, sticky="w", pady=(8, 2))
        rows_var = tk.StringVar()
        ttk.Entry(body, textvariable=rows_var, width=8).grid(
            row=row, column=1, sticky="w", pady=(8, 2), padx=6)
        row += 1

        def build():
            mapping = {k: c.get() for k, c in combos.items()
                       if c.get() and c.get() != form_choice}
            display, argv, err = build_bulk_command(
                task, self._collect_values(), path, mapping,
                maxrows=rows_var.get(), domain_prefix=self._domain_prefix())
            if err:
                messagebox.showerror(APP_NAME, err, parent=dlg)
                return
            # Show the bulk command as the "generated" command so Run uses
            # this exact argument list (no re-parsing of the text).
            self.generated_display = "gam " + display
            self.generated_argv = argv
            self.preview_box.delete("1.0", "end")
            self.preview_box.insert("1.0", self.generated_display)
            # Dry-run twin (2.66): the same per-row loop in preview mode, so
            # "Preview (dry run)" shows what EVERY row would do before Run.
            # Remembered together with the bulk command it belongs to;
            # _dry_run only uses it while that bulk command is the current
            # one (a form change rebuilds the single command and drops it).
            self._bulk_dry = None
            if supports_dry_run(task):
                ddisplay, dargv, derr = build_bulk_command(
                    task, self._collect_values(), path, mapping,
                    maxrows=rows_var.get(),
                    domain_prefix=self._domain_prefix(), dry_run=True)
                if not derr:
                    self._bulk_dry = {"for": self.generated_display,
                                      "display": "gam " + ddisplay,
                                      "argv": dargv}
            self._append_output(
                "\n[Bulk command built: this task will run once per CSV row"
                + (" (first " + rows_var.get().strip() + " rows only)"
                   if rows_var.get().strip() else "")
                + ". "
                + ("Click Preview (dry run) to see what every row would "
                   "change, then Run. " if self._bulk_dry else "Click Run. ")
                + "Changing a box in the form rebuilds the single-run "
                "command.]\n")
            dlg.destroy()

        buttons = ttk.Frame(body)
        buttons.grid(row=row, column=0, columnspan=2, sticky="e", pady=(10, 0))
        ttk.Button(buttons, text="Build command", command=build).pack(side="left")
        ttk.Button(buttons, text="Cancel", command=dlg.destroy).pack(
            side="left", padx=(6, 0))
        body.columnconfigure(1, weight=1)
        dlg.grab_set()                        # modal: finish or cancel first

    # ---- pickers: OU tree, admin roles, privileges (2.68) -------------------
    def _gam_list(self, kind, callback, refresh=False, query=None):
        # Loads a list from this domain with a READ-ONLY gam print command, in
        # a background thread (the window stays responsive), and hands it to
        # callback(items, error) on the UI thread. Kept for the rest of the
        # session per Section, so pickers open instantly the second time;
        # refresh=True asks Google again (e.g. after adding an OU).
        #   ous        - gam print orgs fields orgunitpath  -> list of paths
        #   roles      - gam print adminroles               -> list of dicts
        #   privileges - gam print privileges               -> list of dicts
        #   users / groups - gam print users|groups         -> (email, name)
        #   courses / courses_all - gam print courses       -> list of dicts
        #   browsers / printers / buildings / resources / aliases
        #                         - gam print ...           -> list of dicts
        #   mobile - gam print mobile ... query <query>     -> list of dicts
        # A spec may add the exit codes that still mean "list is complete"
        # and a timeout in seconds (default: exit code 0 only, 300 s).
        # query: added as 'query <query>' (searched lists); each query is
        # kept separately.
        spec = PICK_LISTS[kind]                 # gam_catalog (2.83: shared)
        argv, parser = spec[0], spec[1]
        ok_codes = spec[2] if len(spec) > 2 else (0,)
        timeout = spec[3] if len(spec) > 3 else 300
        cache = self.__dict__.setdefault("_list_cache", {})
        if query:
            argv = argv + ["query", query]
        key = (kind, self.domain_section or "", query or "")
        if not refresh and key in cache:
            callback(cache[key], "")
            return
        if not self.gam_path:
            callback([], "gam was not found. Use Settings > Locate gam...")
            return
        full = [self.gam_path] + self._domain_prefix() + argv
        self._log("LIST (read-only): " + repr(full[1:]))

        def worker():
            items, error = [], ""
            try:
                # CREATE_NO_WINDOW: no console window may pop up for this
                # background lookup (the output is captured anyway).
                done = subprocess.run(
                    full, capture_output=True, text=True, encoding="utf-8",
                    errors="replace", timeout=timeout,
                    creationflags=NO_WINDOW)
                if done.returncode not in ok_codes:
                    tail = ((done.stderr or "") + (done.stdout or "")).strip()
                    error = (tail[-400:] if tail else
                             "GAM stopped with exit code %d" % done.returncode)
                else:
                    items = parser(done.stdout)
            except Exception as exc:
                error = str(exc)

            def finish():
                if not error:
                    cache[key] = items
                callback(items, error)
            self.output_queue.put(finish)
        threading.Thread(target=worker, daemon=True).start()

    def _picker_window(self, parent, title, size):
        # A small modal window in the current theme, used by every picker.
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        dlg = tk.Toplevel(parent)
        dlg.title(APP_NAME + " - " + title)
        dlg.configure(bg=palette["bg"])
        dlg.transient(parent)
        dlg.geometry(size)
        dlg.minsize(420, 380)
        body = ttk.Frame(dlg, padding=10)
        body.pack(fill="both", expand=True)
        return dlg, body

    def _pick_ou(self, parent, on_pick, multi=False, initial=""):
        # The OU tree. It starts with the OUs directly under the top level;
        # the arrow next to an OU opens it to show the OUs inside it. Typing
        # in the Find box lists every OU whose path contains the text, for
        # large trees. on_pick gets a path (or a list of paths when multi).
        dlg, body = self._picker_window(
            parent, "Choose OUs" if multi else "Choose an OU", "560x600")
        ttk.Label(body, wraplength=520, justify="left", text=(
            "Click the arrow next to an OU to see the OUs inside it. Or type "
            "part of a name to find it. "
            + ("Hold Ctrl to pick several. " if multi else
               "Double-click an OU to use it. "))).pack(fill="x")
        find_row = ttk.Frame(body)
        find_row.pack(fill="x", pady=(6, 4))
        ttk.Label(find_row, text="Find:").pack(side="left")
        find_var = tk.StringVar()
        find_entry = ttk.Entry(find_row, textvariable=find_var)
        find_entry.pack(side="left", fill="x", expand=True, padx=(4, 0))
        holder = ttk.Frame(body)
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, show="tree",
                            selectmode="extended" if multi else "browse")
        vsb = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        status = ttk.Label(body, text="Loading the OU list from Google...")
        status.pack(fill="x", pady=(4, 0))
        state = {"kids": {"/": []}, "paths": []}
        PLACEHOLDER = "__more__"

        def add_children(parent_path):
            # Inserts one level. An OU with OUs inside gets a hidden
            # placeholder child so Tk draws its open arrow; the real children
            # are added only when it is opened (fast even for huge trees).
            for child in state["kids"].get(parent_path, []):
                tree.insert(parent_path, "end", iid=child,
                            text=child.rsplit("/", 1)[1] or child)
                if state["kids"].get(child):
                    tree.insert(child, "end", iid=PLACEHOLDER + child,
                                text="...")

        def on_open(_event=None):
            node = tree.focus()
            if tree.exists(PLACEHOLDER + node):
                tree.delete(PLACEHOLDER + node)
                add_children(node)

        def show_tree():
            tree.delete(*tree.get_children())
            tree.insert("", "end", iid="/", open=True,
                        text="/  (top level - the whole organization)")
            add_children("/")

        def reveal(path):
            # Opens every parent of 'path' so it can be selected and seen.
            if not path or path == "/" or path not in state["paths"]:
                return
            chain, node = [], path
            while node != "/":
                node = node.rsplit("/", 1)[0] or "/"
                chain.append(node)
            for node in reversed(chain):
                if tree.exists(PLACEHOLDER + node):
                    tree.delete(PLACEHOLDER + node)
                    add_children(node)
                if tree.exists(node):
                    tree.item(node, open=True)
            if tree.exists(path):
                tree.selection_set(path)
                tree.see(path)

        def apply_find(*_args):
            text = find_var.get().strip().lower()
            if not text:
                show_tree()
                return
            tree.delete(*tree.get_children())
            hits = [p for p in state["paths"] if text in p.lower()]
            for path in hits[:1000]:
                tree.insert("", "end", iid=path, text=path)
            status.config(text="%d OU%s match." % (len(hits), "" if len(hits) == 1 else "s")
                          + (" Showing the first 1000." if len(hits) > 1000 else ""))

        def loaded(items, error):
            if not dlg.winfo_exists():
                return
            if error:
                status.config(text="Could not load the OU list: " + error
                              + "\nClose this window and type the OU path instead.")
                return
            state["paths"] = items
            state["kids"] = ou_children(items)
            status.config(text="%d OUs in this domain." % len(items))
            apply_find()
            if initial and not find_var.get().strip():
                reveal(initial.strip())

        def choose(_event=None):
            picked = [i for i in tree.selection() if not i.startswith(PLACEHOLDER)]
            if not picked:
                messagebox.showinfo(APP_NAME, "Click an OU first.", parent=dlg)
                return
            dlg.destroy()
            on_pick(picked if multi else picked[0])

        tree.bind("<<TreeviewOpen>>", on_open)
        if not multi:
            tree.bind("<Double-1>", choose)
        find_var.trace_add("write", apply_find)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Refresh list", command=lambda: (
            status.config(text="Loading the OU list from Google..."),
            self._gam_list("ous", loaded, refresh=True))).pack(side="left")
        ttk.Button(buttons, text="Cancel", command=dlg.destroy).pack(side="right")
        ttk.Button(buttons, text="Add selected OUs" if multi else "Use this OU",
                   command=choose).pack(side="right", padx=(0, 6))
        find_entry.focus_set()
        dlg.grab_set()
        self._gam_list("ous", loaded)

    def _pick_address(self, parent, kind, on_pick):
        # 2.82: a searchable list of this Section's users or groups.
        self._pick_table(parent, kind, on_pick)

    def _pick_course(self, parent, on_pick, include_all=False):
        # 2.83: a searchable list of this Section's Google Classroom courses.
        # Active and provisioned courses load first (quick); "Include archived
        # courses" loads every course, which can take a few minutes in a
        # district with years of archived classes.
        self._pick_table(parent, "courses", on_pick, include_all=include_all)

    def _pick_table(self, parent, kind, on_pick, include_all=False):
        # 2.83: the one window behind every list picker that is a table -
        # users, groups, courses, Chrome browsers, printers, buildings, rooms
        # and aliases (PICK_TABLES says what each shows). The list is read
        # with a READ-ONLY gam print command and kept for the session per
        # Section (see _gam_list). Find searches every column; at most 500
        # matches are listed at a time so very large domains stay quick.
        # on_pick gets the chosen row's ID (PICK_TABLES[kind]["id"]).
        spec = PICK_TABLES[kind]
        noun, plural = spec["noun"], spec["plural"]
        keys = [col[0] for col in spec["columns"]]
        article = spec.get("article", "a")      # "an alias"
        dlg, body = self._picker_window(parent, "Choose " + article + " " + noun,
                                        spec["size"])
        ttk.Label(body, wraplength=int(spec["size"].split("x")[0]) - 40,
                  justify="left", text=(
                      "Type part of " + spec["find"] + ", then double-click the "
                      + noun + " (or click it and 'Use this " + noun + "').")
                  ).pack(fill="x")
        find_var = tk.StringVar()
        all_var = tk.BooleanVar(value=bool(include_all))
        row = ttk.Frame(body)
        row.pack(fill="x", pady=(6, 4))
        ttk.Label(row, text="Find:").pack(side="left")
        entry = ttk.Entry(row, textvariable=find_var)
        entry.pack(side="left", fill="x", expand=True, padx=(4, 8))
        if spec.get("all_kind"):
            ttk.Checkbutton(row, text=spec["all_label"],
                            variable=all_var).pack(side="left")
        holder = ttk.Frame(body)
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, columns=keys, show="headings",
                            selectmode="browse")
        for key, title, width in spec["columns"]:
            tree.heading(key, text=title)
            tree.column(key, width=width)
        # A width-0 column is kept for Find but not shown (e.g. Device ID).
        tree["displaycolumns"] = [col[0] for col in spec["columns"] if col[2]]
        vsb = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        status = ttk.Label(body, text="")
        status.pack(fill="x", pady=(4, 0))
        # seq: only the newest load may fill the list (a slow full load must
        # not replace a quicker one the admin asked for afterwards).
        state = {"items": [], "seq": 0, "searched": None}
        limit = 500
        searched_list = bool(spec.get("search"))

        def as_dict(item):
            # The user / group lists are (email, name) pairs; the others
            # are dicts already.
            if isinstance(item, (tuple, list)):
                return dict(zip(keys, item))
            return item

        def fill(*_args):
            text = find_var.get().strip().lower()
            tree.delete(*tree.get_children())
            shown = 0
            total = 0
            for item in state["items"]:
                values = tuple(str(item.get(key, "")) for key in keys)
                if text and text not in " ".join(values).lower():
                    continue
                total += 1
                if shown < limit:
                    tree.insert("", "end", iid=item[spec["id"]], values=values)
                    shown += 1
            if searched_list and state["searched"] is None:
                status.config(text=spec["search_help"])
                return
            counted = noun if total == 1 else plural     # "1 user", "2 users"
            status.config(text=("%d %s" % (total, counted)) + (
                " - showing the first %d; type to narrow" % limit
                if total > limit else "") + ".")

        def search():
            # Searched lists: ask Google with the fixed queries for this list,
            # filled in with the (validated) Find text - see
            # gam_catalog.SEARCHED_LISTS.
            text = find_var.get().strip().lower()
            queries = search_queries(kind, text)
            if not queries:
                status.config(text=SEARCHED_LISTS[kind]["bad"])
                return
            state["searched"] = text
            load(queries=queries)

        def load(refresh=False, queries=None):
            state["seq"] += 1
            seq = state["seq"]
            everything = bool(spec.get("all_kind")) and all_var.get()
            status.config(text=spec["all_loading"] if everything
                          else spec["loading"])

            def loaded(items, error):
                if not dlg.winfo_exists() or seq != state["seq"]:
                    return
                if error:
                    status.config(text="Could not load the list: " + error)
                    return
                state["items"] = [as_dict(item) for item in items]
                fill()
            if spec.get("combine"):
                # "members": the users list and the groups list, merged
                # into one table once both have arrived.
                parts = {}

                def part_loaded(part, items, error):
                    parts[part] = (items, error)
                    if len(parts) < len(spec["combine"]):
                        return
                    names = spec["combine"]
                    errors = [parts[p][1] for p in names if parts[p][1]]
                    if errors:
                        loaded([], errors[0])
                    else:
                        lists = [parts[p][0] for p in names]
                        loaded(combine_rows(kind, lists), "")
                for part in spec["combine"]:
                    self._gam_list(part, lambda items, error, part=part:
                                   part_loaded(part, items, error), refresh=refresh)
                return
            if queries:
                # A searched list: one read-only search per query, merged
                # (each device once) when all have answered.
                answers = {}

                def query_loaded(number, items, error):
                    answers[number] = (items, error)
                    if len(answers) < len(queries):
                        return
                    errors = [answers[n][1] for n in sorted(answers) if answers[n][1]]
                    if errors:
                        loaded([], errors[0])
                    else:
                        loaded(merge_search_rows(kind, [answers[n][0] for n in
                                                        sorted(answers)]), "")
                for number, query in enumerate(queries):
                    self._gam_list(kind, lambda items, error, number=number:
                                   query_loaded(number, items, error),
                                   refresh=refresh, query=query)
                return
            list_kind = spec["all_kind"] if everything else kind
            self._gam_list(list_kind, loaded, refresh=refresh)

        def choose(_event=None):
            picked = tree.selection()
            if not picked:
                messagebox.showinfo(APP_NAME, "Click " + article + " " + noun
                                    + " first.", parent=dlg)
                return
            dlg.destroy()
            on_pick(picked[0])

        def enter_key(_event=None):
            # Enter in the Find box picks the match when only one is left.
            # In a searched list, new text is searched for first.
            rows = tree.get_children()
            if searched_list and find_var.get().strip().lower() != state["searched"]:
                search()
                return
            if len(rows) == 1:
                tree.selection_set(rows[0])
                choose()

        find_var.trace_add("write", fill)
        all_var.trace_add("write", lambda *_a: load())
        tree.bind("<Double-1>", choose)
        entry.bind("<Return>", enter_key)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        if searched_list:
            ttk.Button(row, text="Search", command=search).pack(side="left")

            def refresh_search():
                if state["searched"] is not None:
                    load(refresh=True,
                         queries=search_queries(kind, state["searched"]))
            ttk.Button(buttons, text="Refresh list",
                       command=refresh_search).pack(side="left")
        else:
            ttk.Button(buttons, text="Refresh list",
                       command=lambda: load(refresh=True)).pack(side="left")
        ttk.Button(buttons, text="Cancel", command=dlg.destroy).pack(side="right")
        ttk.Button(buttons, text="Use this " + noun,
                   command=choose).pack(side="right", padx=(0, 6))
        entry.focus_set()
        dlg.grab_set()
        if searched_list:
            fill()
        else:
            load()

    def _pick_role(self, parent, on_pick, multi=False):
        # This domain's admin roles (built-in and custom). on_pick gets a
        # role NAME (what GAM accepts), or a list of names when multi.
        dlg, body = self._picker_window(
            parent, "Choose admin roles" if multi else "Choose an admin role",
            "640x560")
        ttk.Label(body, wraplength=600, justify="left", text=(
            "Admin roles in this domain. Built-in roles show Google's name "
            "for them. " + ("Hold Ctrl to pick several." if multi else
                            "Double-click a role to use it."))).pack(fill="x")
        find_var = tk.StringVar()
        row = ttk.Frame(body)
        row.pack(fill="x", pady=(6, 4))
        ttk.Label(row, text="Find:").pack(side="left")
        entry = ttk.Entry(row, textvariable=find_var)
        entry.pack(side="left", fill="x", expand=True, padx=(4, 0))
        holder = ttk.Frame(body)
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, columns=("role", "kind", "name"),
                            show="headings",
                            selectmode="extended" if multi else "browse")
        for col, text, width in (("role", "Role", 280), ("kind", "Type", 80),
                                 ("name", "Name GAM uses", 220)):
            tree.heading(col, text=text)
            tree.column(col, width=width, stretch=(col != "kind"))
        vsb = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        status = ttk.Label(body, text="Loading admin roles from Google...")
        status.pack(fill="x", pady=(4, 0))
        state = {"roles": []}

        def fill(*_args):
            text = find_var.get().strip().lower()
            tree.delete(*tree.get_children())
            for index, role in enumerate(state["roles"]):
                label = role_label(role)
                if text and text not in (label + " " + role["name"] + " "
                                         + role["desc"]).lower():
                    continue
                tree.insert("", "end", iid=str(index), values=(
                    label, "Built-in" if role["system"] else "Custom",
                    role["name"]))

        def loaded(items, error):
            if not dlg.winfo_exists():
                return
            if error:
                status.config(text="Could not load the roles: " + error)
                return
            state["roles"] = items
            status.config(text="%d roles." % len(items))
            fill()

        def choose(_event=None):
            picked = [state["roles"][int(i)]["name"] for i in tree.selection()]
            if not picked:
                messagebox.showinfo(APP_NAME, "Click a role first.", parent=dlg)
                return
            dlg.destroy()
            on_pick(picked if multi else picked[0])

        find_var.trace_add("write", fill)
        if not multi:
            tree.bind("<Double-1>", choose)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Refresh list", command=lambda: (
            status.config(text="Loading admin roles from Google..."),
            self._gam_list("roles", loaded, refresh=True))).pack(side="left")
        ttk.Button(buttons, text="Cancel", command=dlg.destroy).pack(side="right")
        ttk.Button(buttons, text="Use selected" if multi else "Use this role",
                   command=choose).pack(side="right", padx=(0, 6))
        entry.focus_set()
        dlg.grab_set()
        self._gam_list("roles", loaded)

    def _pick_privileges(self, parent, on_pick, ou_only=True):
        # Admin privileges, for a custom role. on_pick gets the text for
        # GAM's 'privileges' argument (names separated by commas).
        dlg, body = self._picker_window(parent, "Choose privileges", "720x620")
        ttk.Label(body, wraplength=680, justify="left", text=(
            "Pick the privileges the role grants (hold Ctrl or Shift to pick "
            "several). The names are Google's. A role that will be limited "
            "to OUs may only hold privileges that can be limited to an OU - "
            "keep the box below ticked for that.")).pack(fill="x")
        row = ttk.Frame(body)
        row.pack(fill="x", pady=(6, 4))
        ttk.Label(row, text="Find:").pack(side="left")
        find_var = tk.StringVar()
        entry = ttk.Entry(row, textvariable=find_var)
        entry.pack(side="left", fill="x", expand=True, padx=(4, 8))
        ou_var = tk.BooleanVar(value=ou_only)
        ttk.Checkbutton(row, text="Only ones that can be limited to an OU",
                        variable=ou_var).pack(side="left")
        holder = ttk.Frame(body)
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, columns=("name", "service", "ou"),
                            show="headings", selectmode="extended")
        for col, text, width in (("name", "Privilege", 320),
                                 ("service", "Service", 200),
                                 ("ou", "OU-level", 80)):
            tree.heading(col, text=text)
            tree.column(col, width=width, stretch=(col != "ou"))
        vsb = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        status = ttk.Label(body, text="Loading privileges from Google...")
        status.pack(fill="x", pady=(4, 0))
        state = {"privs": [], "chosen": set()}

        def sync():
            # The rows on screen are the truth for what they show: picked
            # rows are added, unpicked visible rows removed. Rows hidden by
            # the filter keep their earlier choice.
            visible = set(tree.get_children())
            picked = set(tree.selection())
            state["chosen"] = (state["chosen"] - visible) | picked

        def fill(*_args):
            # Remember what is picked before redrawing, so filtering never
            # silently drops (or brings back) a choice.
            sync()
            text = find_var.get().strip().lower()
            tree.delete(*tree.get_children())
            shown = 0
            for index, priv in enumerate(state["privs"]):
                if ou_var.get() and not priv["ou"]:
                    continue
                if text and text not in (priv["name"] + " " + priv["service"]).lower():
                    continue
                iid = str(index)
                tree.insert("", "end", iid=iid, values=(
                    "  " * priv["depth"] + priv["name"], priv["service"] or "-",
                    "Yes" if priv["ou"] else "No"))
                shown += 1
            keep = [i for i in state["chosen"] if tree.exists(i)]
            if keep:
                tree.selection_set(keep)
            status.config(text="%d shown, %d picked." % (shown, len(state["chosen"])))

        def loaded(items, error):
            if not dlg.winfo_exists():
                return
            if error:
                status.config(text="Could not load the privileges: " + error)
                return
            state["privs"] = items
            fill()

        def on_select(_event=None):
            sync()
            status.config(text="%d picked." % len(state["chosen"]))

        def choose():
            sync()
            picked = [state["privs"][int(i)] for i in sorted(state["chosen"], key=int)]
            if not picked:
                messagebox.showinfo(APP_NAME, "Pick at least one privilege.",
                                    parent=dlg)
                return
            dlg.destroy()
            on_pick(privilege_tokens(picked, state["privs"]))

        find_var.trace_add("write", fill)
        ou_var.trace_add("write", fill)
        tree.bind("<<TreeviewSelect>>", on_select)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Cancel", command=dlg.destroy).pack(side="right")
        ttk.Button(buttons, text="Use selected", command=choose).pack(
            side="right", padx=(0, 6))
        entry.focus_set()
        dlg.grab_set()
        self._gam_list("privileges", loaded)

    # ---- "Set up an administrator" window (2.68) ----------------------------
    def _open_admin_setup(self):
        # One window for a new admin: the account, the roles, and where they
        # apply. Nothing runs until Run is clicked and confirmed; the plan
        # (the ordered GAM commands) comes from gam_catalog.new_admin_plan.
        existing = getattr(self, "_admin_dlg", None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return
        last = getattr(self, "_admin_setup_last", {})   # never holds a password
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        dlg = tk.Toplevel(self)
        self._admin_dlg = dlg
        dlg.title(APP_NAME + " - Set up an administrator")
        dlg.configure(bg=palette["bg"])
        dlg.transient(self)
        dlg.geometry("860x820")
        dlg.minsize(760, 600)

        # Scrollable body (small screens / large text).
        holder = ttk.Frame(dlg)
        holder.pack(fill="both", expand=True)
        canvas = tk.Canvas(holder, bg=palette["bg"], highlightthickness=0)
        vsb = ttk.Scrollbar(holder, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        body = ttk.Frame(canvas, padding=10)
        window_id = canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda _e: canvas.configure(
            scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(
            window_id, width=e.width))

        def wheel(event):
            if getattr(event, "num", None) in (4, 5):
                step = -1 if event.num == 4 else 1
            else:
                step = -1 if event.delta > 0 else 1
            canvas.yview_scroll(step * 3, "units")
        dlg.bind("<MouseWheel>", wheel)
        dlg.bind("<Button-4>", wheel)
        dlg.bind("<Button-5>", wheel)

        ttk.Label(body, wraplength=800, justify="left", text=(
            "Set up an administrator in one place: the account, the admin "
            "roles, and where they apply. Nothing changes until you click "
            "Run and confirm - 'Show the commands' lists exactly what will "
            "run first.")).pack(fill="x", pady=(0, 8))
        v = {}                                   # name -> tk variable

        def svar(name, default=""):
            v[name] = tk.StringVar(value=last.get(name, default))
            return v[name]

        # -- 1. account ------------------------------------------------------
        box1 = ttk.LabelFrame(body, text="1. The admin's account", padding=8)
        box1.pack(fill="x", pady=(0, 8))
        ttk.Label(box1, text="Email address *").grid(row=0, column=0, sticky="w")
        ttk.Entry(box1, textvariable=svar("email"), width=44).grid(
            row=0, column=1, columnspan=3, sticky="we", padx=6, pady=2)
        create_var = svar("create", "exists")
        ttk.Radiobutton(box1, text="The account already exists",
                        variable=create_var, value="exists").grid(
            row=1, column=1, sticky="w", padx=6)
        ttk.Radiobutton(box1, text="Create the account now",
                        variable=create_var, value="yes").grid(
            row=1, column=2, columnspan=2, sticky="w", padx=6)
        new_rows = []

        def add_row(r, label, widget):
            lab = ttk.Label(box1, text=label)
            lab.grid(row=r, column=0, sticky="w", pady=2)
            widget.grid(row=r, column=1, columnspan=3, sticky="we", padx=6, pady=2)
            new_rows.append((lab, widget))
        add_row(2, "First name *", ttk.Entry(box1, textvariable=svar("first")))
        add_row(3, "Last name *", ttk.Entry(box1, textvariable=svar("last")))
        pw_var = tk.StringVar()                  # never remembered between opens
        pw_frame = ttk.Frame(box1)
        pw_entry = ttk.Entry(pw_frame, textvariable=pw_var, show="*", width=30)
        pw_entry.pack(side="left", fill="x", expand=True)

        def generate():
            # 16 characters from letters, digits, and a few symbols that are
            # easy to read out loud and to type (no quotes or spaces).
            import secrets as _secrets
            alphabet = ("ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz"
                        "23456789!@#$%*-_+=")
            while True:
                pw = "".join(_secrets.choice(alphabet) for _ in range(16))
                if (re.search(r"[A-Z]", pw) and re.search(r"[a-z]", pw)
                        and re.search(r"[0-9]", pw) and re.search(r"[^A-Za-z0-9]", pw)):
                    break
            pw_var.set(pw)
            pw_entry.config(show="")             # show it so it can be handed over
        ttk.Button(pw_frame, text="Generate", command=generate).pack(side="left", padx=(4, 0))
        ttk.Button(pw_frame, text="Show / hide", command=lambda: pw_entry.config(
            show="" if pw_entry.cget("show") else "*")).pack(side="left", padx=(4, 0))
        ttk.Button(pw_frame, text="Copy", command=lambda: (
            self.clipboard_clear(), self.clipboard_append(pw_var.get()))).pack(
            side="left", padx=(4, 0))
        add_row(4, "Password *", pw_frame)
        must_var = tk.BooleanVar(value=last.get("must_change", True))
        add_row(5, "", ttk.Checkbutton(box1, variable=must_var,
                text="Must choose a new password at first sign-in"))
        ou_frame = ttk.Frame(box1)
        ttk.Entry(ou_frame, textvariable=svar("account_ou")).pack(
            side="left", fill="x", expand=True)
        ttk.Button(ou_frame, text="Browse OUs...", command=lambda: self._pick_ou(
            dlg, v["account_ou"].set, initial=v["account_ou"].get())).pack(
            side="left", padx=(4, 0))
        add_row(6, "Put the account in OU (optional)", ou_frame)
        add_row(7, "Email the sign-in details to (optional)",
                ttk.Entry(box1, textvariable=svar("notify")))
        box1.columnconfigure(1, weight=1)

        def follow_create(*_args):
            state = "normal" if create_var.get() == "yes" else "disabled"
            for lab, widget in new_rows:
                for w in [widget] + list(widget.winfo_children()):
                    try:
                        w.configure(state=state)
                    except tk.TclError:
                        pass                     # frames have no state
        create_var.trace_add("write", follow_create)

        # -- 2. roles ---------------------------------------------------------
        box2 = ttk.LabelFrame(body, text="2. Admin roles", padding=8)
        box2.pack(fill="x", pady=(0, 8))
        ttk.Label(box2, wraplength=780, justify="left", text=(
            "Click to tick or untick a role (you can tick several). The list "
            "is your domain's roles, built-in and custom.")).pack(fill="x")
        list_row = ttk.Frame(box2)
        list_row.pack(fill="x", pady=(4, 0))
        roles_list = tk.Listbox(list_row, selectmode="multiple", height=8,
                                exportselection=False, bg=palette["entry_bg"],
                                fg=palette["fg"], selectbackground=palette["select_bg"],
                                selectforeground=palette["select_fg"])
        rsb = ttk.Scrollbar(list_row, orient="vertical", command=roles_list.yview)
        roles_list.configure(yscrollcommand=rsb.set)
        rsb.pack(side="right", fill="y")
        roles_list.pack(side="left", fill="x", expand=True)
        roles_status = ttk.Label(box2, text="Loading admin roles from Google...")
        roles_status.pack(fill="x", pady=(2, 4))
        role_state = {"roles": [], "picked": set(last.get("roles", []))}

        ticked_label = ttk.Label(box2, text="Ticked: (none)", wraplength=780,
                                 justify="left")

        def show_ticked():
            names = {r["name"]: role_label(r) for r in role_state["roles"]}
            shown = sorted(names.get(n, n) for n in role_state["picked"])
            ticked_label.config(text="Ticked: " + (", ".join(shown) if shown
                                                   else "(none)"))

        def remember_roles(*_args):
            role_state["picked"] = {role_state["roles"][i]["name"]
                                    for i in roles_list.curselection()}
            show_ticked()

        def roles_loaded(items, error):
            if not dlg.winfo_exists():
                return
            if error:
                roles_status.config(text="Could not load the roles: " + error)
                return
            role_state["roles"] = items
            roles_list.delete(0, "end")
            for i, role in enumerate(items):
                roles_list.insert("end", role_label(role)
                                  + ("   [built-in]" if role["system"] else "   [custom]"))
                if role["name"] in role_state["picked"]:
                    roles_list.selection_set(i)
            roles_status.config(text="%d roles. Super Admin can only be given "
                                "for the whole organization." % len(items))
            show_ticked()
        roles_list.bind("<<ListboxSelect>>", remember_roles)
        ticked_label.pack(fill="x", pady=(0, 4))
        ttk.Button(box2, text="Refresh roles", command=lambda: (
            roles_status.config(text="Loading admin roles from Google..."),
            self._gam_list("roles", roles_loaded, refresh=True))).pack(anchor="w")

        new_role_var = tk.BooleanVar(value=bool(last.get("new_role_name")))
        ttk.Checkbutton(box2, text="Also create a NEW custom role and give it",
                        variable=new_role_var).pack(anchor="w", pady=(8, 2))
        nr = ttk.Frame(box2)
        nr.pack(fill="x")
        ttk.Label(nr, text="Role name").grid(row=0, column=0, sticky="w")
        ttk.Entry(nr, textvariable=svar("new_role_name")).grid(
            row=0, column=1, columnspan=2, sticky="we", padx=6, pady=2)
        ttk.Label(nr, text="Description (optional)").grid(row=1, column=0, sticky="w")
        ttk.Entry(nr, textvariable=svar("new_role_desc")).grid(
            row=1, column=1, columnspan=2, sticky="we", padx=6, pady=2)
        ttk.Label(nr, text="Privileges").grid(row=2, column=0, sticky="w")
        privs_var = svar("new_role_privs_label", list(NEWADMIN_PRIVS)[0])
        ttk.Combobox(nr, textvariable=privs_var, state="readonly", width=46,
                     values=list(NEWADMIN_PRIVS)).grid(
            row=2, column=1, sticky="w", padx=6, pady=2)
        list_var = svar("new_role_list")
        pick_btn = ttk.Button(nr, text="Pick privileges...", command=lambda:
                              self._pick_privileges(
                                  dlg, list_var.set,
                                  ou_only=(scope_var.get() == "ous")))
        pick_btn.grid(row=2, column=2, sticky="w")
        picked_label = ttk.Label(nr, text="")
        picked_label.grid(row=3, column=1, columnspan=2, sticky="w", padx=6)
        nr.columnconfigure(1, weight=1)

        def follow_privs(*_args):
            mode = NEWADMIN_PRIVS.get(privs_var.get(), "all_ou")
            on = new_role_var.get()
            pick_btn.config(state="normal" if (on and mode == "list") else "disabled")
            count = len([p for p in list_var.get().split(",") if p.strip()])
            picked_label.config(text=("%d privileges picked" % count)
                                if mode == "list" else "")
            for child in nr.winfo_children():
                if child is pick_btn:
                    continue
                try:
                    child.configure(state=("readonly" if isinstance(child, ttk.Combobox)
                                           else "normal") if on else "disabled")
                except tk.TclError:
                    pass
        for var in (privs_var, list_var):
            var.trace_add("write", follow_privs)
        new_role_var.trace_add("write", follow_privs)

        # -- 3. where ---------------------------------------------------------
        box3 = ttk.LabelFrame(body, text="3. Where the roles apply", padding=8)
        box3.pack(fill="x", pady=(0, 8))
        scope_var = svar("scope", "customer")
        ttk.Radiobutton(box3, text="The whole organization",
                        variable=scope_var, value="customer").pack(anchor="w")
        ttk.Radiobutton(box3, text="Only these OUs (and the OUs inside them)",
                        variable=scope_var, value="ous").pack(anchor="w")
        ous_row = ttk.Frame(box3)
        ous_row.pack(fill="x", pady=(4, 0))
        ous_list = tk.Listbox(ous_row, height=5, selectmode="extended",
                              exportselection=False, bg=palette["entry_bg"],
                              fg=palette["fg"], selectbackground=palette["select_bg"],
                              selectforeground=palette["select_fg"])
        ous_list.pack(side="left", fill="x", expand=True)
        for ou in last.get("ous", []):
            ous_list.insert("end", ou)
        ou_btns = ttk.Frame(ous_row)
        ou_btns.pack(side="left", padx=(6, 0), anchor="n")

        def add_ous(paths):
            have = set(ous_list.get(0, "end"))
            for path in ([paths] if isinstance(paths, str) else paths):
                if path not in have:
                    ous_list.insert("end", path)
                    have.add(path)
            scope_var.set("ous")
        ttk.Button(ou_btns, text="Add OUs...", command=lambda: self._pick_ou(
            dlg, add_ous, multi=True)).pack(fill="x")
        ttk.Button(ou_btns, text="Remove", command=lambda: [
            ous_list.delete(i) for i in reversed(ous_list.curselection())]).pack(
            fill="x", pady=(4, 0))
        typed = ttk.Frame(box3)
        typed.pack(fill="x", pady=(4, 0))
        ttk.Label(typed, text="Or type an OU path:").pack(side="left")
        typed_var = tk.StringVar()
        typed_entry = ttk.Entry(typed, textvariable=typed_var, width=40)
        typed_entry.pack(side="left", padx=4)

        def add_typed(_event=None):
            path = typed_var.get().strip()
            if path:
                add_ous(path if path.startswith("/") else "/" + path)
                typed_var.set("")
        typed_entry.bind("<Return>", add_typed)
        ttk.Button(typed, text="Add", command=add_typed).pack(side="left")

        # -- 4. optional ------------------------------------------------------
        box4 = ttk.LabelFrame(body, text="4. Optional", padding=8)
        box4.pack(fill="x", pady=(0, 8))
        ttk.Label(box4, text="Access ends on (MM-DD-YYYY)").grid(row=0, column=0, sticky="w")
        ttk.Entry(box4, textvariable=svar("expdate"), width=14).grid(
            row=0, column=1, sticky="w", padx=6, pady=2)
        ttk.Label(box4, text="at (time, blank = midnight)").grid(row=0, column=2, sticky="w")
        ttk.Entry(box4, textvariable=svar("exptime"), width=10).grid(
            row=0, column=3, sticky="w", padx=6, pady=2)
        zone = datetime.datetime.now().astimezone().tzname()
        ttk.Label(box4, text=("Leave the date blank for access that does not "
                              "end. Your time zone (" + zone + "); at most one "
                              "year ahead.")).grid(
            row=1, column=0, columnspan=4, sticky="w")
        gamhelp_var = tk.BooleanVar(value=last.get("gamhelp", False))
        ttk.Checkbutton(box4, variable=gamhelp_var, text=(
            "They will run GAM themselves - show the steps for that "
            "afterwards")).grid(row=2, column=0, columnspan=4, sticky="w", pady=(6, 0))

        # -- commands preview + buttons ----------------------------------------
        preview = tk.Text(body, height=8, wrap="word", bg=palette["entry_bg"],
                          fg=palette["fg"], insertbackground=palette["fg"])
        preview.pack(fill="x", pady=(0, 6))

        def values():
            return {
                "email": v["email"].get(), "create": create_var.get(),
                "first": v["first"].get(), "last": v["last"].get(),
                "password": pw_var.get(), "must_change": must_var.get(),
                "account_ou": v["account_ou"].get(), "notify": v["notify"].get(),
                "roles": sorted(role_state["picked"]),
                "new_role_name": v["new_role_name"].get() if new_role_var.get() else "",
                "new_role_desc": v["new_role_desc"].get(),
                "new_role_privs": NEWADMIN_PRIVS.get(privs_var.get(), "all_ou"),
                "new_role_list": list_var.get(),
                "scope": scope_var.get(), "ous": list(ous_list.get(0, "end")),
                "expdate": v["expdate"].get(), "exptime": v["exptime"].get(),
                "gamhelp": gamhelp_var.get()}

        def plan_or_error():
            supers = [r["name"] for r in role_state["roles"] if r["super"]] \
                or ["_SEED_ADMIN_ROLE"]
            try:
                labels = {r["name"]: role_label(r) for r in role_state["roles"]}
                return new_admin_plan(values(), super_roles=supers,
                                      role_labels=labels), ""
            except ValueError as exc:
                return None, str(exc)

        def show_commands():
            plan, error = plan_or_error()
            preview.delete("1.0", "end")
            if error:
                preview.insert("1.0", "(" + error + ")")
                return None
            lines = []
            for n, (label, argv, _kind) in enumerate(plan["steps"], 1):
                lines.append("%d. %s\n   gam %s" % (n, label, redact_secrets(
                    " ".join(quote_if_needed(a) for a in argv))))
            preview.insert("1.0", "\n".join(lines))
            return plan

        def run():
            plan = show_commands()
            if plan is None:
                messagebox.showerror(APP_NAME, preview.get("1.0", "end").strip()
                                     .strip("()"), parent=dlg)
                return
            if self.running_proc is not None or \
                    str(self.run_button.cget("state")) == "disabled":
                messagebox.showinfo(APP_NAME, "A command is already running.",
                                    parent=dlg)
                return
            keep = values()
            keep.pop("password", None)           # a password is never kept
            keep["new_role_privs_label"] = privs_var.get()
            self._admin_setup_last = keep
            dlg.destroy()
            self._run_new_admin(plan, keep["gamhelp"],
                                pw_var.get() if plan["created"] else "")

        buttons = ttk.Frame(body)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Show the commands", command=show_commands).pack(side="left")
        ttk.Button(buttons, text="GAM docs", command=lambda: webbrowser.open(
            WIKI_BASE + "Administrators")).pack(side="left", padx=(6, 0))
        ttk.Button(buttons, text="Close", command=dlg.destroy).pack(side="right")
        ttk.Button(buttons, text="Run", command=run).pack(side="right", padx=(0, 6))
        follow_create()
        follow_privs()
        self._gam_list("roles", roles_loaded)

    def _run_new_admin(self, plan, gamhelp, password):
        # Runs the new-admin plan (gam_catalog.new_admin_plan) in a worker
        # thread. 2.84: the confirmation text and the run itself are shared
        # with the browser version (gam_workflows.new_admin_confirm /
        # run_new_admin); this keeps the desktop parts - the GAM version
        # check, the Yes / No box, and the sign-in window.
        email = plan["email"]
        if not self._gam_new_enough([a for _l, a, _k in plan["steps"]]):
            self._open_admin_setup()              # back to the window
            return
        summary, keyword = gam_workflows.new_admin_confirm(plan)
        if keyword is None:
            if not messagebox.askyesno(APP_NAME + " - CONFIRM", summary):
                self._open_admin_setup()          # back to the window
                return
        self.workflow_cancel = False
        self.run_button.config(state="disabled")

        def created():
            # The new account's sign-in details, shown ONCE in their own
            # window (never in the output or the log).
            if password:
                self.output_queue.put(lambda: self._show_signin(email, password))

        def worker():
            try:
                gam_workflows.run_new_admin(_DesktopIO(self), plan, keyword, summary,
                                            gamhelp, on_created=created)
            except Exception as exc:
                self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                self._log("NEW ADMIN WORKFLOW ERROR: " + str(exc))
            finally:
                self.running_proc = None
                self.output_queue.put(None)

        threading.Thread(target=worker, daemon=True).start()

    def _show_signin(self, email, password):
        # The new account's sign-in details, shown ONCE in a small window so
        # they can be copied and handed over. Not written to the output pane
        # or the log.
        dlg, body = self._picker_window(self, "Sign-in details", "520x220")
        dlg.minsize(420, 200)
        ttk.Label(body, wraplength=480, justify="left", text=(
            "The account was created. Give these sign-in details to the new "
            "admin now - GAMGUI does not keep the password anywhere.")).pack(fill="x")
        for label, value in (("Email", email), ("Password", password)):
            row = ttk.Frame(body)
            row.pack(fill="x", pady=(6, 0))
            ttk.Label(row, text=label, width=10).pack(side="left")
            entry = ttk.Entry(row)
            entry.insert(0, value)
            entry.config(state="readonly")
            entry.pack(side="left", fill="x", expand=True)
            ttk.Button(row, text="Copy", command=lambda val=value: (
                self.clipboard_clear(), self.clipboard_append(val))).pack(
                side="left", padx=(4, 0))
        ttk.Button(body, text="Close", command=dlg.destroy).pack(anchor="e", pady=(10, 0))

    def _field_picker(self, task, field, var):
        # The picker button a form box gets, or None: (button text, command,
        # scope dropdown key or None). See gam_catalog.ou_picker_mode.
        mode = ou_picker_mode(task, field)
        if mode is not None:
            return ("Browse OUs...",
                    lambda: self._pick_ou(self, var.set, initial=var.get()),
                    mode[1] if isinstance(mode, tuple) else None)
        if role_picker(task, field):
            return ("Pick...", lambda: self._pick_role(self, var.set), None)
        if privilege_picker(task, field):
            return ("Pick...", lambda: self._pick_privileges(self, var.set), None)
        kind = address_picker(task, field)
        if kind:
            return ("Pick...", lambda: self._pick_address(
                self, kind + "s", var.set), None)
        course_mode = course_picker(task, field)
        if course_mode:
            return ("Pick...", lambda: self._pick_course(
                self, var.set, include_all=(course_mode == "all")), None)
        id_kind = id_picker(task, field)
        if id_kind:
            return ("Pick...", lambda: self._pick_table(self, id_kind, var.set),
                    None)
        member_kind = (member_picker(task, field)
                       or shareddrive_picker(task, field)
                       or matter_picker(task, field)
                       or chromebook_picker(task, field)
                       or calendar_picker(task, field))
        if member_kind:
            return ("Pick...", lambda: self._pick_table(
                self, member_kind, var.set), None)
        return None

    def _script_path_ok(self, path, parent=None):
        # Warns (default No) when a .bat is being saved where Task Scheduler
        # may fail to start it: a path containing & ( ) % ^ or ! - cmd.exe
        # drops the quotes around such a path. Double-clicking still works.
        bad = sorted(set(ch for ch in path if ch in RISKY_SCRIPT_PATH_CHARS))
        if not bad:
            return True
        return messagebox.askyesno(
            APP_NAME, "The script's path contains " + " ".join(bad) + ".\n\n"
            "Windows Task Scheduler can fail to start a script saved there "
            "(double-clicking it still works). A plain folder in your own "
            "profile, such as C:\\Users\\<you>\\GAM-Scripts, avoids the "
            "problem - and unlike a folder made at the top of C: (such as "
            "C:\\GAM7), other users cannot change a script there.\n\n"
            "Save it here anyway?",
            default="no", parent=parent or self)

    # ---- Report builder -------------------------------------------------------
    def _open_report_builder(self):
        # One window to tick ready-made reports (see gam_reports.py) and save
        # them as ONE Windows .bat for Task Scheduler. Nothing runs here; the
        # window only writes a script file. Only one builder window at a time.
        existing = getattr(self, "_report_dlg", None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        dlg = tk.Toplevel(self)
        self._report_dlg = dlg
        dlg.title(APP_NAME + " - Report builder")
        dlg.configure(bg=palette["bg"])
        dlg.transient(self)
        dlg.geometry("900x700")
        dlg.minsize(700, 500)
        outer = ttk.Frame(dlg, padding=10)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, wraplength=860, justify="left", text=(
            "Tick the reports you want, then Save script. You get one script "
            "that runs them all - a Windows .bat for Task Scheduler or a "
            "macOS / Linux .sh for cron (Script type, below). Each report is "
            "saved as CSV files in "
            "<output folder>\\<report name>\\<MM-DD-YYYY>\\, with a log in a "
            "Logs folder next to the script. The reports hold staff and "
            "student data: keep the output folder where only IT can read "
            "it.")).pack(fill="x", pady=(0, 8))

        # -- scrollable list of reports ------------------------------------
        # A Canvas with a Frame inside is Tk's standard scrollable panel.
        holder = ttk.Frame(outer)
        holder.pack(fill="both", expand=True)
        canvas = tk.Canvas(holder, bg=palette["bg"], highlightthickness=0)
        vsb = ttk.Scrollbar(holder, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        inner = ttk.Frame(canvas)
        window_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda _e: canvas.configure(
            scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(
            window_id, width=e.width))

        def wheel(event):
            # Windows/macOS send <MouseWheel> with a delta; Linux sends
            # buttons 4/5. The Toplevel binding covers every widget in it.
            if getattr(event, "num", None) in (4, 5):
                step = -1 if event.num == 4 else 1
            else:
                step = -1 if event.delta > 0 else 1
            canvas.yview_scroll(step * 3, "units")
        dlg.bind("<MouseWheel>", wheel)
        dlg.bind("<Button-4>", wheel)
        dlg.bind("<Button-5>", wheel)

        heading = ("TkDefaultFont", 10, "bold")
        rows = {}                  # report key -> {"on": BooleanVar, "vars": {}}
        section = None
        grid_row = 0
        for report in gam_reports.REPORTS:
            if report["section"] != section:
                section = report["section"]
                ttk.Label(inner, text=section, font=heading).grid(
                    row=grid_row, column=0, sticky="w", pady=(10, 2))
                grid_row += 1
            on = tk.BooleanVar(value=False)
            ttk.Checkbutton(inner, text=report["name"], variable=on).grid(
                row=grid_row, column=0, sticky="w", padx=(8, 0))
            grid_row += 1
            ttk.Label(inner, text=report["desc"], wraplength=780,
                      justify="left").grid(row=grid_row, column=0, sticky="w",
                                           padx=(32, 0))
            grid_row += 1
            opt_vars = {}
            if report["options"]:
                box = ttk.Frame(inner)
                box.grid(row=grid_row, column=0, sticky="w", padx=(32, 0),
                         pady=(2, 4))
                grid_row += 1
                line = None
                for opt in report["options"]:
                    # The sheet's tab box shares the sheet-link line.
                    if not (opt["kind"] == "tab" and line is not None
                            and line.sheet_line):
                        line = ttk.Frame(box)
                        line.pack(anchor="w")
                        line.sheet_line = opt["kind"] == "sheet"
                    if opt["kind"] == "sheet":
                        var = tk.StringVar(value="")
                        ttk.Label(line, text="Also update a Google Sheet "
                                  "(link or ID, optional):").pack(side="left")
                        ttk.Entry(line, textvariable=var, width=34).pack(
                            side="left", padx=4)
                    elif opt["kind"] == "tab":
                        var = tk.StringVar(value="")
                        ttk.Label(line, text="Tab:").pack(side="left")
                        ttk.Entry(line, textvariable=var, width=18).pack(
                            side="left", padx=4)
                    elif opt["kind"] == "bool":
                        var = tk.BooleanVar(value=opt["default"])
                        ttk.Checkbutton(line, text=opt["label"],
                                        variable=var).pack(side="left")
                    elif opt["kind"] == "period":
                        var = tk.StringVar(value=opt["default"])
                        ttk.Label(line, text=opt["label"] + ":").pack(side="left")
                        ttk.Combobox(line, textvariable=var, state="readonly",
                                     width=26, values=gam_reports.PERIOD_LABELS
                                     ).pack(side="left", padx=4)
                    else:                       # int / countries: typed value
                        var = tk.StringVar(value=str(opt["default"]))
                        ttk.Label(line, text=opt["label"] + ":").pack(side="left")
                        ttk.Entry(line, textvariable=var,
                                  width={"int": 8, "ou": 30, "domains": 34,
                                         "domains_opt": 34}.get(opt["kind"], 20)
                                  ).pack(side="left", padx=4)
                    opt_vars[opt["key"]] = var
            rows[report["key"]] = {"on": on, "vars": opt_vars}

        # -- output settings + buttons ---------------------------------------
        bottom = ttk.Frame(outer)
        bottom.pack(fill="x", pady=(8, 0))
        out_var = tk.StringVar()
        keep_var = tk.StringVar(value="0")
        ttk.Label(bottom, text="Output folder:").grid(row=0, column=0, sticky="w")
        ttk.Entry(bottom, textvariable=out_var).grid(row=0, column=1,
                                                     sticky="we", padx=4)

        def browse_out():
            folder = filedialog.askdirectory(parent=dlg, mustexist=False,
                                             title="Folder for the reports")
            if folder:
                out_var.set(os.path.normpath(folder))
        ttk.Button(bottom, text="Browse...", command=browse_out).grid(
            row=0, column=2)
        ttk.Label(bottom, text="(blank = a Reports folder next to the "
                  "script)").grid(row=1, column=1, sticky="w", padx=4)
        keep_line = ttk.Frame(bottom)
        keep_line.grid(row=2, column=0, columnspan=3, sticky="w", pady=(6, 0))
        ttk.Label(keep_line, text="Delete dated report folders older than").pack(
            side="left")
        ttk.Entry(keep_line, textvariable=keep_var, width=6).pack(side="left",
                                                                 padx=4)
        ttk.Label(keep_line, text="days (0 = keep everything)").pack(side="left")
        # Google Sheets: which account writes to the sheets (it must be able
        # to edit them). Blank = the admin account GAM is authorized as.
        sheet_user_var = tk.StringVar()
        ttk.Label(bottom, text="Sheets account:").grid(row=3, column=0,
                                                       sticky="w", pady=(6, 0))
        sheet_line = ttk.Frame(bottom)
        sheet_line.grid(row=3, column=1, columnspan=2, sticky="w", pady=(6, 0))
        ttk.Entry(sheet_line, textvariable=sheet_user_var, width=34).pack(
            side="left", padx=4)
        ttk.Label(sheet_line, text="(blank = GAM's admin account; it must be "
                  "able to edit the sheets)").pack(side="left")
        # Email: a summary (row count per report) from GAM's own sendemail -
        # no SMTP password stored anywhere.
        email_when_var = tk.StringVar(value=gam_reports.EMAIL_WHEN[0])
        email_to_var = tk.StringVar()
        email_from_var = tk.StringVar()
        email_attach_var = tk.BooleanVar(value=False)
        ttk.Label(bottom, text="Email summary:").grid(row=4, column=0,
                                                      sticky="w", pady=(6, 0))
        mail_line = ttk.Frame(bottom)
        mail_line.grid(row=4, column=1, columnspan=2, sticky="w", pady=(6, 0))
        ttk.Combobox(mail_line, textvariable=email_when_var, state="readonly",
                     width=38, values=gam_reports.EMAIL_WHEN).pack(side="left",
                                                                  padx=4)
        ttk.Label(mail_line, text="to:").pack(side="left")
        ttk.Entry(mail_line, textvariable=email_to_var, width=34).pack(
            side="left", padx=4)
        mail_line2 = ttk.Frame(bottom)
        mail_line2.grid(row=5, column=1, columnspan=2, sticky="w")
        ttk.Checkbutton(mail_line2, text="Attach the CSV files (5 MB or less "
                        "each - they contain personal data)",
                        variable=email_attach_var).pack(side="left", padx=4)
        ttk.Label(mail_line2, text="From (optional):").pack(side="left",
                                                            padx=(8, 0))
        ttk.Entry(mail_line2, textvariable=email_from_var, width=26).pack(
            side="left", padx=4)
        # Script type: a Windows .bat (Task Scheduler) or a macOS / Linux
        # bash .sh (cron). Defaults to this computer's kind; either can be
        # made on any system (e.g. build a .sh on Windows for a Linux box).
        script_types = ["Windows batch file (.bat)",
                        "macOS / Linux shell script (.sh)"]
        type_var = tk.StringVar(value=script_types[0 if os.name == "nt" else 1])
        ttk.Label(bottom, text="Script type:").grid(row=6, column=0, sticky="w",
                                                    pady=(6, 0))
        ttk.Combobox(bottom, textvariable=type_var, state="readonly", width=34,
                     values=script_types).grid(row=6, column=1, sticky="w",
                                               padx=4, pady=(6, 0))
        bottom.columnconfigure(1, weight=1)

        def is_sh():
            return type_var.get() == script_types[1]

        def selection():
            # [(key, {option: value})] for ticked reports, in catalog order.
            chosen = []
            for report in gam_reports.REPORTS:
                row = rows[report["key"]]
                if row["on"].get():
                    chosen.append((report["key"],
                                   {k: v.get() for k, v in row["vars"].items()}))
            return chosen

        def apply_settings(data):
            # Load choices saved earlier (gamgui.ini or a saved script).
            for row in rows.values():
                row["on"].set(False)
            for key, values in data.get("reports", []):
                row = rows.get(key)
                if row is None:
                    continue                    # a report this version lacks
                row["on"].set(True)
                for opt_key, value in (values or {}).items():
                    if opt_key in row["vars"]:
                        if isinstance(value, list):
                            value = " ".join(value)
                        row["vars"][opt_key].set(value)
            out_var.set(data.get("out_root", ""))
            keep_var.set(str(data.get("keep_days", 0)))
            sheet_user_var.set(data.get("sheet_user", ""))
            when = data.get("email_when", gam_reports.EMAIL_WHEN[0])
            email_when_var.set(when if when in gam_reports.EMAIL_WHEN
                               else gam_reports.EMAIL_WHEN[0])
            email_to_var.set(data.get("email_to", ""))
            email_from_var.set(data.get("email_from", ""))
            email_attach_var.set(bool(data.get("email_attach", False)))

        def build(name):
            maker = (gam_reports.make_report_sh if is_sh()
                     else gam_reports.make_report_script)
            try:
                return maker(
                    selection(), self.gam_path or "", name, APP_VERSION,
                    datetime.datetime.now().strftime("%m-%d-%Y"),
                    out_root=out_var.get(), keep_days=keep_var.get(),
                    cfg_dir=self.gam_cfg_dir, sheet_user=sheet_user_var.get(),
                    email_to=email_to_var.get(), email_when=email_when_var.get(),
                    email_attach=email_attach_var.get(),
                    email_from=email_from_var.get())
            except ValueError as exc:
                messagebox.showerror(APP_NAME + " - Report builder", str(exc),
                                     parent=dlg)
                return None

        def remember(text):
            # Keep the builder's last choices in gamgui.ini (the same line the
            # script stores), so the window reopens the way it was left.
            for tag in (gam_reports.SETTINGS_TAG, gam_reports.SH_SETTINGS_TAG):
                blobs = [line[len(tag):] for line in text.splitlines()
                         if line.startswith(tag)]
                if blobs:
                    try:
                        self._save_setting("report_builder", blobs[0])
                    except OSError:
                        pass
                    return

        def preview():
            text = build("GAM-Daily-Reports")
            if text is None:
                return
            remember(text)
            view = tk.Toplevel(dlg)
            view.title(APP_NAME + " - Report script preview")
            view.transient(dlg)
            box = scrolledtext.ScrolledText(view, width=110, height=40,
                                            wrap="none")
            box.configure(bg=palette["entry_bg"], fg=palette["fg"],
                          insertbackground=palette["fg"])
            box.pack(fill="both", expand=True)
            box.insert("1.0", text.replace("\r\n", "\n"))
            box.configure(state="disabled")

        def save():
            if not self.gam_path:
                messagebox.showerror(APP_NAME, "gam was not found. Use "
                                     "Settings > Locate gam... first.", parent=dlg)
                return
            if build("check") is None:          # validate before asking where
                return
            sh = is_sh()
            ext = ".sh" if sh else ".bat"
            path = filedialog.asksaveasfilename(
                parent=dlg, title="Save report script",
                defaultextension=ext, initialfile="GAM-Daily-Reports" + ext,
                filetypes=[("Shell scripts" if sh else "Batch files", "*" + ext),
                           ("All files", "*.*")])
            if not path:
                return
            if not sh and not self._script_path_ok(path, parent=dlg):
                return
            text = build(os.path.splitext(os.path.basename(path))[0])
            if text is None:
                return
            try:
                with open(path, "w", encoding="ascii", newline="") as handle:
                    handle.write(text)
                if sh and os.name != "nt":
                    os.chmod(path, 0o755)        # let cron / ./script run it
            except OSError as exc:
                messagebox.showerror(APP_NAME, "Could not save the script:\n"
                                     + str(exc), parent=dlg)
                return
            remember(text)
            self._log("Saved report script " + path + " ("
                      + str(len(selection())) + " reports)")
            if sh:
                messagebox.showinfo(
                    APP_NAME + " - Report builder",
                    "Saved " + path + "\n\nTo run it every day with cron:\n"
                    "1. In Terminal: chmod +x '" + path + "' (GAMGUI does this "
                    "on macOS/Linux).\n"
                    "2. crontab -e and add a line such as:\n"
                    "   0 1 * * * '" + path + "'\n"
                    "   (1:00 AM daily - after midnight, so 'Yesterday' is a "
                    "complete day).\n"
                    "3. Run it once by hand first to check it.\n\n"
                    "Each run writes to the Logs folder next to the script. Exit "
                    "code 0 = all reports worked, 1 = one failed (see the log).",
                    parent=dlg)
                return
            messagebox.showinfo(
                APP_NAME + " - Report builder",
                "Saved " + path + "\n\nTo run it every day with Task Scheduler:\n"
                "1. Task Scheduler > Create Task. Name it (e.g. GAM daily reports).\n"
                "2. General: 'Run whether user is logged on or not', as an account "
                "that can read your GAM config folder.\n"
                "3. Triggers: New > Daily, e.g. 1:00 AM or later (after midnight, "
                "so 'Yesterday' is a complete day).\n"
                "4. Actions: New > Start a program > Browse to this .bat file.\n"
                "5. OK, then right-click the task > Run to test it once.\n\n"
                "Each run writes to the Logs folder next to the script. Exit code "
                "0 = all reports worked, 1 = one failed (see the log).",
                parent=dlg)

        def open_saved():
            path = filedialog.askopenfilename(
                parent=dlg, title="Open a saved report script",
                filetypes=[("Report scripts", "*.bat *.sh"), ("All files", "*.*")])
            if not path:
                return
            # Keep the type of the file that was opened (.sh or .bat).
            type_var.set(script_types[1 if path.lower().endswith(".sh") else 0])
            try:
                with open(path, encoding="ascii", errors="replace") as handle:
                    data = gam_reports.read_settings(handle.read())
            except (OSError, ValueError) as exc:
                messagebox.showerror(APP_NAME, "Could not load it:\n" + str(exc),
                                     parent=dlg)
                return
            apply_settings(data)
            messagebox.showinfo(APP_NAME, "Loaded the choices from " + path
                                + ". Change them, then Save script (you can "
                                "save over the same file).", parent=dlg)

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=(10, 0))
        ttk.Button(buttons, text="Open a saved report script...",
                   command=open_saved).pack(side="left")
        ttk.Button(buttons, text="Close", command=dlg.destroy).pack(side="right")
        ttk.Button(buttons, text="Save script...", command=save).pack(
            side="right", padx=6)
        ttk.Button(buttons, text="Preview script", command=preview).pack(
            side="right")

        # Reopen the way it was last left (if anything was saved before).
        saved = self.config_parser.get("gamgui", "report_builder", fallback="")
        if saved:
            try:
                apply_settings(gam_reports.read_settings(
                    gam_reports.SETTINGS_TAG + saved))
            except ValueError:
                pass                          # ignore a damaged saved line
        # Expose the pieces the tests drive (no effect on normal use).
        dlg.rb = {"rows": rows, "out": out_var, "keep": keep_var,
                  "save": save, "preview": preview, "open": open_saved,
                  "selection": selection, "sheet_user": sheet_user_var,
                  "email_when": email_when_var, "email_to": email_to_var,
                  "email_from": email_from_var, "email_attach": email_attach_var,
                  "type": type_var, "types": script_types}

    # ---- GAM documentation --------------------------------------------------
    def _open_task_docs(self):
        # Opens the GAM wiki page for the open task, or the wiki home page
        # when no task (or the "Run ANY GAM command" console) is selected.
        if self.current_key and self.current_task:
            url = task_doc_url(self.current_key[0], self.current_task)
        else:
            url = "https://github.com/GAM-team/GAM/wiki"
        self._open_docs_url(url)

    def _open_docs_url(self, url):
        # Opens a URL in the default browser. The URL always comes from the
        # built-in catalog (never from user input), so nothing untrusted is
        # ever opened.
        self._log("Open docs: " + url)
        try:
            webbrowser.open(url)
        except Exception as exc:
            messagebox.showerror(APP_NAME, "Could not open the browser:\n"
                                 + str(exc) + "\n\n" + url)

    # ---- text size -----------------------------------------------------------
    def _change_text_scale(self, step):
        # step +1 = larger, -1 = smaller, 0 = back to normal. Remembered in
        # gamgui.ini so the next launch opens at the same size.
        if step == 0:
            new = TEXT_SCALE_DEFAULT
        else:
            new = min(max(self.text_scale_index + step, 0), len(TEXT_SCALES) - 1)
        if new == self.text_scale_index and step != 0:
            return                            # already at the smallest/largest
        self.text_scale_index = new
        self._apply_text_scale()
        try:
            if not self.config_parser.has_section("gamgui"):
                self.config_parser.add_section("gamgui")
            self.config_parser.set("gamgui", "text_size", str(new))
            with open(INI_PATH, "w", encoding="utf-8") as handle:
                self.config_parser.write(handle)
        except Exception:
            pass                              # a settings-save failure is not fatal

    def _apply_text_scale(self):
        # Scales Tk's NAMED fonts, which every widget uses unless told
        # otherwise: TkDefaultFont (labels, buttons, tree), TkTextFont
        # (entries), TkFixedFont (command preview and output), and the rest.
        # Each font's ORIGINAL size is remembered the first time, so repeated
        # changes never drift. Tk sizes can be negative (meaning pixels
        # instead of points); the sign is kept.
        import tkinter.font as tkfont         # imported here: gam_web stubs tkinter
        factor = TEXT_SCALES[self.text_scale_index]
        for name in ("TkDefaultFont", "TkTextFont", "TkFixedFont",
                     "TkMenuFont", "TkHeadingFont", "TkCaptionFont",
                     "TkSmallCaptionFont", "TkIconFont", "TkTooltipFont",
                     "GamguiGroupFont"):
            try:
                font = tkfont.nametofont(name)
            except tk.TclError:
                continue                      # this font does not exist here
            if name not in self._base_font_sizes:
                self._base_font_sizes[name] = int(font.cget("size")) or 9
            base = self._base_font_sizes[name]
            size = max(1, int(round(abs(base) * factor)))
            font.configure(size=size if base > 0 else -size)
        self._apply_rowheight()

    def _apply_rowheight(self):
        # The task tree does not grow its rows with the font by itself, so
        # set the row height from the current font's line spacing (+ padding).
        try:
            import tkinter.font as tkfont
            line = tkfont.nametofont("TkDefaultFont").metrics("linespace")
            self.style.configure("Treeview", rowheight=line + 6)
        except Exception:
            pass

    # ---- task selection and form building -----------------------------------
    def _on_select(self, _event):
        item = self.tree.selection()
        if not item:
            return
        vals = self.tree.item(item[0], "values")
        if not vals:                      # category header clicked
            return
        if vals[0] == "__custom__":
            self.current_key = None
            self._show_custom()
            self._refresh_fav_button()
            self._refresh_dry_button()
            return
        self.current_task = TASKS[vals[0]][int(vals[1])]
        self.current_key = (vals[0], self.current_task["name"])
        self._show_form(self.current_task)
        self._refresh_fav_button()
        self._refresh_dry_button()

    def _refresh_dry_button(self):
        # Enables "Preview (dry run)" only for tasks that support it.
        if hasattr(self, "dry_button"):
            self.dry_button.config(state="normal" if supports_dry_run(
                self.current_task) else "disabled")

    def _clear_form(self):
        # Cancel a pending live-preview refresh from the previous form so it
        # cannot fire against the new, half-built one.
        if self._preview_after_id is not None:
            try:
                self.after_cancel(self._preview_after_id)
            except Exception:
                pass
            self._preview_after_id = None
        for child in self.form_frame.winfo_children():
            child.destroy()
        self.field_vars = []
        self.field_maps = {}

    def _schedule_preview(self, *_args):
        # Live preview: called on every keystroke / dropdown change in the
        # form. Waits 200 ms after the LAST change before rebuilding the
        # command, so typing stays smooth instead of rebuilding per letter.
        if self._preview_after_id is not None:
            try:
                self.after_cancel(self._preview_after_id)
            except Exception:
                pass
        self._preview_after_id = self.after(200, self._run_scheduled_preview)

    def _run_scheduled_preview(self):
        self._preview_after_id = None
        self._preview()

    def _show_form(self, task):
        self._clear_form()
        desc = task["name"] + ": " + task["desc"]
        # Tasks that take a local date/time (the {zulu:...} token, e.g. a
        # temporary admin role expiration) name this computer's time zone so
        # it is clear what "your local time" means before it becomes UTC.
        # The zone NAME is shown (not today's offset) because the conversion
        # uses the offset in effect ON THE DATE ENTERED - e.g. a November date
        # after the daylight-saving change converts at the standard offset.
        if uses_local_time(task):
            zone = datetime.datetime.now().astimezone().tzname()
            desc += ("  [Times are in this computer's time zone (" + zone
                     + " right now); daylight saving time is applied for the "
                     "date you enter.]")
        if supports_dry_run(task):
            desc += ("  [Tip: 'Preview (dry run)' shows what this would "
                     "change, without changing anything.]")
        self.desc_label.config(text=desc)
        # (button, scope dropdown key): Browse OUs... on a box that takes an
        # email OR an OU OR ... is only enabled while its dropdown says OU.
        scope_buttons = []
        for row, field in enumerate(task["fields"]):
            label = field["label"] + (" *" if field["required"] else "")
            ttk.Label(self.form_frame, text=label).grid(row=row, column=0,
                                                        sticky="w", pady=2)
            # 2.90: a remember="name" box starts with its last-used value.
            var = tk.StringVar(value=self._remembered(field))
            # A valuemap makes the dropdown show friendly names; plain choices
            # show their values directly.
            vmap = field.get("valuemap")
            # 2.92: the same list as the browser - an optional dropdown with
            # no default has a blank first entry (blank = leave it as it is),
            # so a choice can be undone.
            choices = (dropdown_choices(field) if (vmap or field["choices"] is not None)
                       else None)
            if field.get("filepicker"):
                # "save" opens a Save-As dialog (for a CSV we are WRITING);
                # any other truthy value opens an Open dialog (a file we READ).
                mode = "save" if field.get("filepicker") == "save" else "open"
                widget = ttk.Frame(self.form_frame)
                ttk.Entry(widget, textvariable=var, width=48).pack(
                    side="left", fill="x", expand=True)
                # Only fields that ask for a CSV get the CSV-first file
                # filter; others (.eml, .pem, .p12, images, JSON) default to
                # "All files" so the right file is visible straight away.
                is_csv = "csv" in field["label"].lower()
                ttk.Button(widget, text="Browse...",
                           command=lambda v=var, m=mode, c=is_csv:
                           self._browse_file(v, m, c)).pack(
                    side="left", padx=(4, 0))
            elif choices is not None:
                widget = ttk.Combobox(self.form_frame, textvariable=var,
                                      values=choices, state="readonly", width=40)
                if choices:
                    # 2.91: start on the field's default (or remembered value)
                    # when it is a choice - not always the first choice.
                    var.set(dropdown_start(field, var.get()))
            else:
                # OU / admin role / privilege boxes get a picker button that
                # fills the box from this domain's own list (2.68). The box
                # stays typeable - the button is a helper, not a must.
                picker = self._field_picker(task, field, var)
                if picker is None:
                    widget = ttk.Entry(self.form_frame, textvariable=var, width=60)
                else:
                    text, command, scope_key = picker
                    widget = ttk.Frame(self.form_frame)
                    ttk.Entry(widget, textvariable=var, width=48).pack(
                        side="left", fill="x", expand=True)
                    button = ttk.Button(widget, text=text, command=command)
                    button.pack(side="left", padx=(4, 0))
                    if scope_key:
                        scope_buttons.append((button, scope_key))
            widget.grid(row=row, column=1, sticky="we", pady=2, padx=6)
            if vmap:
                self.field_maps[field["key"]] = vmap
            self.field_vars.append((field["key"], var))
            # Live preview: rebuild the command shortly after this field
            # changes (typing, a dropdown pick, or a Browse... selection).
            # Added AFTER the default is set above so building the form does
            # not queue a pointless refresh for every field.
            var.trace_add("write", self._schedule_preview)
        variables = dict(self.field_vars)
        for button, scope_key in scope_buttons:
            scope_var = variables.get(scope_key)
            if scope_var is None:
                continue

            def follow(*_args, b=button, k=scope_key, sv=scope_var):
                value = sv.get()
                value = self.field_maps.get(k, {}).get(value, value)
                b.config(state="normal" if value in OU_SCOPE_TYPES else "disabled")
            scope_var.trace_add("write", follow)
            follow()
        self.form_frame.columnconfigure(1, weight=1)
        self._preview()

    def _show_custom(self):
        self._clear_form()
        self.current_task = None
        self.desc_label.config(
            text="Run ANY GAM command: type any gam command below (without the "
                 "leading 'gam') and press Run. The selected Section applies to "
                 "it too. Full syntax reference: "
                 "https://github.com/GAM-team/GAM/wiki  Note: commands run "
                 "without a shell, so pipes (|) and > redirection are not "
                 "available - use GAM's own 'redirect csv ./file.csv' or "
                 "'todrive' instead.")
        self.preview_box.delete("1.0", "end")

    # ---- preview / copy -----------------------------------------------------
    def _browse_file(self, var, mode="open", csv_file=True):
        # Opens a file picker for a filepicker field and stores the chosen path.
        # mode "save" is used for a CSV we are about to WRITE (so it offers a
        # filename and warns before overwriting); "open" picks an existing file.
        # csv_file=False (any non-CSV field) lists "All files" first and uses a
        # neutral title, e.g. for .eml, .pem, .p12, image, or JSON files.
        types = [("CSV files", "*.csv"), ("All files", "*.*")]
        if mode == "save":
            path = filedialog.asksaveasfilename(
                title="Save results as CSV", defaultextension=".csv",
                filetypes=types)
        elif csv_file:
            path = filedialog.askopenfilename(
                title="Select CSV file", filetypes=types)
        else:
            path = filedialog.askopenfilename(
                title="Select file", filetypes=[("All files", "*.*")])
        if path:
            var.set(path)               # the live preview refreshes by itself
            self._preview()

    def _collect_values(self):
        # Translate any friendly dropdown selection back to the gam value.
        out = {}
        for key, var in self.field_vars:
            val = var.get()
            vmap = self.field_maps.get(key)
            if vmap and val in vmap:
                val = vmap[val]
            out[key] = val
        # 3.00: the account GAM signs in as (the status line) - a Chromebook
        # task reading serial numbers from a Google Sheet opens it as this
        # account unless the form names another (gam_catalog.cros_file_selector).
        account = getattr(self, "_gam_account", "") or ""
        if re.fullmatch(r"^[^@\s]+@[^@\s]+$", account):
            out[GAM_ADMIN_KEY] = account
        return out

    def _preview(self):
        if not self.current_task:
            return
        # The mailbox takeover audit previews the read-only checks it runs.
        if self.current_task.get("audit"):
            email = self._collect_values().get("email", "").strip()
            self.preview_box.delete("1.0", "end")
            if email:
                self.preview_box.insert(
                    "1.0", "READ-ONLY audit of " + email + ": show filters, "
                    "forwardingaddresses, sendas, delegates.")
            else:
                self.preview_box.insert("1.0", "(Missing required value: email)")
            return
        # Workflows preview a short description instead of one command.
        if self.current_task.get("workflow") == "newadmin":
            self.preview_box.delete("1.0", "end")
            self.preview_box.insert("1.0", "Click Run to open the Set up an "
                                    "administrator window. Nothing changes "
                                    "until you click Run there and confirm.")
            return
        if self.current_task.get("workflow") in ("classof", "dlpedit", "gradeou"):
            self.preview_box.delete("1.0", "end")
            self.preview_box.insert("1.0", "Click Run to open the window. "
                                    "Nothing changes until you confirm there.")
            return
        if self.current_task.get("workflow") in ("sdscan", "findsharing", "sdeach", "sdroles",
                                                 "sdexpand", "fileroles", "groupcompare",
                                                 "oucounts", "mailfroms", "drivedaily",
                                                 "driveaccess", "browserexts",
                                                 "lastgroupmail", "eventattendees",
                                                 "iptrace", "linkclicks", "foreignsignins",
                                                 "adminreview", "secreview"):
            self.preview_box.delete("1.0", "end")
            try:
                builder = {"sdscan": sd_scan_steps, "findsharing": find_sharing_steps,
                           "sdeach": sd_each_steps, "sdroles": sd_roles_steps,
                           "sdexpand": sd_expand_steps, "fileroles": file_roles_steps,
                           "groupcompare": group_compare_steps,
                           "oucounts": ou_counts_steps,
                           "mailfroms": mail_froms_steps,
                           "drivedaily": drive_daily_steps,
                           "driveaccess": drive_access_steps,
                           "browserexts": browser_exts_steps,
                           # 2.89: these two also return what the report needs.
                           "lastgroupmail": lambda v, f, s: last_group_mail_steps(v, f, s)[:2],
                           "eventattendees": lambda v, f, s: event_attendees_steps(v, f, s)[:2],
                           "iptrace": ip_trace_steps,
                           "linkclicks": lambda v, f, s: link_clicks_steps(v, f, s)[:2],
                           "foreignsignins": lambda v, f, s: foreign_signins_steps(v, f, s)[:2],
                           "adminreview": lambda v, f, s: admin_review_steps(v, f, s)[:2],
                           "secreview": security_review_steps,
                           }[self.current_task["workflow"]]
                steps, _files = builder(self._collect_values(), "<folder>", "<time>")
                text = ("Read-only scan (click Run) - %d gam commands, then "
                        "one report CSV:\n" % len(steps)) + "\n".join(
                    "  gam " + " ".join(quote_if_needed(a) for a in argv)
                    for _label, argv in steps)
            except ValueError as exc:
                text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "dupfiles":
            # 2.88: find = one read-only command; trash / untrash = the report.
            self.preview_box.delete("1.0", "end")
            values = self._collect_values()
            mode = values.get("mode") or "find"
            if mode in ("trash", "untrash"):
                text = ("Workflow (click Run; you type %s to confirm):\n  gam csv %s gam "
                        "user ~Owner %s drivefile ~id" % (
                            "TRASH" if mode == "trash" else "RESTORE",
                            quote_if_needed((values.get("csvfile") or "").strip()
                                            or "<report file>"), mode))
            else:
                try:
                    steps, _files = dup_files_steps(values, "<folder>", "<time>")
                    text = ("Read-only (click Run) - then GAMGUI lists the older copies:\n"
                            "  gam " + " ".join(quote_if_needed(a) for a in steps[0][1]))
                except ValueError as exc:
                    text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") in ("pirstart", "pircheck", "pirclose", "pirlist",
                                                 "matterstart", "mattercheck", "matterclose"):
            # 2.90: Public Information Requests - what Run will do. Start also
            # checks the form here, so a problem shows before Run.
            self.preview_box.delete("1.0", "end")
            wf_name = self.current_task["workflow"]
            text = {
                "pirstart": "Click Run: GAMGUI shows what it will create and asks first, then "
                            "creates the Vault matter, a saved search per service, holds (if "
                            "chosen), Gmail / Groups counts and an export per service - then "
                            "(by default) waits and downloads the exports.",
                "pircheck": "Click Run: shows each export's status and downloads the finished "
                            "ones (read-only in Vault). 'Finish the request' instead makes "
                            "what is missing and redoes failed exports.",
                "pirclose": "Click Run: you type CLOSE, then the request's holds are removed "
                            "and its Vault matter is closed.",
                "pirlist": "Click Run: lists the request matters (read-only).",
                # 3.12: Vault > Create / Check / Close a matter.
                "matterstart": "Click Run: GAMGUI shows what it will create and asks first, "
                               "then creates the Vault matter, a saved search per service, "
                               "holds (if chosen), Gmail / Groups counts and - unless 'No "
                               "exports now' - an export per service, then (by default) "
                               "waits and downloads the exports.",
                "mattercheck": "Click Run: shows each export's status and downloads the "
                               "finished ones (read-only in Vault). 'Finish the matter' "
                               "instead makes what is missing (exports too) and redoes "
                               "failed exports.",
                "matterclose": "Click Run: you type CLOSE, then the matter's holds are "
                               "removed and it is closed."}[wf_name]
            if wf_name in ("pirstart", "matterstart"):
                try:
                    pir_criteria(self._collect_values(),
                                 kind="matter" if wf_name == "matterstart" else "pir")
                except ValueError as exc:
                    text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "lockmany":
            # 2.89: a read-only record first, then the changes after LOCK.
            self.preview_box.delete("1.0", "end")
            try:
                steps, _files = lock_many_steps(self._collect_values(), "<folder>", "<time>")
                text = ("Workflow (click Run): first, read-only\n  gam " + " ".join(
                    quote_if_needed(a) for a in steps[0][1]) + "\nthen, after you type "
                    "LOCK:\n" + "\n".join("  gam " + " ".join(quote_if_needed(a) for a in argv)
                                          for _label, argv in steps[1:]))
            except ValueError as exc:
                text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "csvtools":
            # 2.89: local CSV work (two tools first run one read-only GAM list).
            self.preview_box.delete("1.0", "end")
            op = self.current_task.get("csvop")
            text = ("Runs on this PC (click Run): reads the CSV file(s) and writes a NEW "
                    "file in the folder - nothing in Google changes.")
            if op in ("addou", "addcrosid"):
                text += "\nFirst, read-only:\n  gam " + (
                    "print users fields primaryemail,ou" if op == "addou"
                    else "print cros fields serialnumber")
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") in ("oldcontacts", "vacationhtml", "sheetprotect",
                                                 "sdempty", "contactclean", "rmcontacts"):
            # 2.89: find = read-only commands; the other modes change things
            # from the report (or, copyeditors, from the two Sheets' ranges).
            self.preview_box.delete("1.0", "end")
            values = self._collect_values()
            wf, mode = self.current_task["workflow"], values.get("mode") or "find"
            report = quote_if_needed((values.get("csvfile") or "").strip() or "<report file>")
            changes = {
                ("oldcontacts", "delete"): ("DELETE", "user ~User delete contacts ~resourceName"),
                ("vacationhtml", "convert"): ("CONVERT", "user ~User vacation htmlmessage ~text"),
                ("vacationhtml", "putback"): ("RESTORE", "user ~User vacation message ~text"),
                ("sheetprotect", "remove"): ("REMOVE", "user ~User update sheet ~spreadsheetId "
                                                       "json ~JSON  (deleteProtectedRange)"),
                ("sheetprotect", "putback"): ("RESTORE", "user ~User update sheet ~spreadsheetId "
                                                         "json ~JSON  (addProtectedRange)"),
                ("sdempty", "putback"): ("RESTORE", "user ~User untrash drivefile ~id"),
                # 3.02: Other contacts deleted whole; saved ones lose the addresses.
                ("contactclean", "clean"): ("CLEAN", "user ~User delete othercontacts "
                                                     "~resourceName  (Other contacts)\n"
                                                     "  gam csv <work file> gam user ~User "
                                                     "clear contacts ~resourceName "
                                                     "emailclearpattern ~pattern "
                                                     "delete_cleared_contacts_with_no_emails"
                                                     "  (saved contacts)")}
            if wf == "rmcontacts":
                # 3.02: changes things straight away (after REMOVE is typed).
                try:
                    steps = rm_contacts_steps(values)[0]
                    text = ("Workflow (click Run; you type REMOVE to confirm) - reads the "
                            "account's aliases%s, then %d gam command(s) per address:\n"
                            % (" first" if (values.get("aliases") or "yes") == "yes"
                               else " (off)", 2) + "\n".join(
                                "  gam " + " ".join(quote_if_needed(a) for a in argv)
                                for _label, argv in steps))
                except ValueError as exc:
                    text = "(" + str(exc) + ")"
                self.preview_box.insert("1.0", text)
                return
            if (wf, mode) in changes:
                word, rest = changes[(wf, mode)]
                text = ("Workflow (click Run; you type %s to confirm), one row per line of\n"
                        "%s:\n  gam csv <work file> gam %s" % (word, report, rest))
            else:
                try:
                    builder = {"oldcontacts": old_contacts_steps,
                               "vacationhtml": vacation_html_steps,
                               "sheetprotect": sheet_protect_steps,
                               "sdempty": sd_empty_steps,
                               "contactclean": contact_clean_steps}[wf]
                    steps = builder(values, "<folder>", "<time>")[0]
                    after = {"copyeditors": " and the change, after you type COPY",
                             "empty": " (the record), then - after you type EMPTY - gam csv "
                                      "<record> gam user ~User trash drivefile ~id"}
                    text = ("Read-only (click Run) - %d gam command(s), then a report CSV%s:\n"
                            % (len(steps), after.get(mode, ""))) + "\n".join(
                        "  gam " + " ".join(quote_if_needed(a) for a in argv)
                        for _label, argv in steps)
                except ValueError as exc:
                    text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "mailcopy":
            # 3.06: two read-only steps, then - after Yes - one import per message.
            self.preview_box.delete("1.0", "end")
            try:
                steps = mail_copy_steps(self._collect_values(), "<working folder>")[0]
                text = ("Workflow (click Run; it asks Yes / No first):\n" + "\n".join(
                    "  gam " + " ".join(quote_if_needed(a) for a in argv)
                    for _label, argv in steps)
                    + "\n  gam csv <import file> noescapechar true gam user "
                    + quote_if_needed((self._collect_values().get("dst") or "").strip())
                    + " import message emlfile ~file charset ~charset labels ~labels")
            except ValueError as exc:
                text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "filterforwards":
            # 2.88: find = one read-only command; delete = the report's filters.
            self.preview_box.delete("1.0", "end")
            values = self._collect_values()
            if (values.get("mode") or "find") == "delete":
                text = ("Workflow (click Run; you type DELETE to confirm):\n  gam csv "
                        + quote_if_needed((values.get("csvfile") or "").strip()
                                          or "<report file>")
                        + " gam user ~User delete filter ~id")
            else:
                try:
                    steps, _files = filter_forward_steps(values, "<folder>", "<time>")
                    text = ("Read-only (click Run) - then GAMGUI keeps the filters that "
                            "forward outside your domains:\n  gam " + " ".join(
                                quote_if_needed(a) for a in steps[0][1]))
                except ValueError as exc:
                    text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "sdwriters":
            # 2.87: the read step (upgrade only) and the change, row by row.
            self.preview_box.delete("1.0", "end")
            values = self._collect_values()
            mode = values.get("mode") or "upgrade"
            record = ((values.get("csvfile") or "").strip() or "<record file>"
                      if mode == "undo" else "<folder>\\SharedDrives-Contributors-<time>.csv")
            lines = []
            if mode == "upgrade":
                _step, _files = sd_writers_read_step(values, "<folder>", "<time>")
                lines.append("  1. gam " + " ".join(quote_if_needed(a) for a in _step[1])
                             + "\n     (read-only; saved as the record file)")
            lines.append("  %d. gam %s" % (len(lines) + 1, " ".join(
                quote_if_needed(a) for a in sd_writers_command(record, mode))))
            self.preview_box.insert("1.0", "Workflow (click Run; you type %s to "
                                    "confirm before anything changes):\n"
                                    % ("UPGRADE" if mode == "upgrade" else "RESTORE")
                                    + "\n".join(lines))
            return
        if self.current_task.get("workflow") == "retire":
            self.preview_box.delete("1.0", "end")
            try:
                steps = retire_plan(self.current_task, self._collect_values())
                text = ("Workflow (click Run; you type RETIRE to confirm):\n"
                        + "\n".join("  %d. gam %s" % (i, " ".join(
                            quote_if_needed(a) for a in argv))
                            for i, (_l, argv) in enumerate(steps, 1))
                        + "\n  (step 2 deprovisions only the devices whose "
                        "powerwash Google accepted in step 1)")
            except ValueError as exc:
                text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "archivecourses":
            self.preview_box.delete("1.0", "end")
            self.preview_box.insert("1.0", "Workflow: find all ACTIVE Classrooms "
                                    "-> confirm (type ARCHIVE) -> archive them all. "
                                    "Click Run.")
            return
        if self.current_task.get("workflow") in ("bulklicense_csv", "bulklicense_sheet"):
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            act = "add" if v.get("action") == "add" else "remove"
            self.preview_box.insert("1.0",
                "Workflow: read Email/License rows -> translate names to SKUs "
                "-> confirm -> " + act + " each license via gam csv. Click Run.")
            return
        if self.current_task.get("workflow") in ("unshare", "reshare"):
            # Read the chosen CSV and describe exactly what Run will do.
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            path = (v.get("csvfile") or "").strip()
            if not path:
                self.preview_box.insert("1.0", "(Pick the CSV file)")
                return
            try:
                with open(path, encoding="utf-8-sig", newline="") as handle:
                    rows = list(csv.DictReader(handle))
                if self.current_task["workflow"] == "unshare":
                    actions, skipped = unshare_plan(rows, v.get("mode") or UNSHARE_MODES[0])
                    links = sum(1 for a in actions if a["kind"].startswith("anyone"))
                    members = sum(1 for a in actions if a.get("scope") == "drive")
                    text = ("Workflow (click Run; you type REMOVE to confirm):\n"
                            "  save an undo file, then remove %d outside people's "
                            "/ groups' / domains' access and %d public links on "
                            "%d files, as each file's owner or Shared Drive "
                            "organizer:\n  gam csv <list> gam user ~owner "
                            "delete drivefileacl ~doc_id ~perm\n"
                            % (len(actions) - links - members, links,
                               len(set(a["doc_id"] for a in actions
                                       if a.get("scope") != "drive"))))
                    if members:
                        text += ("  and %d outside Shared Drive members (admin):"
                                 "\n  gam csv <list> gam delete drivefileacl "
                                 "~doc_id ~perm\n" % members)
                    text += "  (%d rows will be skipped)" % len(skipped)
                else:
                    commands = reshare_commands(rows)
                    text = ("Workflow (click Run; you type RESTORE to confirm):\n"
                            + "\n".join("  %d x %s:  gam csv <list> %s" % (
                                len(r), kind, " ".join(argv))
                                for kind, r, argv in commands))
            except (OSError, ValueError) as exc:
                text = "(" + str(exc) + ")"
            self.preview_box.insert("1.0", text)
            return
        if self.current_task.get("workflow") == "handoff":
            # Show the exact gam commands the hand-off will run, in order.
            self.preview_box.delete("1.0", "end")
            try:
                plan = handoff_plan(self._collect_values())
            except ValueError as exc:
                self.preview_box.insert("1.0", "(" + str(exc) + ")")
                return
            lines = ["Workflow (click Run; you type HANDOFF to confirm):",
                     "  enable " + plan["old"] + " first if it is suspended "
                     "or archived" if plan["needs_active"]
                     or plan["after"] == HANDOFF_AFTER[0] else ""]
            lines += ["  gam " + " ".join(quote_if_needed(a) for a in argv)
                      for _label, argv in plan["steps"] + plan["after_steps"]]
            if plan["after"] == HANDOFF_AFTER[2]:
                lines.append("  then put " + plan["old"] + " back the way it was")
            self.preview_box.insert("1.0", "\n".join(l for l in lines if l))
            return
        if self.current_task.get("workflow") == "transferdrive":
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            if v.get("old", "").strip() and v.get("new", "").strip():
                folder = v.get("folder", "").strip()
                self.preview_box.insert("1.0",
                    "Workflow: check " + v["old"].strip() + "'s state -> enable "
                    "if suspended/archived -> transfer drive to " + v["new"].strip()
                    + (" (folder '" + folder + "')" if folder else "")
                    + " -> restore original state. Click Run.")
            else:
                self.preview_box.insert("1.0", "(Fill in old user and new user)")
            return
        if self.current_task.get("workflow") == "shareddrive":
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            if v.get("old", "").strip() and v.get("new", "").strip() \
                    and v.get("drivename", "").strip() and v.get("admin", "").strip():
                self.preview_box.insert("1.0",
                    "Workflow: unsuspend " + v["old"].strip() + " -> create Shared "
                    "Drive '" + v["drivename"].strip() + "' -> move their My Drive into "
                    "it -> make " + v["new"].strip() + " manager -> clean up -> "
                    "re-suspend. Click Run.")
            else:
                self.preview_box.insert("1.0",
                    "(Fill in old user, new user, Shared Drive name, and admin)")
            return
        if self.current_task.get("workflow") == "compromisedchecklist":
            self.preview_box.delete("1.0", "end")
            self.preview_box.insert("1.0", "(Click Run to show the checklist - "
                                    "nothing is sent to Google.)")
            return
        if self.current_task.get("workflow") == "compromised":
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            if not v.get("email", "").strip():
                self.preview_box.insert("1.0", "(Enter the compromised account)")
                return
            lines = ["%-8s gam %s%s" % (phase, " ".join(quote_if_needed(a) for a in argv),
                                        ("   -> " + name) if name else "")
                     for phase, _label, argv, name in self._compromised_plan(v)]
            self.preview_box.insert("1.0", "Runs these in order (you type CONTAIN "
                                    "first unless it only collects evidence):\n"
                                    + "\n".join(lines))
            return
        if self.current_task.get("workflow") == "targetedcleanup":
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            q = mail_query(v.get("from", ""), v.get("subject", ""),
                           v.get("msgid", ""), v.get("more", ""))
            if not q:
                self.preview_box.insert("1.0", "(Fill in the From address, "
                                        "Subject words or Message-ID)")
                return
            thr = v.get("threads", "").strip()
            tp = ("config num_threads " + thr + " ") if thr else ""
            st = v.get("scopetype", "all") or "all"
            sv = v.get("scopeval", "").strip()
            scope = "all users" if st == "all" else (st + " " + sv)
            mx = v.get("max", "5000").strip() or "5000"
            self.preview_box.insert("1.0",
                "This runs two gam commands (search first, then delete only the "
                "matches):\n\n"
                "1) FIND (read-only):\ngam " + tp
                + "redirect csv <folder>\\MatchedMessages.csv " + scope
                + " print messages query " + quote_if_needed(q)
                + " includespamtrash headers from,to,subject,message-id,date\n\n"
                "2) After you type DELETE (matched mailboxes only):\ngam " + tp
                + "csv <folder>\\DeleteTargets.csv gam user ~user delete "
                "messages query rfc822msgid:~~msgid~~ max_to_delete " + mx
                + " doit")
            return
        if self.current_task.get("workflow") == "removeextaccess":
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            ref = v.get("fileref", "").strip()
            if not ref:
                self.preview_box.insert("1.0", "(Enter a file name or ID)")
                return
            byid = v.get("findby") == "id"
            thr = v.get("threads", "").strip()
            tp = ("config num_threads " + thr + " ") if thr else ""
            st = v.get("scopetype", "user") or "user"
            sv = v.get("scopeval", "").strip()
            scope = "all users" if st == "all" else (st + " " + sv)
            finder = ("select id:" + ref if byid
                      else "query " + quote_if_needed("name = '" + ref + "'"))
            self.preview_box.insert("1.0",
                "This runs two gam commands (find who has it, then remove "
                "access):\n\n"
                "1) FIND (read-only):\ngam " + tp
                + "redirect csv <folder>\\WhoHasTheFile.csv " + scope
                + " print filelist " + finder
                + " showownedby others fields id,name,owners\n\n"
                "2) After you type DELETE (per matched user):\ngam " + tp
                + "csv <folder>\\RemoveTargets.csv gam user ~user delete "
                "drivefileacl id:~~fileid~~ ~user\n\n"
                "(view-only external shares cannot be removed this way - use "
                "the Admin Security Investigation Tool for those)")
            return
        if self.current_task.get("workflow") == "drivewipe":
            v = self._collect_values()
            self.preview_box.delete("1.0", "end")
            ref = v.get("fileref", "").strip()
            if not ref:
                self.preview_box.insert("1.0", "(Enter a file name or ID)")
                return
            byid = v.get("findby") == "id"
            thr = v.get("threads", "").strip()
            tp = ("config num_threads " + thr + " ") if thr else ""
            st = v.get("scopetype", "all") or "all"
            sv = v.get("scopeval", "").strip()
            scope = "all users" if st == "all" else (st + " " + sv)
            finder = ("select id:" + ref if byid
                      else "query " + quote_if_needed("name = '" + ref + "'"))
            self.preview_box.insert("1.0",
                "This runs two gam commands (find owned copies, then delete):"
                "\n\n1) FIND (read-only):\ngam " + tp
                + "redirect csv <folder>\\MatchedFiles.csv " + scope
                + " print filelist " + finder
                + " showownedby me fields id,name,mimetype,owners,trashed\n\n"
                "2) After you type DELETE (each owned copy, permanent):\ngam "
                + tp + "csv <folder>\\DeleteTargets.csv gam user ~owner delete "
                "drivefile id:~~fileid~~ purge")
            return
        # The incident workflow previews the actual gam commands it will run.
        if self.current_task.get("workflow"):
            v = self._collect_values()
            sender = v.get("from", "").strip()
            subject = v.get("subject", "").strip()
            self.preview_box.delete("1.0", "end")
            if not (sender and subject):
                self.preview_box.insert(
                    "1.0", "(Missing required value: from/subject)")
                return
            stype = v.get("scopetype", "all").strip() or "all"
            sval = v.get("scopeval", "").strip()
            thr = v.get("threads", "").strip()
            days = v.get("days", "30").strip() or "30"
            mx = v.get("max", "5000").strip() or "5000"
            scope_txt = "all users" if stype == "all" else (stype + " " + sval)
            tp = ("config num_threads " + thr + " ") if thr else ""
            query = incident_query(sender, subject)
            self.preview_box.insert("1.0",
                "This workflow runs these gam commands in order:\n\n"
                "1) FIND (read-only):\ngam " + tp
                + "redirect csv <Incident folder>\\MatchedMessages.csv "
                + scope_txt + " print messages query " + quote_if_needed(query)
                + " includespamtrash headers from,to,subject,message-id,date\n\n"
                "2) After you type DELETE (matched mailboxes only):\ngam " + tp
                + "csv <folder>\\DeleteTargets.csv gam user ~user delete "
                "messages query rfc822msgid:~~msgid~~ max_to_delete " + mx
                + " doit\n\n"
                "3) Optional Drive sweep (searches ONLY the matched mailboxes) "
                "+ Gmail/Drive audit reports for the last " + days + " days.")
            return
        # External tasks preview the script path, not a gam command.
        if self.current_task.get("external"):
            path = self._collect_values().get("path", "").strip()
            self.preview_box.delete("1.0", "end")
            self.preview_box.insert("1.0", path if path
                                    else "(Missing required value: path)")
            return
        display, argv, error = build_command(self.current_task,
                                             self._collect_values())
        self.preview_box.delete("1.0", "end")
        if error:
            self.generated_display = None
            self.generated_argv = None
            self.preview_box.insert("1.0", "(" + error + ")")
        else:
            # Remember the generated form of this command. If the user runs
            # it unedited we use this exact argv (no re-parsing); if they
            # edit the preview we fall back to win_split() on their text.
            self.generated_display = "gam " + display
            self.generated_argv = argv
            self.preview_box.insert("1.0", self.generated_display)

    def _copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.preview_box.get("1.0", "end").strip())

    # ---- execution ----------------------------------------------------------
    def _run(self):
        # 3.07: a blank password box on a task with random_key (Reset password,
        # Create user) gets a random password from GAMGUI: put in the box so the
        # command carries it, shown ONCE in its own window if the command was
        # started, then the box is emptied again (the next Run makes a new one).
        # The output pane and the session log mask it (redact_secrets).
        key, secret = self._fill_random_password()
        before = getattr(self, "_launches", 0)
        try:
            self._run_task()
        finally:
            if secret:
                for k, var in self.field_vars:
                    if k == key and var.get() == secret:
                        var.set("")
                self._preview()
        if secret and getattr(self, "_launches", 0) > before:
            self._show_secret("New password for %s - shown only now, it is not saved "
                              "anywhere. Check the output that the command worked."
                              % (self._collect_values().get("email") or "the user"), secret)

    def _fill_random_password(self):
        # (key, password) when a random password was put in the box, else ("", "").
        task = self.current_task
        key = task.get("random_key", "") if task else ""
        if not key or task.get("workflow"):
            return "", ""
        for k, var in self.field_vars:
            if k == key and not var.get().strip():
                secret = random_password()
                var.set(secret)
                self._preview()
                return key, secret
        return "", ""

    def _show_secret(self, title, secret):
        # A small window with the password in a read-only box and a Copy
        # button. NOT the output pane: that is written to the session log.
        win = tk.Toplevel(self)
        win.title(APP_NAME + " - New password")
        win.transient(self)
        ttk.Label(win, text=title, padding=8, wraplength=460).pack(anchor="w")
        box = ttk.Entry(win, width=40, font=("Consolas", 12))
        box.insert(0, secret)
        box.configure(state="readonly")
        box.pack(padx=8, fill="x")
        row = ttk.Frame(win, padding=8)
        row.pack(fill="x")

        def copy():
            self.clipboard_clear()
            self.clipboard_append(secret)
        ttk.Button(row, text="Copy", command=copy).pack(side="left")
        ttk.Button(row, text="Close", command=win.destroy).pack(side="right")
        self._secret_window = win              # the tests reach the window through this

    def _run_task(self):
        if self.running_proc is not None:
            messagebox.showinfo(APP_NAME, "A command is already running.")
            return
        # External tasks (interactive scripts) open their own console
        # window and do not go through gam at all.
        if self.current_task and self.current_task.get("external"):
            self._remember_recent()
            self._run_external()
            return
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > Locate gam...")
            return
        # Interactive tasks (oauth create/update) need a browser and GAM's
        # scope menu, so they launch in their own console window.
        if self.current_task and self.current_task.get("interactive"):
            self._remember_recent()
            self._run_interactive()
            return
        # Workflows run their own multi-step code paths.
        if self.current_task and self.current_task.get("workflow"):
            self._remember_recent()
            wf = self.current_task.get("workflow")
            if wf == "shareddrive":
                self._run_move_to_shareddrive()
            elif wf == "transferdrive":
                self._run_transfer_drive()
            elif wf == "handoff":
                self._run_handoff()
            elif wf == "newadmin":
                self._open_admin_setup()
            elif wf == "unshare":
                self._run_unshare()
            elif wf == "reshare":
                self._run_reshare()
            elif wf == "archivecourses":
                self._run_archive_courses()
            elif wf == "bulklicense_csv":
                self._run_bulk_license_csv()
            elif wf == "bulklicense_sheet":
                self._run_bulk_license_sheet()
            elif wf == "targetedcleanup":
                self._run_targeted_cleanup()
            elif wf == "drivewipe":
                self._run_drive_wipe()
            elif wf == "removeextaccess":
                self._run_remove_ext_access()
            elif wf == "sdscan":
                self._run_sd_scan()
            elif wf in ("findsharing", "sdeach", "sdwriters", "sdroles", "sdexpand",
                        "fileroles", "groupcompare", "oucounts", "filterforwards",
                        "mailfroms", "dupfiles", "drivedaily", "driveaccess",
                        "browserexts", "lastgroupmail", "eventattendees",
                        "oldcontacts", "vacationhtml", "sheetprotect", "csvtools",
                        "sdempty", "iptrace", "linkclicks", "lockmany",
                        "foreignsignins", "pirstart", "pircheck", "pirclose",
                        "pirlist", "matterstart", "mattercheck", "matterclose",
                        "adminreview", "secreview", "contactclean",
                        "rmcontacts", "mailcopy"):
                # 2.87: Ross's sharing / Shared Drive scripts, done by GAM.
                self._run_shared_workflow(wf)
            elif wf == "retire":
                self._run_retire()
            elif wf == "dlpedit":
                self._open_dlp_editor()
            elif wf == "classof":
                self._open_classof()
            elif wf == "gradeou":
                self._open_gradeou()
            elif wf == "compromised":
                self._run_compromised()
            elif wf == "compromisedchecklist":
                self._show_compromised_checklist()
            else:
                self._run_incident_workflow()
            return
        # The mailbox takeover audit runs its own read-only sequence.
        if self.current_task and self.current_task.get("audit"):
            self._remember_recent()
            self._run_mailbox_audit()
            return
        # Rebuild from the form when a form task is active and the preview
        # still shows an error placeholder.
        command_text = self.preview_box.get("1.0", "end").strip()
        if command_text.startswith("("):
            self._preview()
            command_text = self.preview_box.get("1.0", "end").strip()
        if not command_text or command_text.startswith("("):
            messagebox.showerror(APP_NAME, "Fill in the required fields first.")
            return

        # Decide the argument list. Unedited form output uses the exact
        # argv built from the form. Edited previews and Custom commands
        # are split with Windows rules (win_split). Either way gam runs
        # WITHOUT a shell, so & | > < ^ in values are plain text.
        if command_text == getattr(self, "generated_display", None):
            argv = list(self.generated_argv)
        else:
            stripped = command_text
            if stripped.lower().startswith("gam "):
                stripped = stripped[4:]
            argv = win_split(stripped)
        if not argv:
            messagebox.showerror(APP_NAME, "Nothing to run.")
            return

        # Too old a GAM for an option in this command? Ask first (2.70).
        if not self._gam_new_enough([argv]):
            return

        # 2.70: a command GAMGUI did not build itself - "Run ANY GAM
        # command", or a task's command edited by hand - is read to see what
        # it does, and ANYTHING destructive (or a batch file GAMGUI cannot
        # see into) gets an "Are you sure" first (Gabe's rule). A task
        # marked destructive gets its own confirmation just below instead.
        typed = (self.current_task is None
                 or command_text != getattr(self, "generated_display", None))
        kind_line = ""
        # 2.81: form-built commands are read too. A choice in a dropdown can
        # make a plain-looking task destructive - 'Suspend / unsuspend user'
        # set to Suspend builds 'suspended on', and it ran without asking.
        kind, words = classify_command(argv)
        if typed:
            kind_line = command_kind_text(kind, words)
        if typed or kind == "destructive":
            task_confirms = bool(self.current_task and self.current_task["destructive"])
            if kind in ("destructive", "unknown") and not task_confirms:
                kind_line = kind_line or command_kind_text(kind, words)
                bug = known_gam_bug(argv, getattr(self, "_gam_version", ""))
                if not messagebox.askyesno(
                        APP_NAME + " - ARE YOU SURE?",
                        "This command " + kind_line + ":\n\n" + command_text
                        + ("\n\n" + bug if bug else "")
                        + "\n\nAre you sure you want to run it?"):
                    return

        # 3.08: a command that would act on far more than it looks like asks
        # too, even when it is only a "change" (e.g. update events with no
        # selection). Destructive ones show the warning in their own question.
        bug = known_gam_bug(argv, getattr(self, "_gam_version", ""))
        destructive_task = bool(self.current_task and self.current_task["destructive"])
        asked = (typed or kind == "destructive") and kind in ("destructive", "unknown")
        if bug and not destructive_task and not asked:
            if not messagebox.askyesno(
                    APP_NAME + " - ARE YOU SURE?",
                    command_text + "\n\n" + bug + "\n\nAre you sure you want to run it?"):
                return

        # Extra confirmation for destructive tasks - shows the exact command.
        if self.current_task and self.current_task["destructive"]:
            ok = messagebox.askyesno(
                APP_NAME + " - CONFIRM DESTRUCTIVE ACTION",
                "This action deletes data or changes device state:\n\n"
                + command_text + ("\n\n" + bug if bug else "") + "\n\nAre you sure?")
            if not ok:
                return

        # 3.02: Delete user / Suspend user with 'Also remove them from
        # everyone's contacts' = Yes - the command, then the removal.
        followup = contacts_followup(self.current_task, self._collect_values()) \
            if self.current_task else ""
        if followup and not messagebox.askyesno(
                APP_NAME + " - ALSO REMOVE FROM CONTACTS",
                "After this command:\n\n" + command_text + "\n\n" + followup
                + " (and its aliases) will be taken out of EVERY user's contacts: "
                "their Other contacts entries deleted, the address removed from saved "
                "contacts. A whole domain takes a few minutes. GAM has no undo.\n\n"
                "Continue?"):
            return
        self._remember_recent()             # confirmed and about to run
        if kind_line:
            self._append_output("\n[What this command does: " + kind_line + "]")
        if followup:
            self._run_contacts_followup(argv, command_text, followup)
            return
        self._launch_gam(argv, command_text)

    def _run_contacts_followup(self, argv, command_text, email):
        # 3.02: the rmcontacts workflow with the task's own command first
        # (gam_workflows.run_rm_contacts runs it, then the removal only when
        # it worked). Asked above, so no REMOVE to type.
        try:
            plan = gam_workflows.prepare("rmcontacts", {"emails": email, "aliases": "yes",
                                                        "usertype": "all"},
                                         LOG_DIR, RECORDS_DIR)
        except ValueError as exc:
            messagebox.showerror(APP_NAME, str(exc))
            return
        plan["first"] = {"argv": list(argv), "label": command_text}
        self._log("RUN [" + (self.domain_section or "default") + "]: " + command_text
                  + "  (then remove " + email + " from everyone's contacts)")
        self._start_shared_run("rmcontacts", plan)

    def _show_syntax(self):
        # Shows the GamCommands.txt blocks for the open task (2.70), with a
        # Find box that searches the whole file for any word. The file sits
        # next to the gam program in every GAM7 install.
        path = os.path.join(os.path.dirname(self.gam_path or ""), "GamCommands.txt")
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                parsed = parse_gam_commands(handle.read())
        except OSError:
            messagebox.showinfo(
                APP_NAME, "GamCommands.txt was not found next to gam:\n" + path
                + "\n\nIt comes with every GAM7 install. The same file is "
                "online at https://github.com/GAM-team/GAM/blob/main/src/"
                "GamCommands.txt (it may be newer than your GAM).")
            return
        task = self.current_task
        blocks = syntax_blocks(task, parsed) if task else []
        dlg, body = self._picker_window(self, "GAM syntax", "900x560")
        version = getattr(self, "_gam_version", "")
        ttk.Label(body, wraplength=860, justify="left", text=(
            "From " + path + (" (GAM " + version + ")" if version else "")
            + ". <...> = a value you supply, [...] = optional, a|b = pick one. "
            "Type in Find to search every GAM command.")).pack(fill="x")
        row = ttk.Frame(body)
        row.pack(fill="x", pady=(6, 4))
        ttk.Label(row, text="Find:").pack(side="left")
        find_var = tk.StringVar()
        entry = ttk.Entry(row, textvariable=find_var)
        entry.pack(side="left", fill="x", expand=True, padx=(4, 0))
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        box = scrolledtext.ScrolledText(body, wrap="none", font=("Courier New", 9))
        box.configure(bg=palette["entry_bg"], fg=palette["fg"],
                      insertbackground=palette["fg"])
        box.pack(fill="both", expand=True)
        status = ttk.Label(body, text="")
        status.pack(fill="x", pady=(4, 0))

        def show(text_blocks, note):
            box.configure(state="normal")
            box.delete("1.0", "end")
            box.insert("1.0", "\n\n".join(text_blocks) if text_blocks else
                       "(nothing found - try one word, e.g. 'vacation' or "
                       "'drivefile')")
            box.configure(state="disabled")
            status.config(text=note)

        def find(*_args):
            words = find_var.get().strip().lower().split()
            if not words:
                name = task["name"] if task else "(no task open)"
                show(blocks, "Syntax for: " + name + " - %d block%s."
                     % (len(blocks), "" if len(blocks) == 1 else "s"))
                return
            hits = [b for _w, b in parsed
                    if all(w in b.lower() for w in words)]
            show(hits[:40], "%d command%s contain '%s'%s." % (
                len(hits), "" if len(hits) == 1 else "s", " ".join(words),
                " - showing the first 40" if len(hits) > 40 else ""))
        find_var.trace_add("write", find)
        ttk.Button(body, text="Close", command=dlg.destroy).pack(anchor="e", pady=(6, 0))
        find()
        entry.focus_set()

    def _gam_new_enough(self, argv_list):
        # 2.70: True when the installed GAM has every option these commands
        # use (see gam_catalog.GAM_VERSION_NEEDS). When it is older, ask -
        # GAM would most likely stop with "Invalid argument". Unknown
        # version (not read yet, or an unusual build): never block.
        have = version_tuple(getattr(self, "_gam_version", ""))
        if not have:
            return True
        need, word = "", ""
        for argv in argv_list:
            n, w = gam_version_needed(argv)
            if version_tuple(n) > version_tuple(need):
                need, word = n, w
        if not need or have >= version_tuple(need):
            return True
        # 2.88: offer GAMGUI's own 'Update GAM' (the way GAM was installed).
        answer = messagebox.askyesnocancel(
            APP_NAME + " - GAM update needed",
            "This uses '" + word + "', which needs GAM " + need + " or newer. "
            "This computer has GAM " + self._gam_version + ", so GAM will "
            "probably stop with 'Invalid argument'.\n\n"
            "Yes - update GAM now (the task does not run yet)\n"
            "No - run it anyway\n"
            "Cancel - do nothing")
        if answer:
            self._check_gam_update(auto=False)
            return False
        return answer is False

    def _dry_run(self):
        # "Preview (dry run)" button: runs the open task in GAM's own preview
        # mode so it reports what WOULD change and changes nothing. Only
        # tasks checked against GAM's source offer it (gam_catalog.
        # supports_dry_run): commands with a 'preview' option get it, and
        # commands that need 'doit' to act run without 'doit'. No destructive
        # confirmation, because nothing is changed.
        # Run is disabled while anything runs (a workflow between two steps
        # included), so its state is the most reliable "busy" signal.
        if (self.running_proc is not None
                or str(self.run_button.cget("state")) == "disabled"):
            messagebox.showinfo(APP_NAME, "A command is already running.")
            return
        if not supports_dry_run(self.current_task):
            messagebox.showinfo(APP_NAME, "This task has no dry run.")
            return
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > Locate gam...")
            return
        # Always built by GAMGUI, never from an edited command box: an edit
        # could add 'doit' back or remove 'preview', and the whole point is a
        # run that is guaranteed to change nothing.
        generated = getattr(self, "generated_display", None)
        bulk = getattr(self, "_bulk_dry", None)
        if bulk and generated and bulk["for"] == generated:
            # The current command is a "Run for each CSV row" loop: preview
            # every row with its dry-run twin (built with the bulk command).
            argv, command_text = list(bulk["argv"]), bulk["display"]
            source = "the CSV mapping"
            if self._collect_values().get("todrive", "").strip():
                self._append_output("\n[Dry run results go to the screen, "
                                    "not to the Sheet or CSV file you "
                                    "chose.]\n")
        else:
            display, argv, error = build_command(self.current_task,
                                                 self._collect_values(),
                                                 dry_run=True)
            if error:
                messagebox.showerror(APP_NAME, error)
                return
            command_text = "gam " + display
            source = "the form fields"
        edited = self.preview_box.get("1.0", "end").strip()
        if edited and edited != generated:
            self._append_output("\n[Dry run uses " + source + ", not your "
                                "edits to the command box.]\n")
        if not self._gam_new_enough([argv]):
            return
        self._launch_gam(argv, command_text, label="DRY RUN")

    def _launch_gam(self, argv, command_text, label="RUN"):
        # 3.07: counted, so _run knows the command was really started.
        self._launches = getattr(self, "_launches", 0) + 1
        # Starts one gam command (argument list, no shell) in a background
        # thread and streams its output into the output pane. Shared by Run
        # and Preview (dry run); label says which in the log and output.
        self._log(label + " [" + (self.domain_section or "default") + "]: " + command_text)
        self._log("ARGV: " + repr(argv))
        # Backup codes are second factors: show them, but keep them out of
        # the log file on disk. Cleared when this command finishes.
        self._secret_output = output_is_secret(argv)
        if self._secret_output:
            self._log("OUTPUT NOT LOGGED: this command prints 2-Step "
                      "Verification backup codes.")
        prefix = "\n> " if label == "RUN" else "\n> [" + label + " - changes nothing] "
        self._append_output(prefix + command_text + "\n")
        self.run_button.config(state="disabled")

        def worker():
            # Runs in a background thread so the window stays responsive.
            try:
                # On macOS/Linux, start_new_session puts the shell AND gam
                # into their own process group so Stop can kill both at
                # once. Windows uses taskkill /T instead (see _stop).
                popen_kwargs = {}
                if os.name != "nt":
                    popen_kwargs["start_new_session"] = True
                # 3.20: Chromebooks changed by serial number - whole serial
                # numbers only (see gam_catalog.serial_check_argv).
                run_argv = self._checked_serials(argv, popen_kwargs) if label == "RUN" else argv
                if run_argv is None:
                    return
                # No shell: gam is the direct child and every argv element
                # reaches it exactly as typed. This is what makes & and
                # quotes inside subjects/queries safe.
                proc = subprocess.Popen(
                    [self.gam_path] + self._domain_prefix() + run_argv,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, # merge errors into one stream
                    text=True, encoding="utf-8", errors="replace",
                    creationflags=NO_WINDOW, **popen_kwargs)
                self.running_proc = proc
                # The last 200 lines are kept to explain a failure (2.70);
                # a big 'print' can be thousands of lines.
                recent = collections.deque(maxlen=200)
                watch = RunWatch()               # 3.20: failures the exit code hides
                for line in proc.stdout:
                    self.output_queue.put(line)
                    recent.append(line)
                    watch.add(line)
                proc.wait()
                self.output_queue.put("\n[exit code " + str(proc.returncode) + "]\n")
                # A dry run often ends with a non-zero code that is NOT an
                # error (e.g. 60 = nothing matched); say what it means.
                expected = label == "DRY RUN" and proc.returncode in (0, 30, 51, 60)
                if label == "DRY RUN":
                    self.output_queue.put(dry_run_note(proc.returncode) + "\n")
                # A failure gets one plain-English hint when GAM's message is
                # a common one (see gam_catalog.GAM_ERROR_HELP).
                hidden = watch.hides(proc.returncode)
                if hidden or (proc.returncode not in (0, None) and not expected):
                    hint = failure_note(proc.returncode, "".join(recent), watch)
                    if hint:
                        self.output_queue.put(hint + "\n")
                    # 2.97: a sign-in / project problem -> offer Set up GAM.
                    if gam_setup.setup_can_fix("".join(recent)):
                        self.output_queue.put(self._offer_gam_setup)
                self._log("EXIT: " + str(proc.returncode)
                          + (" - %d line(s) report a problem" % watch.problems if hidden else ""))
            except Exception as exc:
                self.output_queue.put("ERROR: " + str(exc) + "\n")
                self._log("ERROR: " + str(exc))
            finally:
                self.running_proc = None
                self.output_queue.put(None)   # sentinel: re-enable Run button

        threading.Thread(target=worker, daemon=True).start()

    def _checked_serials(self, argv, popen_kwargs):
        # 3.20: runs on _launch_gam's worker thread. Returns the command to run:
        # as it is when it names no serial numbers or changes nothing, else for
        # the device IDs the read-only look-up found. None = do not run it (a
        # serial number also matches other Chromebooks, or the look-up failed).
        # Stop ends the look-up like any command, and then nothing is run.
        check = serial_check_argv(argv)
        if not check:
            return argv
        self.output_queue.put("[" + SERIAL_CHECK_NOTE + "]\n")
        proc = subprocess.Popen(
            [self.gam_path] + self._domain_prefix() + check, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
            creationflags=NO_WINDOW, **popen_kwargs)
        self.running_proc = proc
        output = proc.stdout.read()
        proc.wait()
        ok, text = serial_check_result(output, proc.returncode, argv)
        if proc.returncode != 0:
            hint = explain_gam_error(output)
            self.output_queue.put(output[-3000:] + "\n" + (
                "[What this usually means: " + hint + "]\n" if hint else ""))
            if gam_setup.setup_can_fix(output):
                self.output_queue.put(self._offer_gam_setup)
        self.output_queue.put("[" + text + "]\n")
        self._log("SERIAL CHECK: " + ("OK" if ok else "NOT RUN"))
        if not ok:
            return None
        run_argv = serial_checked_argv(argv, output)
        self._log("ARGV after the check: " + repr(run_argv))
        return run_argv

    def _workflow_run_line(self, prefix, argv):
        # 2.90: the log line for one workflow command. During a private
        # workflow (Public Information Requests - gam_workflows.
        # PRIVATE_WORKFLOWS) only the command's two words are logged, never
        # its arguments (requestor, search words, the people searched).
        if getattr(self, "_private_log", False):
            return (prefix + "gam " + gam_workflows.private_argv_label(argv)
                    + " (details not logged - private)")
        return prefix + repr(argv)

    def _stream_gam(self, argv, label, collect=None):
        # Runs one gam command (argument list, no shell) from a WORKER
        # thread, streaming its output into the UI queue. Returns the exit
        # code, or -1 if the workflow was canceled. Used by the incident
        # workflow; the Stop button kills whichever step is running.
        # collect: optional list that also receives every output line, so a
        # workflow can show live progress AND count results afterwards.
        if self.workflow_cancel:
            return -1
        self.output_queue.put("\n> gam " + " ".join(
            quote_if_needed(a) for a in argv) + "\n")
        self._log(self._workflow_run_line("WORKFLOW RUN: ", argv))
        proc = subprocess.Popen([self.gam_path] + self._domain_prefix() + argv,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace",
                                creationflags=NO_WINDOW)
        self.running_proc = proc
        for line in proc.stdout:
            self.output_queue.put(line)
            if collect is not None:
                collect.append(line)
        proc.wait()
        self.running_proc = None
        self._log("WORKFLOW EXIT: " + str(proc.returncode))
        if self.workflow_cancel:
            return -1
        return proc.returncode

    def _capture_gam(self, argv, timeout=None):
        # Like _stream_gam but returns (returncode, full_output_text) so a
        # workflow can parse the result - e.g. read the new Shared Drive id
        # out of the "create teamdrive" output.
        # timeout (2.83): seconds before the command is stopped (its whole
        # process tree, like the Stop button) - for reports that can run for
        # a very long time on a busy account. Returns (-2, output + a note).
        if self.workflow_cancel:
            return -1, ""
        # The echo on screen masks any password too (a new admin's password
        # is shown once in its own window instead - see _show_signin).
        self.output_queue.put("\n> gam " + redact_secrets(" ".join(
            quote_if_needed(a) for a in argv)) + "\n")
        self._log(self._workflow_run_line("WORKFLOW RUN(capture): ", argv))
        proc = subprocess.Popen([self.gam_path] + self._domain_prefix() + argv, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace",
                                creationflags=NO_WINDOW)
        self.running_proc = proc
        timed_out = []
        timer = None
        if timeout:
            def stop_it():
                timed_out.append(True)
                try:
                    if os.name == "nt":
                        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                                       capture_output=True, creationflags=NO_WINDOW)
                    else:
                        proc.kill()
                except Exception:
                    pass
            timer = threading.Timer(timeout, stop_it)
            timer.daemon = True
            timer.start()
        out = proc.stdout.read()
        proc.wait()
        if timer:
            timer.cancel()
        self.running_proc = None
        if timed_out:
            out += ("\n[stopped after %d minutes - too much data for this run; "
                    "run it on its own from Reports if you need it]\n" % (timeout // 60))
            self.output_queue.put(out)
            return -2, out
        self.output_queue.put(out)
        return proc.returncode, out

    def _user_state(self, user):
        # Reads a user's suspended/archived state (GAM cannot transfer Drive
        # files out of a suspended or archived account). Returns
        # (suspended, archived) as booleans, or None if the lookup failed.
        # 2.84: shared with the browser version (gam_workflows.user_state).
        return gam_workflows.user_state(_DesktopIO(self), user)

    def _restore_state(self, user, changed_suspend, changed_archive):
        # Puts the account back exactly as it was. Runs even if the user hit
        # Stop, so we never leave an account enabled that started disabled.
        # 2.84: shared with the browser version (gam_workflows.restore_state).
        return gam_workflows.restore_state(_DesktopIO(self), user, changed_suspend,
                                           changed_archive)

    def _run_transfer_drive(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("transferdrive")

    def _run_unshare(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("unshare")

    # ---- 2.76: outside sharing on Shared Drives (read-only scan) -----------
    @staticmethod
    def _read_csv_rows(path):
        # A CSV GAM wrote, as a list of dicts; a missing file (GAM found
        # nothing to write) is an empty list.
        try:
            with open(path, encoding="utf-8-sig", newline="") as handle:
                return list(csv.DictReader(handle))
        except FileNotFoundError:
            return []

    def _run_sd_scan(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("sdscan")

    # ---- 2.76: retire Chromebooks (powerwash, then deprovision) -----------
    def _run_retire(self):
        # 2.85: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("retire")

    # ---- 2.76: small helpers for the two new windows -----------------------
    def _tool_window(self, attr, title, size, minsize):
        # A resizable, themed window that stays on top of the main one. Only
        # one of each kind is open at a time (attr remembers it).
        existing = getattr(self, attr, None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return None
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        dlg = tk.Toplevel(self)
        setattr(self, attr, dlg)
        dlg.title(APP_NAME + " - " + title)
        dlg.configure(bg=palette["bg"])
        dlg.transient(self)
        dlg.geometry(size)
        dlg.minsize(*minsize)
        return dlg

    def _themed_text(self, parent, height):
        # A Text box in the current theme, with a vertical scroll bar.
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        frame = ttk.Frame(parent)
        box = tk.Text(frame, height=height, wrap="none", undo=True,
                      bg=palette["entry_bg"], fg=palette["fg"],
                      insertbackground=palette["fg"],
                      selectbackground=palette["select_bg"],
                      selectforeground=palette["select_fg"])
        bar = ttk.Scrollbar(frame, orient="vertical", command=box.yview)
        box.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        box.pack(side="left", fill="both", expand=True)
        return frame, box

    def _gam_read(self, argv, callback, timeout=1800):
        # Runs one READ-ONLY gam command in a background thread and hands
        # (returncode, stdout, stderr) to callback on the UI thread.
        full = [self.gam_path] + self._domain_prefix() + argv
        self._log("READ (read-only): " + repr(full[1:]))

        def worker():
            try:
                done = subprocess.run(full, capture_output=True, text=True,
                                      encoding="utf-8", errors="replace",
                                      timeout=timeout, creationflags=NO_WINDOW)
                result = (done.returncode, done.stdout or "", done.stderr or "")
            except Exception as exc:
                result = (-1, "", str(exc))
            self.output_queue.put(lambda: callback(*result))
        threading.Thread(target=worker, daemon=True).start()

    # ---- 2.76: edit a DLP detector's URL / word list ------------------------
    def _open_dlp_editor(self):
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > "
                                 "Locate gam...")
            return
        dlg = self._tool_window("_dlp_dlg", "Edit a DLP detector list",
                                "760x620", (560, 420))
        if dlg is None:
            return
        body = ttk.Frame(dlg, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, wraplength=720, justify="left", text=(
            "Pick a detector, change its list (one entry per line), then "
            "click Save. You see what is added and removed first, and the "
            "old version is saved to the Records folder.")).pack(anchor="w")
        row = ttk.Frame(body)
        row.pack(fill="x", pady=(8, 4))
        ttk.Label(row, text="Detector:").pack(side="left")
        pick = ttk.Combobox(row, state="readonly", width=60)
        pick.pack(side="left", padx=6, fill="x", expand=True)
        reload_btn = ttk.Button(row, text="Reload")
        reload_btn.pack(side="left")
        status = ttk.Label(body, text="Loading the detectors...")
        status.pack(anchor="w", pady=(2, 4))
        frame, box = self._themed_text(body, 18)
        frame.pack(fill="both", expand=True)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        save_btn = ttk.Button(buttons, text="Save...")
        save_btn.pack(side="left")
        ttk.Button(buttons, text="Close", command=dlg.destroy).pack(side="right")
        state = {"policies": [], "current": None}

        def show(_event=None):
            index = pick.current()
            box.delete("1.0", "end")
            if index < 0:
                return
            policy = state["policies"][index]
            state["current"] = policy
            word, items = detector_items(policy)
            box.insert("1.0", "\n".join(items))
            status.config(text="%d %ss. One per line; blank lines and "
                          "repeats are ignored." % (len(items), word))

        def loaded(rc, out, err):
            if not dlg.winfo_exists():
                return
            reload_btn.config(state="normal")
            if rc != 0:
                status.config(text="Could not read the detectors.")
                hint = explain_gam_error(out + err)
                messagebox.showerror(APP_NAME, (err or out).strip()[-600:]
                                     + ("\n\n" + hint if hint else ""), parent=dlg)
                return
            found = []
            for line in out.splitlines():
                line = line.strip()
                if not line.startswith("{"):
                    continue
                try:
                    policy = json.loads(line)
                    detector_items(policy)
                except (ValueError, KeyError, TypeError):
                    continue                      # not a URL / word list
                found.append(policy)
            state["policies"] = found
            pick["values"] = [
                "%s  (%s)" % ((p.get("setting", {}).get("value", {})
                               .get("displayName") or p.get("name", "")),
                              detector_items(p)[0] + " list")
                for p in found]
            if found:
                pick.current(0)
                show()
            else:
                box.delete("1.0", "end")
                status.config(text="No URL list or word list detectors were "
                              "found. Create one in the Admin console first.")

        def load():
            reload_btn.config(state="disabled")
            status.config(text="Loading the detectors...")
            # 'show policies' prints one JSON line per policy with formatjson
            # (GAM 7.48.16 _showPolicy); nowarnings keeps GAM's own
            # 'warnings' out of the JSON that is sent back on Save.
            self._gam_read(["show", "policies", "filter",
                            "setting.type.matches('settings/detector.*')",
                            "nowarnings", "formatjson"], loaded, timeout=600)

        def save():
            policy = state["current"]
            if policy is None:
                return
            word, old = detector_items(policy)
            try:
                new = detector_lines(box.get("1.0", "end"), word)
            except ValueError as exc:
                messagebox.showerror(APP_NAME, str(exc), parent=dlg)
                return
            added, removed = detector_diff(old, new)
            if not added and not removed:
                messagebox.showinfo(APP_NAME, "Nothing changed.", parent=dlg)
                return

            def some(items):
                text = "\n".join("    " + i for i in items[:25])
                return text + ("\n    ... and %d more" % (len(items) - 25)
                               if len(items) > 25 else "")
            name = (policy.get("setting", {}).get("value", {}).get("displayName")
                    or policy.get("name", ""))
            question = ("Change the detector '%s'?\n\nAdd %d:\n%s\n\nRemove %d:"
                        "\n%s\n\nThe old version is saved to the Records "
                        "folder first." % (name, len(added), some(added),
                                           len(removed), some(removed)))
            if not messagebox.askyesno(APP_NAME + " - CONFIRM", question,
                                       parent=dlg):
                return
            stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
            safe = re.sub(r"[^A-Za-z0-9_-]+", "_", name)[:40] or "detector"
            try:
                os.makedirs(RECORDS_DIR, exist_ok=True)
                before = os.path.join(RECORDS_DIR, "DLP-%s-before-%s.json"
                                      % (safe, stamp))
                after = os.path.join(RECORDS_DIR, "DLP-%s-new-%s.json"
                                     % (safe, stamp))
                with open(before, "w", encoding="utf-8") as handle:
                    json.dump(policy, handle, indent=2)
                with open(after, "w", encoding="utf-8") as handle:
                    json.dump(detector_with_items(policy, new), handle, indent=2)
            except OSError as exc:
                messagebox.showerror(APP_NAME, "Could not save the files in "
                                     "Records:\n" + str(exc), parent=dlg)
                return
            save_btn.config(state="disabled")
            self.workflow_cancel = False
            self.run_button.config(state="disabled")

            def worker():
                try:
                    self.output_queue.put("\n===== EDIT DLP DETECTOR: " + name
                                          + " =====\nOld version: " + before
                                          + "\n")
                    rc = self._stream_gam(["update", "policy", "json", "file",
                                           after], "dlpedit")
                    if rc == 0:
                        self.output_queue.put(
                            "\nSaved (%d added, %d removed). To undo: Access & "
                            "Identity > Create or update a Cloud Identity "
                            "policy from JSON > Update, with the old version "
                            "file above.\n" % (len(added), len(removed)))
                        self.output_queue.put(lambda: dlg.winfo_exists() and load())
                    elif rc != -1:
                        self.output_queue.put("\nThe detector was NOT changed "
                                              "(exit %s) - see above.\n" % rc)
                except Exception as exc:
                    self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                finally:
                    self.running_proc = None
                    self.output_queue.put(lambda: dlg.winfo_exists()
                                          and save_btn.config(state="normal"))
                    self.output_queue.put(None)
            threading.Thread(target=worker, daemon=True).start()

        pick.bind("<<ComboboxSelected>>", show)
        reload_btn.config(command=load)
        save_btn.config(command=save)
        load()

    # ---- 2.76: Chromebook "Class of" OU rollover ---------------------------
    def _open_classof(self):
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > "
                                 "Locate gam...")
            return
        dlg = self._tool_window("_classof_dlg", "Chromebook 'Class of' OU rollover",
                                "1000x860", (820, 640))
        if dlg is None:
            return
        last = self.__dict__.setdefault("_classof_last", {})
        # The year the OUs are set up for is remembered per Section once a
        # rollover finishes (see classof_default_years for why).
        year_key = "classof_year_" + re.sub(r"[^A-Za-z0-9_]", "_",
                                            self.domain_section or "default")
        try:
            saved_year = int(self.config_parser.get("gamgui", year_key,
                                                    fallback="0")) or None
        except ValueError:
            saved_year = None
        cur_year, tgt_year = classof_default_years(saved_year)
        now_year = school_year_now()
        years = sorted(set([now_year + d for d in range(-3, 3)]
                           + [cur_year, tgt_year]))
        labels = [school_year_label(y) for y in years]

        body = ttk.Frame(dlg, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, wraplength=960, justify="left", text=(
            "Finds the Chromebook OUs named after a graduating class (e.g. "
            "'Class of 27' or 'Class of 2027'), works out which OU holds which "
            "grade, and plans the yearly move: each class goes to the OU for "
            "its new grade, the new incoming class is created (with the same "
            "extras, e.g. Bluetooth), and graduated classes are left alone or "
            "moved where you say. Nothing changes until you click Run and type "
            "ROLLOVER. Safe to run again - it only does what is left.")
                  ).pack(anchor="w")

        top = ttk.Frame(body)
        top.pack(fill="x", pady=(8, 4))
        ttk.Label(top, text="Look under OU:").grid(row=0, column=0, sticky="w")
        root_var = tk.StringVar(value=last.get("root", "/"))
        ttk.Entry(top, textvariable=root_var, width=40).grid(row=0, column=1,
                                                              sticky="w", padx=4)
        ttk.Label(top, text="The OUs are set up now for:").grid(row=1, column=0,
                                                                sticky="w")
        cur_pick = ttk.Combobox(top, state="readonly", values=labels, width=12)
        cur_pick.current(years.index(cur_year))
        cur_pick.grid(row=1, column=1, sticky="w", padx=4)
        ttk.Label(top, text="Prepare them for:").grid(row=2, column=0, sticky="w")
        tgt_pick = ttk.Combobox(top, state="readonly", values=labels, width=12)
        tgt_pick.current(years.index(tgt_year))
        tgt_pick.grid(row=2, column=1, sticky="w", padx=4)
        count_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top, text="Count the Chromebooks in each OU (slower)",
                        variable=count_var).grid(row=0, column=2, sticky="w",
                                                 padx=12)
        find_btn = ttk.Button(top, text="Find class OUs")
        find_btn.grid(row=1, column=2, sticky="w", padx=12)
        status = ttk.Label(body, text="Click 'Find class OUs' to start.")
        status.pack(anchor="w", pady=(4, 2))

        pat_row = ttk.Frame(body)
        pat_row.pack(fill="x")
        ttk.Label(pat_row, text="Naming pattern:").pack(side="left")
        pat_pick = ttk.Combobox(pat_row, state="readonly", width=60)
        pat_pick.pack(side="left", padx=4)
        extras = ttk.Label(pat_row, text="")
        extras.pack(side="left", padx=8)

        ttk.Label(body, text="OUs that hold class OUs. The one with the most "
                  "Chromebooks wins a grade; double-click an OU to switch "
                  "'Keeps its own classes' (e.g. an alternative campus):"
                  ).pack(anchor="w", pady=(8, 0))
        cols = ("grades", "classes", "devices", "own")
        tree = ttk.Treeview(body, columns=cols, height=8)
        tree.heading("#0", text="OU")
        tree.heading("grades", text="Grades now")
        tree.heading("classes", text="Class OUs")
        tree.heading("devices", text="Chromebooks")
        tree.heading("own", text="Keeps its own classes")
        tree.column("#0", width=520)
        for col, width in zip(cols, (110, 80, 90, 140)):
            tree.column(col, width=width, anchor="center")
        tree.pack(fill="x")

        grad_row = ttk.Frame(body)
        grad_row.pack(fill="x", pady=(8, 0))
        grad_var = tk.StringVar(value=last.get("grad_mode", "leave"))
        grad_ou = tk.StringVar(value=last.get("grad_ou", ""))
        ttk.Label(grad_row, text="Graduated classes:").pack(side="left")
        ttk.Radiobutton(grad_row, text="Leave them where they are",
                        variable=grad_var, value="leave").pack(side="left", padx=6)
        ttk.Radiobutton(grad_row, text="Move them into this OU:",
                        variable=grad_var, value="move").pack(side="left")
        ttk.Entry(grad_row, textvariable=grad_ou, width=40).pack(side="left", padx=4)

        ttk.Label(body, text="What will happen:").pack(anchor="w", pady=(8, 0))
        frame, plan_box = self._themed_text(body, 14)
        frame.pack(fill="both", expand=True)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        plan_btn = ttk.Button(buttons, text="Update the plan")
        plan_btn.pack(side="left")
        run_btn = ttk.Button(buttons, text="Run...", state="disabled")
        run_btn.pack(side="left", padx=6)
        ttk.Button(buttons, text="Close", command=dlg.destroy).pack(side="right")

        state = {"paths": [], "counts": {}, "templates": [], "disc": None,
                 "separate": set(), "force": set(), "gmap": {}, "keep": [],
                 "plan": []}

        def year_of(pick):
            return years[pick.current()]

        def redraw():
            # Recomputes the grade map and the plan from the current choices.
            disc = state["disc"]
            tree.delete(*tree.get_children())
            plan_box.delete("1.0", "end")
            run_btn.config(state="disabled")
            if disc is None:
                return
            gmap, keep = classof_grade_map(disc, state["separate"],
                                           state["force"])
            state["gmap"], state["keep"] = gmap, keep
            for parent in sorted(disc["containers"]):
                cs = disc["containers"][parent]
                gs = sorted({c["grade"] for c in cs if -2 <= c["grade"] <= 12})
                tree.insert("", "end", iid=parent, text=parent, values=(
                    (grade_name(gs[0]) + "-" + grade_name(gs[-1]) if len(gs) > 1
                     else grade_name(gs[0]) if gs else "graduated only"),
                    len(cs), sum(c["devices"] for c in cs) if state["counts"]
                    else "-", "YES" if parent in keep else ""))
            target = year_of(tgt_pick)
            mode = grad_var.get()
            plan = classof_plan(disc, gmap, keep, target,
                                grad_ou.get().strip() if mode == "move" else "")
            state["plan"] = plan
            # What will change comes first; how it was worked out (which OU
            # holds which grade) last.
            moves = [a for a in plan if a["kind"] == "move"]
            creates = [a for a in plan if a["kind"] == "create"]
            other = [a for a in plan if a["kind"] in ("note", "warn")]
            lines = ["For school year %s (OUs found as set up for %s): "
                     "%d moves, %d new OUs" % (
                         school_year_label(target),
                         school_year_label(disc["fall_year"]),
                         len(moves), len(creates))]
            lines += ["  " + a["text"] for a in moves + creates] or ["  (nothing to do)"]
            if other:
                lines.append("\nNotes:")
                lines += [("  WARNING: " if a["kind"] == "warn" else "  ") + a["text"]
                          for a in other]
            lines.append("\nWhich OU holds each grade (from the OUs found):")
            lines += ["  %-3s -> %s" % (grade_name(g), gmap[g]) for g in sorted(gmap)]
            plan_box.insert("1.0", "\n".join(lines) + "\n")
            if moves or creates:
                run_btn.config(state="normal")

        def rediscover(_event=None):
            if not state["templates"]:
                return
            chosen = state["templates"][pat_pick.current()]["template"]
            names = [t["template"] for t in state["templates"]]
            variants = [n for n in names if n != chosen and chosen in n]
            extras.config(text=("Extras: " + ", ".join(variants)) if variants
                          else "No extras found")
            state["disc"] = classof_discover(
                state["paths"], chosen, variants, year_of(cur_pick),
                root=root_var.get().strip() or "/", device_counts=state["counts"])
            state["separate"], state["force"] = set(), set()
            n = len(state["disc"]["cohorts"])
            status.config(text="Found %d class OUs under %s." % (
                n, root_var.get().strip() or "/"))
            redraw()

        def got_counts(rc, out, err):
            if not dlg.winfo_exists():
                return
            if rc == 0:
                state["counts"] = collections.Counter(
                    (r.get("orgUnitPath") or "").rstrip("/") or "/"
                    for r in csv.DictReader(io.StringIO(out)))
            else:
                status.config(text="Could not count the Chromebooks - "
                              "continuing without counts.")
            got_templates()

        def got_templates():
            fall = year_of(cur_pick)
            root = root_var.get().strip() or "/"
            state["templates"] = classof_templates(state["paths"], fall, root)
            find_btn.config(state="normal")
            if not state["templates"]:
                status.config(text="No OUs named after class years were found "
                              "under " + root + ".")
                pat_pick["values"] = []
                state["disc"] = None
                redraw()
                return
            main, _variants = classof_main_and_variants(state["templates"])
            pat_pick["values"] = ["%s   (e.g. '%s', %d OUs)" % (
                t["template"], t["example"], t["ous"]) for t in state["templates"]]
            pat_pick.current([t["template"] for t in state["templates"]].index(main))
            rediscover()

        def got_ous(items, error):
            if not dlg.winfo_exists():
                return
            if error:
                find_btn.config(state="normal")
                status.config(text="Could not read the OUs.")
                messagebox.showerror(APP_NAME, error, parent=dlg)
                return
            state["paths"] = list(items)
            state["counts"] = {}
            if count_var.get():
                status.config(text="Counting the Chromebooks in each OU (this "
                              "can take a minute or two)...")
                self._gam_read(["print", "cros", "fields", "orgunitpath"],
                               got_counts)
            else:
                got_templates()

        def find():
            last["root"] = root_var.get().strip() or "/"
            find_btn.config(state="disabled")
            status.config(text="Reading the OU tree...")
            self._gam_list("ous", got_ous, refresh=True)

        def toggle(_event=None):
            # Double-click: an OU that keeps its own classes joins the grade
            # ladder (and wins its grades); an OU in the ladder is set to
            # keep its own classes.
            item = tree.focus()
            if not item:
                return
            if item in state["keep"]:
                state["force"].add(item)
                state["separate"].discard(item)
            else:
                state["separate"].add(item)
                state["force"].discard(item)
            redraw()
            if item in state["force"] and item in state["keep"]:
                messagebox.showinfo(APP_NAME, "Another OU you put in the "
                                    "ladder already holds some of these "
                                    "grades, so this one still keeps its own "
                                    "classes. Double-click that other OU "
                                    "first.", parent=dlg)

        def run():
            moves = [a for a in state["plan"] if a["kind"] == "move"]
            creates = [a for a in state["plan"] if a["kind"] == "create"]
            if not (moves or creates):
                return
            last["grad_mode"], last["grad_ou"] = grad_var.get(), grad_ou.get().strip()
            target = year_of(tgt_pick)
            summary = ("CHROMEBOOK OU ROLLOVER\n\nThe OUs are set up now for "
                       "%s.\nThey will be set up for %s.\n(If the first year "
                       "is wrong, cancel and fix it - classes would move the "
                       "wrong number of grades.)\n\n%d OUs moved to the OU "
                       "for their new grade (Chromebooks inside move with "
                       "them)\n%d new OUs created\n\nThe plan and each result "
                       "are saved to the Records folder."
                       % (school_year_label(state["disc"]["fall_year"]),
                          school_year_label(target), len(moves), len(creates)))
            if not self._gam_new_enough([a["argv"] for a in moves + creates]):
                return
            run_btn.config(state="disabled")
            self.workflow_cancel = False
            self.run_button.config(state="disabled")
            stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
            record = os.path.join(RECORDS_DIR, "ChromebookOU-Rollover-%s-%s.csv"
                                  % (school_year_label(target), stamp))

            def finished():
                # All done: remember the year, and show it in the window so
                # 'Find class OUs' now plans nothing.
                self._save_setting(year_key, str(target))
                if dlg.winfo_exists():
                    cur_pick.current(years.index(target))
                    tgt_pick.current(years.index(target))
                    find()

            def worker():
                # 2.85: the run is shared with the browser version
                # (gam_workflows.run_classof).
                try:
                    gam_workflows.run_classof(
                        _DesktopIO(self), moves + creates, summary,
                        school_year_label(target), record,
                        on_all_done=lambda: self.output_queue.put(finished))
                except Exception as exc:
                    self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                    self._log("CLASSOF WORKFLOW ERROR: " + str(exc))
                finally:
                    self.running_proc = None
                    self.output_queue.put(None)
            threading.Thread(target=worker, daemon=True).start()

        find_btn.config(command=find)
        plan_btn.config(command=redraw)
        run_btn.config(command=run)
        pat_pick.bind("<<ComboboxSelected>>", rediscover)
        cur_pick.bind("<<ComboboxSelected>>", rediscover)
        tgt_pick.bind("<<ComboboxSelected>>", lambda _e: redraw())
        tree.bind("<Double-1>", toggle)
        grad_var.trace_add("write", lambda *_a: redraw())

    # ---- 2.80: Chromebooks in GRADE-named OUs - yearly rollover -----------
    def _open_gradeou(self):
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > "
                                 "Locate gam...")
            return
        dlg = self._tool_window("_gradeou_dlg", "Chromebooks in grade OUs - "
                                "yearly rollover", "1000x820", (820, 600))
        if dlg is None:
            return
        last = self.__dict__.setdefault("_gradeou_last", {})
        section = re.sub(r"[^A-Za-z0-9_]", "_", self.domain_section or "default")
        done_key = "gradeou_done_" + section

        def load_done():
            # {"year": 2027, "done": [source OU, ...]} - which steps already
            # ran for which school year (moving twice = two grades up).
            try:
                data = json.loads(self.config_parser.get("gamgui", done_key,
                                                         fallback="{}"))
                return int(data.get("year", 0)), list(data.get("done", []))
            except (ValueError, TypeError, AttributeError):
                return 0, []

        done_year, done_list = load_done()
        _cur, tgt_year = classof_default_years(done_year or None)
        now_year = school_year_now()
        years = sorted(set([now_year + d for d in range(-1, 3)] + [tgt_year]))
        labels = [school_year_label(y) for y in years]

        body = ttk.Frame(dlg, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, wraplength=960, justify="left", text=(
            "For Chromebook OUs named for a GRADE ('Grade 5', '5th Grade', "
            "'Kindergarten'). The OUs stay; the Chromebooks move up one grade, "
            "highest grade first. Only the Chromebooks DIRECTLY in each OU move "
            "(not its sub-OUs). This is not repeatable - moving twice would "
            "move them two grades - so GAMGUI remembers which steps finished "
            "for which school year and never runs a finished step again. "
            "Nothing changes until you click Run and type ROLLOVER.")
                  ).pack(anchor="w")
        top = ttk.Frame(body)
        top.pack(fill="x", pady=(8, 4))
        ttk.Label(top, text="Look under OU:").grid(row=0, column=0, sticky="w")
        root_var = tk.StringVar(value=last.get("root", "/"))
        ttk.Entry(top, textvariable=root_var, width=40).grid(row=0, column=1,
                                                              sticky="w", padx=4)
        ttk.Label(top, text="School year this is for:").grid(row=1, column=0,
                                                            sticky="w")
        year_pick = ttk.Combobox(top, state="readonly", values=labels, width=12)
        year_pick.current(years.index(tgt_year))
        year_pick.grid(row=1, column=1, sticky="w", padx=4)
        find_btn = ttk.Button(top, text="Find grade OUs")
        find_btn.grid(row=0, column=2, sticky="w", padx=12)
        status = ttk.Label(body, text="Click 'Find grade OUs' to start (it "
                           "counts the Chromebooks in each OU - a minute or two).")
        status.pack(anchor="w", pady=(4, 2))
        ttk.Label(body, text="OUs named for a grade (double-click one to include "
                  "or leave it out):").pack(anchor="w", pady=(6, 0))
        cols = ("grade", "devices", "use", "note")
        tree = ttk.Treeview(body, columns=cols, height=9)
        tree.heading("#0", text="OU")
        for col, title, width in (("grade", "Grade", 60), ("devices", "Chromebooks", 90),
                                  ("use", "Included", 70), ("note", "Note", 300)):
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="w" if col == "note" else "center")
        tree.column("#0", width=420)
        tree.pack(fill="x")
        grad_row = ttk.Frame(body)
        grad_row.pack(fill="x", pady=(8, 0))
        grad_var = tk.StringVar(value=last.get("grad_mode", "move"))
        grad_ou = tk.StringVar(value=last.get("grad_ou", ""))
        ttk.Label(grad_row, text="Graduated seniors' Chromebooks:").pack(side="left")
        ttk.Radiobutton(grad_row, text="Move them into this OU:",
                        variable=grad_var, value="move").pack(side="left", padx=6)
        ttk.Entry(grad_row, textvariable=grad_ou, width=34).pack(side="left")
        ttk.Radiobutton(grad_row, text="Leave them (next year's seniors join "
                        "them)", variable=grad_var, value="leave").pack(side="left",
                                                                      padx=6)
        ttk.Label(body, text="What will happen:").pack(anchor="w", pady=(8, 0))
        frame, plan_box = self._themed_text(body, 12)
        frame.pack(fill="both", expand=True)
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        plan_btn = ttk.Button(buttons, text="Update the plan")
        plan_btn.pack(side="left")
        run_btn = ttk.Button(buttons, text="Run...", state="disabled")
        run_btn.pack(side="left", padx=6)
        ttk.Button(buttons, text="Close", command=dlg.destroy).pack(side="right")
        state = {"paths": [], "counts": {}, "found": [], "use": set(), "plan": []}

        def year_now():
            return years[year_pick.current()]

        def done_for_year():
            dy, dl = load_done()
            return set(dl) if dy == year_now() else set()

        def redraw():
            tree.delete(*tree.get_children())
            plan_box.delete("1.0", "end")
            run_btn.config(state="disabled")
            if not state["found"]:
                return
            for f in state["found"]:
                tree.insert("", "end", iid=f["path"], text=f["path"], values=(
                    grade_name(f["grade"]), f["devices"],
                    "YES" if f["path"] in state["use"] else "", f["why"]))
            included = [f for f in state["found"] if f["path"] in state["use"]]
            plan = gradeou_plan(included, grad_ou.get().strip()
                                if grad_var.get() == "move" else "",
                                leave_graduated=grad_var.get() == "leave",
                                done=done_for_year())
            state["plan"] = plan
            moves = [s for s in plan if s["kind"] == "move"]
            lines = ["For school year %s: %d moves, highest grade first "
                     "(%d Chromebooks counted)" % (
                         school_year_label(year_now()), len(moves),
                         sum(s["devices"] for s in moves))]
            lines += ["  " + s["text"] for s in plan if s["kind"] in ("move", "done")] \
                or ["  (nothing to do - include the device OUs above)"]
            other = [s for s in plan if s["kind"] in ("warn", "note")]
            if other:
                lines.append("\nNotes:")
                lines += [("  WARNING: " if s["kind"] == "warn" else "  ") + s["text"]
                          for s in other]
            plan_box.insert("1.0", "\n".join(lines) + "\n")
            if moves:
                run_btn.config(state="normal")

        def got_counts(rc, out, err):
            if not dlg.winfo_exists():
                return
            find_btn.config(state="normal")
            if rc != 0:
                status.config(text="Could not count the Chromebooks.")
                messagebox.showerror(APP_NAME, (err or out).strip()[-600:],
                                     parent=dlg)
                return
            state["counts"] = collections.Counter(
                (r.get("orgUnitPath") or "").rstrip("/") or "/"
                for r in csv.DictReader(io.StringIO(out)))
            root = root_var.get().strip() or "/"
            state["found"] = gradeou_discover(state["paths"], state["counts"], root)
            state["use"] = {f["path"] for f in state["found"] if f["suggested"]}
            status.config(text="Found %d OUs named for a grade under %s (%d "
                          "included)." % (len(state["found"]), root,
                                          len(state["use"])))
            redraw()

        def got_ous(items, error):
            if not dlg.winfo_exists():
                return
            if error:
                find_btn.config(state="normal")
                status.config(text="Could not read the OUs.")
                messagebox.showerror(APP_NAME, error, parent=dlg)
                return
            state["paths"] = list(items)
            status.config(text="Counting the Chromebooks in each OU (this can "
                          "take a minute or two)...")
            self._gam_read(["print", "cros", "fields", "orgunitpath"], got_counts)

        def find():
            last["root"] = root_var.get().strip() or "/"
            find_btn.config(state="disabled")
            status.config(text="Reading the OU tree...")
            self._gam_list("ous", got_ous, refresh=True)

        def toggle(_event=None):
            item = tree.focus()
            if not item:
                return
            if item in state["use"]:
                state["use"].discard(item)
            else:
                state["use"].add(item)
            redraw()

        def run():
            steps = [s for s in state["plan"] if s["kind"] == "move"]
            if not steps:
                return
            target = year_now()
            last["grad_mode"], last["grad_ou"] = grad_var.get(), grad_ou.get().strip()
            summary = ("CHROMEBOOK GRADE ROLLOVER for %s\n\n%d steps, highest "
                       "grade first - about %d Chromebooks move up one grade.\n"
                       "Steps already done for this school year are skipped.\n"
                       "If a step fails, the steps below it do NOT run (they "
                       "would mix two grades).\n\nThe plan and each result are "
                       "saved to the Records folder."
                       % (school_year_label(target), len(steps),
                          sum(s["devices"] for s in steps)))
            if not self._gam_new_enough([s["argv"] for s in steps]):
                return
            run_btn.config(state="disabled")
            self.workflow_cancel = False
            self.run_button.config(state="disabled")
            stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
            record = os.path.join(RECORDS_DIR, "ChromebookGrade-Rollover-%s-%s.csv"
                                  % (school_year_label(target), stamp))

            def mark_done(src):
                # Saved on the UI thread after EACH step, so a stop or a crash
                # can never cause a finished step to run again.
                dy, dl = load_done()
                if dy != target:
                    dl = []
                if src not in dl:
                    dl.append(src)
                self._save_setting(done_key, json.dumps({"year": target,
                                                         "done": dl}))

            def worker():
                # 2.85: the run is shared with the browser version
                # (gam_workflows.run_gradeou). mark_done is saved on the UI
                # thread after EACH step, as before.
                try:
                    gam_workflows.run_gradeou(
                        _DesktopIO(self), steps, summary, school_year_label(target),
                        record, mark_done=lambda src: self.output_queue.put(
                            lambda s=src: mark_done(s)))
                except Exception as exc:
                    self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                    self._log("GRADEOU WORKFLOW ERROR: " + str(exc))
                finally:
                    self.output_queue.put(lambda: dlg.winfo_exists() and redraw())
                    self.running_proc = None
                    self.output_queue.put(None)
            threading.Thread(target=worker, daemon=True).start()

        find_btn.config(command=find)
        plan_btn.config(command=redraw)
        run_btn.config(command=run)
        year_pick.bind("<<ComboboxSelected>>", lambda _e: redraw())
        tree.bind("<Double-1>", toggle)
        grad_var.trace_add("write", lambda *_a: redraw())

    def _run_reshare(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("reshare")

    def _handoff_wait(self, seconds):
        # Waits in half-second steps so Stop still works; False if stopped.
        end = time.time() + seconds
        while time.time() < end:
            if self.workflow_cancel:
                return False
            time.sleep(0.5)
        return not self.workflow_cancel

    def _run_handoff(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("handoff")

    def _run_move_to_shareddrive(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("shareddrive")

    def _run_shared_workflow(self, name):
        # 2.84: runs one of the Drive sharing workflows from gam_workflows
        # (the SAME steps as the browser version): check the form and plan
        # (prepare - a problem is shown as an error), ask the Yes / No
        # question the plan carries (if any), then run it on a background
        # thread through _DesktopIO (this window's output, Stop button and
        # typed-confirmation dialog).
        try:
            plan = gam_workflows.prepare(name, self._collect_values(),
                                         LOG_DIR, RECORDS_DIR, task=self.current_task)
        except ValueError as exc:
            messagebox.showerror(APP_NAME, str(exc))
            return
        # 2.85: a plan that names commands needing a newer GAM (retire)
        # asks first, as before (see _gam_new_enough).
        if plan.get("check_argv") and not self._gam_new_enough(plan["check_argv"]):
            return
        if plan.get("ask") and not messagebox.askyesno(
                APP_NAME + " - " + plan.get("ask_title", "CONFIRM"), plan["ask"]):
            return
        self._start_shared_run(name, plan)

    def _start_shared_run(self, name, plan):
        # The background half of _run_shared_workflow (3.02: also used by
        # the Delete user / Suspend user contacts follow-up).
        run = gam_workflows.WORKFLOWS[name][1]
        self.workflow_cancel = False
        # 2.90: Public Information Requests log only which commands ran; the
        # run's end marker (None in output_queue) switches this off again.
        self._private_log = name in gam_workflows.PRIVATE_WORKFLOWS
        self.run_button.config(state="disabled")

        def worker():
            try:
                run(_DesktopIO(self), plan)
            except Exception as exc:
                self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                self._log(name.upper() + " WORKFLOW ERROR: " + str(exc))
            finally:
                self.running_proc = None
                self.output_queue.put(None)      # re-enable the Run button

        threading.Thread(target=worker, daemon=True).start()

    def _ask_typed_confirm(self, summary, keyword):
        # Posts a typed-confirmation request to the UI thread and waits for
        # the poller to show the dialog and report the answer back. The user
        # must type <keyword> exactly (e.g. DELETE or ARCHIVE).
        event = threading.Event()
        result = {"ok": False}
        self.output_queue.put(("confirm", summary, event, result, keyword))
        event.wait()
        return result["ok"]

    def _ask_delete_confirm(self, summary):
        return self._ask_typed_confirm(summary, "DELETE")

    def _run_targeted_cleanup(self):
        # Two-phase targeted email cleanup: search ONCE, then trash/delete from
        # ONLY the mailboxes that matched (a small targets CSV run in one
        # parallel pass). No Drive sweep, no audit - the lightweight version of
        # the incident workflow.
        v = self._collect_values()
        # 2.83: built from the plain From / Subject / Message-ID boxes.
        query = mail_query(v.get("from", ""), v.get("subject", ""),
                           v.get("msgid", ""), v.get("more", ""))
        scopetype = v.get("scopetype", "all").strip() or "all"
        scopeval = v.get("scopeval", "").strip()
        threads = v.get("threads", "").strip()
        max_n = v.get("max", "5000").strip() or "5000"
        if not query:
            messagebox.showerror(APP_NAME, "Fill in the From address, Subject "
                                 "words, Message-ID or More search words - a "
                                 "blank search would match EVERY message.")
            return
        if scopetype != "all" and not scopeval:
            messagebox.showerror(APP_NAME, "The chosen search scope needs a "
                                 "value (domain, OU path, or group email).")
            return
        if (threads and not threads.isdigit()) or not max_n.isdigit():
            messagebox.showerror(APP_NAME, "Threads and Max per mailbox must be "
                                 "whole numbers (threads may be blank).")
            return
        scope_entity = (["all", "users"] if scopetype == "all"
                        else [scopetype, scopeval])
        thread_prefix = ["config", "num_threads", threads] if threads else []
        scope_label = ("all mailboxes" if scopetype == "all"
                       else scopetype + " " + scopeval)
        # These workflows are for malicious mail: PERMANENTLY delete (gam's
        # "delete messages" removes the message; it does NOT go to Trash).
        verb = "delete"
        max_flag = "max_to_delete"

        stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
        work_dir = gam_workflows.new_folder(LOG_DIR, "Cleanup_", stamp)
        match_csv = os.path.join(work_dir, "MatchedMessages.csv")
        targets_csv = os.path.join(work_dir, "DeleteTargets.csv")

        self.workflow_cancel = False
        self.run_button.config(state="disabled")

        def worker():
            try:
                self.output_queue.put("\n===== PHASE 1: SEARCH MAILBOXES ("
                                      + scope_label + ") =====\n")
                lines = []                       # 3.20: what GAM really did
                rc = self._stream_gam(
                    thread_prefix + ["redirect", "csv", match_csv]
                    + scope_entity
                    # 3.20: also copies that Gmail already put in Spam or Trash
                    + ["print", "messages", "query", query, "includespamtrash",
                       "headers", "from,to,subject,message-id,date"],
                    "search", collect=lines)
                if rc == -1:
                    self.output_queue.put("\n[canceled - nothing changed]\n")
                    return
                if not os.path.isfile(match_csv):
                    self.output_queue.put("\n[stopped: search produced no "
                        "results file - check authorization and the query]\n")
                    return
                self.output_queue.put(mail_search_note(rc, "".join(lines)))
                pairs, seen, box = [], set(), set()
                with open(match_csv, newline="", encoding="utf-8") as fh:
                    for row in csv.DictReader(fh):
                        u = (row.get("User") or "").strip()
                        mid = (row.get("Message-ID") or "").strip()
                        if u:
                            box.add(u)
                        if u and mid and (u, mid) not in seen:
                            seen.add((u, mid))
                            pairs.append((u, mid))
                self.output_queue.put("\nFound " + str(len(pairs))
                    + " message(s) in " + str(len(box)) + " mailbox(es). "
                    "Evidence: " + match_csv + "\n")
                if not pairs:
                    self.output_queue.put("\nNothing matched - nothing to "
                                          + verb + ". Done.\n")
                    return
                ok = self._ask_delete_confirm(
                    str(len(pairs)) + " message(s) in " + str(len(box))
                    + " mailbox(es) matched:\n\n" + query
                    + "\n\nThey will be PERMANENTLY DELETED (NOT recoverable - "
                    "they do NOT go to Trash) from those mailboxes ONLY.")
                if not ok:
                    self.output_queue.put("\n[canceled at confirmation - "
                                          "nothing changed]\n")
                    return
                with open(targets_csv, "w", newline="", encoding="utf-8") as fh:
                    writer = csv.writer(fh)
                    writer.writerow(["user", "msgid"])
                    for u, mid in pairs:
                        writer.writerow([u, mid])
                self.output_queue.put("\n===== PHASE 2: " + verb.upper()
                    + " (matched mailboxes only) =====\n")
                # user is a whole argument (~user); the message-id is embedded
                # in a larger string so it needs DOUBLE tildes (~~msgid~~).
                lines = []
                rc = self._stream_gam(
                    thread_prefix + ["csv", targets_csv, "gam", "user", "~user",
                        verb, "messages", "query", "rfc822msgid:~~msgid~~",
                        max_flag, max_n, "doit"],
                    verb + " from matched mailboxes", collect=lines)
                if rc == -1:
                    return
                self.output_queue.put("\n===== DONE =====\n"
                    + mail_delete_result("".join(lines), pairs)
                    + "\nAll other mailboxes were skipped.\nEvidence: " + work_dir + "\n")
            except Exception as exc:
                self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                self._log("targetedcleanup ERROR: " + str(exc))
            finally:
                self.output_queue.put(None)      # re-enable the Run button

        threading.Thread(target=worker, daemon=True).start()

    def _run_drive_wipe(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("drivewipe")

    def _run_remove_ext_access(self):
        # 2.84: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("removeextaccess")

    def _run_archive_courses(self):
        # 2.85: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("archivecourses")

    def _run_mailbox_audit(self):
        # Read-only sweep of the four common email-attacker footholds on a
        # single mailbox. No changes, so no confirmation is required.
        email = self._collect_values().get("email", "").strip()
        if not email:
            messagebox.showerror(APP_NAME, "Mailbox address is required.")
            return
        # Shared with the browser version (gam_catalog.mailbox_audit_checks).
        checks = mailbox_audit_checks(email)
        self.workflow_cancel = False
        self.run_button.config(state="disabled")

        def worker():
            try:
                self.output_queue.put(
                    "\n===== MAILBOX TAKEOVER AUDIT: " + email + " =====\n"
                    "Review each section for anything the user did not set "
                    "up themselves - especially forwarding to an outside "
                    "address or a filter that deletes incoming mail.\n")
                failed = []                      # 3.20: checks GAM could not do
                for label, argv in checks:
                    if self.workflow_cancel:
                        failed.append(label + " (stopped)")
                        continue
                    self.output_queue.put("\n----- " + label + " -----\n")
                    if self._stream_gam(argv, label) not in (0, 60):    # 60 = there are none
                        failed.append(label)
                self.output_queue.put(mailbox_audit_ending(failed))
            except Exception as exc:
                self.output_queue.put("\nAUDIT ERROR: " + str(exc) + "\n")
                self._log("AUDIT ERROR: " + str(exc))
            finally:
                self.output_queue.put(None)

        threading.Thread(target=worker, daemon=True).start()

    # ---- Compromised account (2.83) -----------------------------------------
    def _compromised_plan(self, values):
        # The guided compromised-account workflow's steps - see
        # gam_catalog.compromised_plan (shared with the browser version).
        return compromised_plan(values)

    def _run_compromised(self):
        # The guided compromised-account response (see _compromised_plan).
        values = self._collect_values()
        email = values.get("email", "").strip()
        days = (values.get("days", "30") or "30").strip()
        if not email or "@" not in email:
            messagebox.showerror(APP_NAME, "Enter the compromised account's email "
                                 "address (or use Pick...).")
            return
        if not days.isdigit() or not 1 <= int(days) <= 180:
            messagebox.showerror(APP_NAME, "Days of logs must be a whole number "
                                 "from 1 to 180.")
            return
        contain = values.get("contain", "lock") or "lock"
        plan = self._compromised_plan(values)
        stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", email.split("@")[0])
        folder = os.path.join(LOG_DIR, "Compromised_" + safe_name + "_" + stamp)
        # Never reuse a folder: two runs in the same second would otherwise
        # write into (and overwrite) the earlier run's evidence.
        base, number = folder, 2
        while os.path.exists(folder):
            folder = base + "_" + str(number)
            number += 1
        sender = values.get("from", "").strip()
        subject = values.get("subject", "").strip()
        changes = [step for step in plan if step[0] != "EVIDENCE"]
        self.workflow_cancel = False
        self.run_button.config(state="disabled")

        def worker():
            summary = ["Compromised account response - " + email,
                       "Started " + datetime.datetime.now().strftime("%m-%d-%Y %H:%M:%S"),
                       "Mode: " + contain, ""]
            try:
                if changes:
                    lines = "\n".join("  - " + label for _p, label, _a, _f in changes)
                    if not self._ask_typed_confirm(
                            "This will change " + email + ":\n" + lines
                            + "\n\nThe evidence is saved first, before anything "
                            "is removed.", "CONTAIN"):
                        self.output_queue.put("\n[Cancelled - nothing was changed.]\n")
                        return
                os.makedirs(folder, exist_ok=True)
                self.output_queue.put("\n===== COMPROMISED ACCOUNT: " + email + " =====\n"
                                      "Evidence folder: " + folder + "\n")
                phase = ""
                results = []                     # 3.20: how each step ended
                for step_phase, label, argv, name in plan:
                    if self.workflow_cancel:
                        summary.append("STOPPED before: " + label)
                        self.output_queue.put("\n[Stopped.]\n")
                        break
                    if step_phase != phase:
                        phase = step_phase
                        self.output_queue.put("\n===== " + {
                            "CONTAIN": "1) CONTAIN - lock and sign out",
                            "EVIDENCE": "2) EVIDENCE (read-only) - saved to the folder",
                            "REMOVE": "3) REMOVE the attacker's footholds",
                            "SUSPEND": "4) SUSPEND"}[phase] + " =====\n")
                    if name.endswith(".csv"):
                        # print / report commands write a clean CSV file
                        full = ["redirect", "csv", os.path.join(folder, name)] + argv
                        # Log reports get a time limit: a very busy account
                        # can take a long time (stopped, noted, carried on).
                        limit = 600 if argv[0] == "report" else None
                        rc, out = self._capture_gam(full, timeout=limit)
                    else:
                        rc, out = self._capture_gam(argv)
                        if name:
                            with open(os.path.join(folder, name), "w",
                                      encoding="utf-8", newline="\r\n") as fh:
                                fh.write(out)
                    state = compromised_step_state(rc, out)
                    results.append((step_phase, label, rc))
                    if step_phase == "EVIDENCE":
                        self.output_queue.put("  " + label + ": " + state
                                              + (" -> " + name if name else "") + "\n")
                    else:
                        self.output_queue.put(out if out.endswith("\n") else out + "\n")
                        self.output_queue.put("  " + label + ": " + state + "\n")
                    summary.append("%-8s %-60s %s%s" % (step_phase, label, state,
                                                         ("  " + name) if name else ""))
                # 2.89: what the evidence shows (sign-in IPs -> SignInIPs.csv).
                findings = compromised_findings(folder)
                self.output_queue.put("\n" + "\n".join(findings) + "\n")
                ending, trouble = compromised_ending(plan, results)
                if trouble:
                    summary[2:2] = ["", trouble]     # near the top, where it is read
                    self.output_queue.put("\n" + trouble)
                summary += [""] + findings + ["", COMPROMISED_CHECKLIST]
                with open(os.path.join(folder, "Summary.txt"), "w", encoding="utf-8",
                          newline="\r\n") as fh:
                    fh.write("\n".join(summary) + "\n")
                with open(os.path.join(folder, "NEXT-STEPS.txt"), "w", encoding="utf-8",
                          newline="\r\n") as fh:
                    fh.write(COMPROMISED_CHECKLIST)
                self.output_queue.put("\n===== " + ending + " - evidence and Summary.txt in "
                                      + folder + " =====\n\n" + COMPROMISED_CHECKLIST)
                if sender or subject:
                    self.output_queue.put(lambda: self._offer_email_cleanup(sender, subject))
                # 2.90: Google flagged sign-ins as suspicious -> offer to trace
                # those addresses through every log.
                flagged = flagged_signin_ips(folder)
                if flagged:
                    self.output_queue.put(lambda: self._offer_ip_trace(flagged, days))
            except Exception as exc:
                self.output_queue.put("\nERROR: " + str(exc) + "\n")
                self._log("COMPROMISED ERROR: " + str(exc))
            finally:
                self.running_proc = None
                self.output_queue.put(None)

        threading.Thread(target=worker, daemon=True).start()

    def _offer_email_cleanup(self, sender, subject):
        # The tie-in to Email Cleanup: open the Full incident-response
        # workflow with the phishing email's From / Subject filled in (it
        # still asks before deleting anything).
        if messagebox.askyesno(
                APP_NAME, "A phishing email started this. Open the Full "
                "incident-response workflow (Email Cleanup) with its From "
                "address and Subject filled in, to find it in every mailbox "
                "and remove it?\n\nNothing runs until you click Run there.",
                parent=self):
            self._open_task_filled("Email Cleanup", "Full incident-response workflow",
                                   {"from": sender, "subject": subject})

    def _offer_ip_trace(self, ips, days):
        # 2.90: after a guided compromised-account run whose sign-in log has
        # addresses Google flagged suspicious - open Trace an IP address with
        # them filled in (read-only; nothing runs until Run is clicked).
        if messagebox.askyesno(
                APP_NAME, "Google flagged sign-ins from %d IP address(es) as "
                "suspicious:\n  %s\n\nOpen 'Trace an IP address' with them filled "
                "in, to see every account they touched and what they did?\n\n"
                "Nothing runs until you click Run there." % (len(ips), "\n  ".join(ips)),
                parent=self):
            self._open_task_filled("Compromised Account", IP_TRACE_NAME,
                                   {"ips": ", ".join(ips), "days": days})

    def _open_task_filled(self, category, name, values):
        # Shows a task's form with some boxes already filled in.
        task = next((t for t in TASKS.get(category, []) if t["name"] == name), None)
        if task is None:
            return
        self.current_task = task
        self.current_key = (category, name)
        self._show_form(task)
        boxes = dict(self.field_vars)
        for key, value in values.items():
            if key in boxes and value:
                boxes[key].set(value)
        self._refresh_fav_button()
        self._refresh_dry_button()

    def _show_compromised_checklist(self):
        # The checklist task: shows the text, runs nothing.
        self.output_queue.put("\n" + COMPROMISED_CHECKLIST)
        self.output_queue.put(None)

    def _run_bulk_license_csv(self):
        # 2.85: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("bulklicense_csv")

    def _run_bulk_license_sheet(self):
        # 2.85: the steps live in gam_workflows (shared with the browser
        # version) - see _run_shared_workflow.
        self._run_shared_workflow("bulklicense_sheet")

    def _run_incident_workflow(self):
        # Native implementation of the email incident-response
        # workflow (originally GAM7-Workspace-Email-Cleanup.bat), built in
        # so it works on any machine GAMGUI is installed on.
        values = self._collect_values()
        sender = values.get("from", "").strip()
        subject = values.get("subject", "").strip()
        days = values.get("days", "30").strip() or "30"
        max_del = values.get("max", "5000").strip() or "5000"
        # Search scope: "all" (all mailboxes) or a keyword + value pair
        # (domains/ou_and_children/group). _collect_values has already turned
        # the friendly dropdown choice into the gam keyword.
        scopetype = values.get("scopetype", "all").strip() or "all"
        scopeval = values.get("scopeval", "").strip()
        threads = values.get("threads", "").strip()
        # Drive attachment sweep: off | auto (read the name from the caught
        # emails) | manual (use the filename(s) the operator typed).
        drivesweep = values.get("drivesweep", "off").strip() or "off"
        attachname = values.get("attachname", "").strip()
        if not sender or not subject:
            messagebox.showerror(APP_NAME, "From address and Subject are required.")
            return
        if not days.isdigit() or not max_del.isdigit():
            messagebox.showerror(APP_NAME, "Lookback days and max delete must be whole numbers.")
            return
        if scopetype != "all" and not scopeval:
            messagebox.showerror(APP_NAME, "The chosen search scope needs a value "
                                 "(domain, OU path, or group email).")
            return
        if threads and not threads.isdigit():
            messagebox.showerror(APP_NAME, "Speed (threads) must be a whole number, or blank.")
            return
        # Reusable command pieces. scope_entity is the GAM user selector; it is
        # "all users" for the whole domain, else "<keyword> <value>". Scoping to
        # fewer mailboxes is the main speedup. thread_prefix optionally raises
        # the parallel mailbox count for this run (config MUST precede redirect,
        # verified against gam). Both are injected into the phase 1/3 commands.
        scope_entity = ["all", "users"] if scopetype == "all" else [scopetype, scopeval]
        thread_prefix = ["config", "num_threads", threads] if threads else []
        scope_label = "all mailboxes" if scopetype == "all" else (scopetype + " " + scopeval)

        # Per-incident evidence folder, timestamped like the batch original.
        stamp = datetime.datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
        incident_dir = gam_workflows.new_folder(LOG_DIR, "Incident_", stamp)
        match_csv = os.path.join(incident_dir, "MatchedMessages.csv")
        gmail_csv = os.path.join(incident_dir, "GmailAuditRaw.csv")
        drive_csv = os.path.join(incident_dir, "DriveDownloadRaw.csv")
        summary_txt = os.path.join(incident_dir, "Summary.txt")
        query = incident_query(sender, subject)

        self.workflow_cancel = False
        self.run_button.config(state="disabled")

        def worker():
            summary_lines = ["Incident run " + stamp,
                             "From: " + sender, "Subject: " + subject,
                             "Query: " + query, "Scope: " + scope_label,
                             "Threads: " + (threads or "config default")]
            try:
                # ---- Phase 1: scoped discovery (read-only) --------------
                self.output_queue.put("\n===== PHASE 1: SEARCH MAILBOXES ("
                                      + scope_label + ") =====\n")
                discovery_argv = (thread_prefix + ["redirect", "csv", match_csv]
                    + scope_entity
                    # 3.20: also copies that Gmail already put in Spam or Trash
                    + ["print", "messages", "query", query, "includespamtrash",
                       "headers", "from,to,subject,message-id,date"])
                # When a Drive sweep is requested, also capture the attachment
                # file names in the evidence CSV so we can auto-detect them and
                # so the operator can read exactly what was attached.
                if drivesweep != "off":
                    discovery_argv += ["attachmentnamepattern", ".*",
                                       "showattachments"]
                lines = []                       # 3.20: what GAM really did
                rc = self._stream_gam(discovery_argv, "discovery", collect=lines)
                # A domain-wide "all users" operation returns a NONZERO exit
                # code whenever ANY single mailbox fails the query - and on a
                # large domain some always do (suspended, unlicensed, or
                # unprovisioned mailboxes). That is NORMAL and does not mean
                # discovery failed: GAM still wrote the results CSV with every
                # mailbox that matched. So we must NOT treat a nonzero exit as
                # fatal. Abort only on a real user cancel, or if no results
                # file was produced at all (a genuine auth/query failure).
                if rc == -1:
                    self.output_queue.put("\n[workflow canceled during "
                                          "discovery - nothing was deleted]\n")
                    return
                if not os.path.isfile(match_csv):
                    self.output_queue.put("\n[workflow stopped: discovery "
                                          "produced no results file - check "
                                          "authorization and the query]\n")
                    return
                # 3.20: GAM can also end with 0 and still have skipped mailboxes.
                note = mail_search_note(rc, "".join(lines))
                self.output_queue.put(note)
                if note:
                    summary_lines.append(note.strip())
                # Parse the evidence CSV. Verified gam headers:
                # User,threadId,id,From,To,Subject,Message-ID,Date
                hits = []
                users = set()
                msgids = set()
                if os.path.isfile(match_csv):
                    with open(match_csv, newline="", encoding="utf-8") as fh:
                        for row in csv.DictReader(fh):
                            hits.append(row)
                            if row.get("User"):
                                users.add(row["User"])
                            if row.get("Message-ID"):
                                msgids.add(row["Message-ID"])
                summary_lines.append("Messages found: " + str(len(hits)))
                summary_lines.append("Mailboxes affected: " + str(len(users)))
                summary_lines.append("Unique Message-IDs: " + str(len(msgids)))
                self.output_queue.put(
                    "\nFound " + str(len(hits)) + " message(s) in "
                    + str(len(users)) + " mailbox(es); "
                    + str(len(msgids)) + " unique Message-ID(s).\n"
                    "Evidence: " + match_csv + "\n")
                if not hits:
                    self.output_queue.put("\nNothing matched - no deletion "
                                          "needed. Workflow complete.\n")
                    return

                # ---- Drive attachment search (read-only, before confirm) ----
                # Find the attachment name(s), then look for OWNED copies of a
                # file with that exact name across the same scope. Matches are
                # shown at the confirmation step; nothing is removed until the
                # operator types DELETE.
                drive_matches = []          # list of (owner_email, fileid, name)
                attach_names = []
                drive_match_csv = os.path.join(incident_dir,
                                               "DriveAttachmentMatches.csv")
                if drivesweep == "manual" and attachname:
                    attach_names = [a.strip() for a in attachname.split(",")
                                    if a.strip()]
                elif drivesweep == "auto":
                    # Best-effort: pull file names from any evidence-CSV column
                    # whose header mentions "attachment".
                    seen = set()
                    for row in hits:
                        for col, val in row.items():
                            if col and "attachment" in col.lower() and val \
                                    and val.strip():
                                for nm in val.replace("\n", ",").split(","):
                                    nm = nm.strip()
                                    if nm and nm.lower() not in seen:
                                        seen.add(nm.lower())
                                        attach_names.append(nm)
                if drivesweep != "off":
                    if not attach_names:
                        self.output_queue.put("\n[Drive sweep] No attachment "
                            "filename to search for (none entered, and none "
                            "could be auto-detected). Skipping the Drive part.\n")
                    else:
                        # Scope the Drive search to ONLY the mailboxes that
                        # matched the email. The attachment would only be in the
                        # Drive of someone who actually received it, so searching
                        # every mailbox by filename is both slow AND dangerous -
                        # it matches unrelated files that merely share the name,
                        # owned by people (including long-disabled accounts) who
                        # never got the message. Write the affected users to a
                        # CSV and search just those.
                        affected_csv = os.path.join(incident_dir,
                                                    "AffectedUsers.csv")
                        with open(affected_csv, "w", newline="",
                                  encoding="utf-8") as fh:
                            aw = csv.writer(fh)
                            aw.writerow(["user"])
                            for u in sorted(users):
                                aw.writerow([u])
                        drive_scope = ["csvfile", affected_csv + ":user"]
                        self.output_queue.put("\n===== DRIVE SWEEP: SEARCH "
                            "(read-only, only the " + str(len(users))
                            + " mailbox(es) that got the email) =====\nLooking "
                            "for owned Drive copies of: "
                            + ", ".join(attach_names) + "\n")
                        # Escape single quotes for the Drive query, then OR the
                        # names into one filelist query.
                        clauses = ["name = '" + n.replace("'", "\\'") + "'"
                                   for n in attach_names]
                        dquery = " or ".join(clauses)
                        rcd = self._stream_gam(
                            thread_prefix + ["redirect", "csv", drive_match_csv]
                            + drive_scope
                            + ["print", "filelist", "query", dquery,
                               "showownedby", "me", "excludetrashed",
                               "fields", "id,name,owners,size"],
                            "drive attachment search")
                        if rcd == -1:
                            return
                        if os.path.isfile(drive_match_csv):
                            with open(drive_match_csv, newline="",
                                      encoding="utf-8") as fh:
                                for row in csv.DictReader(fh):
                                    owner = (row.get("Owner")
                                             or row.get("User")
                                             or row.get("owners.0.emailAddress")
                                             or "").strip()
                                    fid = (row.get("id") or "").strip()
                                    fname = (row.get("name") or "").strip()
                                    if owner and fid:
                                        drive_matches.append((owner, fid, fname))
                        self.output_queue.put("\nDrive matches: "
                            + str(len(drive_matches)) + " owned file(s). "
                            "Evidence: " + drive_match_csv + "\n")
                        summary_lines.append("Drive attachment matches: "
                            + str(len(drive_matches)))

                # ---- Phase 2: typed-DELETE confirmation -----------------
                confirm_msg = (str(len(hits)) + " message(s) in "
                    + str(len(users)) + " mailbox(es) matched:\n\n" + query)
                if drivesweep != "off":
                    confirm_msg += ("\n\nPLUS " + str(len(drive_matches))
                        + " matching Drive file(s) will be moved to their "
                        "owner's Trash (recoverable).")
                confirm_msg += ("\n\nReview the CSVs in the Incident folder "
                                "first if unsure.")
                ok = self._ask_delete_confirm(confirm_msg)
                if not ok:
                    summary_lines.append("Operator canceled - NO deletions.")
                    self.output_queue.put("\n[canceled at confirmation - "
                                          "evidence kept, nothing deleted]\n")
                    return

                # ---- Phase 3: delete from ONLY the matched mailboxes -----
                # THE SPEEDUP: discovery already recorded which user held which
                # Message-ID (in 'hits'). So write a tiny targets CSV and delete
                # straight from those mailboxes in ONE parallelized pass, instead
                # of re-scanning EVERY mailbox with "all users" for each id. On a
                # large domain this touches only the handful of mailboxes that
                # actually got the message and skips all the rest.
                self.output_queue.put("\n===== PHASE 3: DELETE =====\n")
                lines = []
                pairs = []                       # (user, message-id), de-duped
                seen_pairs = set()
                for row in hits:
                    u = (row.get("User") or "").strip()
                    mid = (row.get("Message-ID") or "").strip()
                    if u and mid and (u, mid) not in seen_pairs:
                        seen_pairs.add((u, mid))
                        pairs.append((u, mid))

                if pairs:
                    # A clean CSV with simple headers (user, msgid) so gam's
                    # ~header substitution is unambiguous (the raw evidence
                    # header 'Message-ID' has a hyphen that ~ref could misread).
                    targets_csv = os.path.join(incident_dir, "DeleteTargets.csv")
                    with open(targets_csv, "w", newline="",
                              encoding="utf-8") as fh:
                        writer = csv.writer(fh)
                        writer.writerow(["user", "msgid"])
                        for u, mid in pairs:
                            writer.writerow([u, mid])
                    matched_boxes = len(set(u for u, _ in pairs))
                    self.output_queue.put(
                        "Deleting " + str(len(pairs)) + " message(s) from the "
                        + str(matched_boxes) + " matched mailbox(es) ONLY - "
                        "every mailbox that did not contain the message is "
                        "skipped.\n")
                    # NOTE: gam uses a SINGLE ~field only for a whole argument
                    # (~user), but DOUBLE ~~field~~ to substitute INSIDE a larger
                    # string, so the message-id must be rfc822msgid:~~msgid~~
                    # (single-tilde here would stay literal and delete nothing).
                    rc = self._stream_gam(
                        thread_prefix + ["csv", targets_csv, "gam", "user",
                            "~user", "delete", "messages", "query",
                            "rfc822msgid:~~msgid~~", "max_to_delete", max_del,
                            "doit"],
                        "delete from matched mailboxes", collect=lines)
                    if rc == -1:
                        summary_lines.append("STOPPED while deleting.")
                        return
                    summary_lines.append("Asked GAM to delete " + str(len(pairs))
                        + " message(s) from " + str(matched_boxes)
                        + " matched mailbox(es); all other mailboxes skipped.")
                    summary_lines.append("Delete targets: " + targets_csv)
                elif msgids:
                    # Have Message-IDs but no per-mailbox mapping: one scoped
                    # delete covering every id at once (still a single pass).
                    q = " OR ".join("rfc822msgid:" + m for m in sorted(msgids))
                    rc = self._stream_gam(
                        thread_prefix + scope_entity
                        + ["delete", "messages", "query", q,
                           "max_to_delete", max_del, "doit"],
                        "delete by message-id", collect=lines)
                    if rc == -1:
                        summary_lines.append("STOPPED while deleting.")
                        return
                    summary_lines.append("Delete by Message-ID: "
                                         + str(len(msgids)) + " id(s).")
                else:
                    rc = self._stream_gam(
                        thread_prefix + scope_entity
                        + ["delete", "messages", "query",
                           query, "max_to_delete", max_del, "doit"],
                        "delete by query", collect=lines)
                    if rc == -1:
                        summary_lines.append("STOPPED while deleting.")
                        return
                    summary_lines.append("Delete by From+Subject query "
                                         "(no Message-IDs available).")
                result = mail_delete_result("".join(lines), pairs)
                self.output_queue.put("\n" + result + "\n")
                summary_lines.append(result)

                # ---- Phase 4: Drive attachment removal (trash, recoverable) --
                if drive_matches:
                    self.output_queue.put("\n===== PHASE 4: TRASH DRIVE "
                        "ATTACHMENT COPIES =====\n")
                    trashed = 0
                    for owner, fid, fname in drive_matches:
                        self.output_queue.put("  trashing \"" + fname
                            + "\" (" + fid + ") owned by " + owner + "\n")
                        rct = self._stream_gam(
                            ["user", owner, "trash", "drivefile", "id:" + fid],
                            "trash drive " + fid)
                        if rct == -1:
                            return
                        if rct == 0:
                            trashed += 1
                    summary_lines.append("Drive files trashed: " + str(trashed)
                        + " of " + str(len(drive_matches)))
                    self.output_queue.put("\nTrashed " + str(trashed) + " of "
                        + str(len(drive_matches)) + " Drive file(s) (in each "
                        "owner's Drive Trash, recoverable ~30 days).\n")

                # ---- Phase 5: audit evidence (read-only reports) --------
                self.output_queue.put("\n===== PHASE 5: AUDIT REPORTS =====\n")
                rc = self._stream_gam(
                    ["redirect", "csv", gmail_csv, "report", "gmail",
                     "user", "all", "start", "-" + days + "d",
                     "event", "delivery",
                     "gmaileventtypes", "7,15/19,28,31,32"],
                    "gmail audit")
                if rc not in (0, -1):
                    # Some editions reject gmaileventtypes; retry plain.
                    rc = self._stream_gam(
                        ["redirect", "csv", gmail_csv, "report", "gmail",
                         "user", "all", "start", "-" + days + "d",
                         "event", "delivery"],
                        "gmail audit fallback")
                if rc == -1:
                    return
                rc = self._stream_gam(
                    ["redirect", "csv", drive_csv, "report", "drive",
                     "user", "all", "start", "-" + days + "d",
                     "event", "download"],
                    "drive audit")
                if rc == -1:
                    return
                summary_lines.append("Audit CSVs: " + gmail_csv
                                     + " and " + drive_csv)
                self.output_queue.put("\n===== WORKFLOW COMPLETE =====\n"
                                      "All evidence in: " + incident_dir + "\n")
            except Exception as exc:
                self.output_queue.put("\nWORKFLOW ERROR: " + str(exc) + "\n")
                self._log("WORKFLOW ERROR: " + str(exc))
                summary_lines.append("ERROR: " + str(exc))
            finally:
                try:
                    with open(summary_txt, "w", encoding="utf-8") as fh:
                        fh.write("\n".join(summary_lines) + "\n")
                except OSError:
                    pass
                self.output_queue.put(None)   # re-enable the Run button

        threading.Thread(target=worker, daemon=True).start()

    def _run_external(self):
        # Launches an interactive script in its OWN console window. Needed
        # because scripts like the Email Cleanup workflow use SET /P
        # prompts and a typed DELETE confirmation - those require a real
        # console with a keyboard, which the GUI output pane is not.
        path = self._collect_values().get("path", "").strip()
        if not path or not os.path.isfile(path):
            messagebox.showerror(APP_NAME, "Workflow script not found:\n" + path)
            return
        if os.name != "nt":
            messagebox.showerror(APP_NAME,
                                 "This workflow launcher is Windows-only.")
            return
        # 'start' opens a new console; 'cmd /k' keeps it open after the
        # script ends so the operator can read the results. The working
        # directory is the script's folder so its Logs\ and Temp\ output
        # lands next to the script as designed.
        subprocess.Popen(["cmd", "/c", "start", "GAM Email Cleanup",
                          "cmd", "/k", path],
                         cwd=os.path.dirname(path))
        self._append_output("\n[launched in new console: " + path + "]\n")
        self._log("LAUNCH EXTERNAL: " + path)

    def _run_interactive(self):
        # Launches an interactive gam command (oauth create/update) in its OWN
        # console window, because it opens a browser for sign-in and shows
        # GAM's scope menu - both need a real console/keyboard, not the
        # captured output pane. The selected Section (gam.cfg section) is applied
        # so you can authorize a specific account.
        display, argv, error = build_command(self.current_task,
                                             self._collect_values())
        if error:
            messagebox.showerror(APP_NAME, error)
            return
        section = self.domain_section or "default"
        # Windows: 'start' opens a new console and 'cmd /k' keeps it open after
        # gam exits. 2.97: macOS (Terminal) and Linux (the desktop's terminal)
        # too - see gam_setup.console_command.
        full = [self.gam_path] + self._domain_prefix() + argv
        command = gam_setup.console_command(full, "GAM OAuth (" + section + ")",
                                            platform.system(), os.environ.get("GAMCFGDIR", ""))
        if not command:
            messagebox.showinfo(APP_NAME, "GAMGUI found no terminal program to open. Run "
                                "this in a terminal:\n\n"
                                + " ".join(quote_if_needed(a) for a in full))
            return
        try:
            subprocess.Popen(command)
        except OSError as exc:
            messagebox.showerror(APP_NAME, "Could not open a terminal window: " + str(exc))
            return
        prefix = " ".join(self._domain_prefix())
        self._append_output("\n[launched in a new console: gam "
                            + (prefix + " " if prefix else "") + display
                            + "]\nComplete the browser sign-in and GAM's scope "
                            "menu in that window.\n")
        self._log("LAUNCH INTERACTIVE [" + section + "]: " + display)

    def _stop(self):
        # Tell a running incident workflow not to start its next phase.
        self.workflow_cancel = True
        proc = self.running_proc
        if proc is None:
            return
        self._log("STOP requested by user")
        try:
            if os.name == "nt":
                # gam runs WITHOUT a shell, but gam can start child
                # processes of its own (e.g. multiprocess CSV runs), and
                # proc.kill() would only end the top process. taskkill with
                # /T kills the whole process TREE (gam + any children); /F
                # forces it.
                subprocess.run(
                    ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                    capture_output=True, creationflags=NO_WINDOW)
            else:
                # macOS/Linux: kill the whole process group created by
                # start_new_session=True in _run().
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            self._append_output("\n[stopped by user]\n")
            self._log("STOPPED by user (process tree killed)")
        except Exception as exc:
            # If the process finished in the meantime the kill can fail;
            # report it instead of pretending the stop worked.
            self._append_output("\n[stop failed: " + str(exc) + "]\n")
            self._log("STOP FAILED: " + str(exc))

    def _poll_output(self):
        # Runs every 100 ms on the UI thread; drains the worker queue.
        # HARDENED: this method must never let an exception escape, because
        #   (1) escaping would skip the reschedule at the bottom and kill the
        #       poll loop for good (output pane goes dead, app looks frozen),
        #       and (2) a confirm dialog that failed WITHOUT releasing its
        #       event would deadlock the waiting worker thread. So the confirm
        #       branch always sets its event (finally), and the whole body is
        #       wrapped so the reschedule always happens (finally).
        try:
            while True:
                try:
                    line = self.output_queue.get_nowait()
                except queue.Empty:
                    break
                if line is None:
                    self.run_button.config(state="normal")
                    self._secret_output = False   # next command logs normally
                    self._private_log = False     # 2.90: a private workflow ended
                elif callable(line):
                    # A worker thread asking for UI work (e.g. the macOS /
                    # Linux updater): run it here, on the UI thread, because
                    # tkinter must not be called from other threads.
                    line()
                elif isinstance(line, tuple) and line[0] == "confirm":
                    # Workflow worker is blocked waiting for this answer;
                    # dialogs must run here on the UI thread. A 5th tuple
                    # element (keyword) sets which word must be typed;
                    # older 4-element requests default to DELETE.
                    _tag, summary, event, result = line[0], line[1], line[2], line[3]
                    keyword = line[4] if len(line) > 4 else "DELETE"
                    try:
                        answer = simpledialog.askstring(
                            APP_NAME + " - CONFIRM " + keyword,
                            summary + "\n\nType " + keyword + " to proceed "
                            "(anything else cancels):",
                            parent=self)
                        result["ok"] = (answer == keyword)
                    finally:
                        event.set()   # ALWAYS release the worker thread
                else:
                    self._append_output(line)
        except Exception as exc:
            # Never let a UI-thread error kill the poll loop.
            try:
                self._log("POLL ERROR: " + str(exc))
            except Exception:
                pass
        finally:
            self.after(100, self._poll_output)   # always reschedule

    def _append_output(self, text):
        self.output_box.insert("end", text)
        self.output_box.see("end")
        # Mirror everything into the session log for troubleshooting, with
        # any password value masked (see redact_secrets) - EXCEPT while a
        # command that prints backup codes is running (see _run).
        # 2.90: nor while a private workflow runs (see _workflow_run_line) -
        # its screen output names the requestor and the people searched.
        if getattr(self, "_secret_output", False) or getattr(self, "_private_log", False):
            return
        try:
            with open(self.log_path, "a", encoding="utf-8") as handle:
                handle.write(redact_secrets(text))
        except OSError:
            pass                      # never let logging crash the UI

    def _log(self, message):
        stamp = datetime.datetime.now().strftime("%m-%d-%Y %H:%M:%S")
        try:
            with open(self.log_path, "a", encoding="utf-8") as handle:
                # redact_secrets masks any password value before it hits disk.
                handle.write("[" + stamp + "] " + redact_secrets(message) + "\n")
        except OSError:
            pass

    # ---- settings -----------------------------------------------------------
    def _save_setting(self, key, value):
        # Stores one [gamgui] value in gamgui.ini. A write failure (read-only
        # folder, full disk) is reported instead of crashing the window; the
        # setting still applies for this session.
        if not self.config_parser.has_section("gamgui"):
            self.config_parser.add_section("gamgui")
        self.config_parser.set("gamgui", key, value)
        try:
            with open(INI_PATH, "w", encoding="utf-8") as handle:
                self.config_parser.write(handle)
        except OSError as exc:
            messagebox.showerror(APP_NAME, "Could not save the setting to "
                                 + INI_PATH + ":\n" + str(exc)
                                 + "\n\nIt applies until GAMGUI is closed.")

    def _update_path_label(self):
        # Top-bar summary: which gam runs, and which gam.cfg it reads (and
        # why - GAMGUI setting, GAMCFGDIR, or GAM's default ~/.gam).
        folder, source = self._effective_cfg_dir()
        account = getattr(self, "_gam_account", "")
        version = getattr(self, "_gam_version", "")
        self.path_label.config(
            text="gam: " + (self.gam_path or "(not found)")
            + (" (GAM " + version + ")" if version else "")
            + "    gam.cfg: " + os.path.join(folder, "gam.cfg")
            + " (" + source + ")"
            + ("    signs in as: " + account if account else ""))

    def _refresh_gam_account(self):
        # Shows WHICH Google account GAM signs in as (2.65). Two configs can
        # look alike but use different credentials - e.g. a per-admin
        # gam.cfg that signs in as you instead of a shared GAM account, which
        # changes where Drive uploads land and who gets emailed. Runs
        # 'gam [select <section>] oauth info' in the background (it asks
        # Google, so it can take a second) and reads the admin address.
        self._account_seq = getattr(self, "_account_seq", 0) + 1
        seq = self._account_seq
        if not self.gam_path:
            return
        self._gam_account = "(checking...)"
        self._update_path_label()
        argv = [self.gam_path] + self._domain_prefix() + ["oauth", "info"]

        gam_only = [self.gam_path, "version"]

        def worker():
            account = "(unknown - see Diagnostics > OAuth info)"
            # 2.70: the installed GAM version too (for the status line and
            # the "needs a newer GAM" check before a run). 'gam version'
            # reads local files only; its first line is "GAM 7.48.14 - ...".
            version = ""
            line = ""
            try:
                first = subprocess.run(gam_only, capture_output=True, text=True,
                                       encoding="utf-8", errors="replace",
                                       timeout=60, creationflags=NO_WINDOW).stdout
                found = re.search(r"^GAM (\d+\.\d+(?:\.\d+)?).*$", first or "", re.M)
                if found:
                    version = found.group(1)
                    # 2.88: "... - pyinstaller" (installer / zip / archive)
                    # or "... - pythonsource" (pip / source) - see gam_install.
                    line = found.group(0)
            except Exception:
                pass
            oauth = ("error", "")
            try:
                done = subprocess.run(argv, capture_output=True, text=True,
                                      encoding="utf-8", errors="replace",
                                      timeout=60, creationflags=NO_WINDOW)
                out = (done.stdout or "") + (getattr(done, "stderr", "") or "")
                found = re.search(r"Google Workspace Admin:\s*(\S+@\S+)", out)
                if found:
                    account = found.group(1)
                # 2.97: no admin sign-in yet -> the Set up GAM window offers it.
                oauth = gam_setup.oauth_state(done.returncode, out)
                if oauth[0] == "missing":
                    account = "(not authorized yet - Settings > Set up GAM)"
            except Exception:
                pass

            def show():
                if seq == self._account_seq:     # ignore an older, slower check
                    self._gam_oauth = oauth
                    # 2.97: once per session, open Set up GAM when GAM has
                    # no admin sign-in (a network error is NOT a reason).
                    if oauth[0] == "missing" and not getattr(self, "_setup_offered", False):
                        self._setup_offered = True
                        self._open_gam_setup(reason="GAM is installed but not "
                                             "authorized for an admin account yet.")
                    self._gam_account = account
                    if version:
                        self._gam_version = version
                        self._gam_version_line = line
                    self._update_path_label()
                    self._log("GAM signs in as: " + account
                              + (" (GAM " + version + ")" if version else ""))
                    # 2.88: the startup GAM check was waiting for the version.
                    if version and getattr(self, "_gam_check_waiting", False):
                        self._gam_check_waiting = False
                        self._maybe_check_gam_update()
            self.output_queue.put(show)

        threading.Thread(target=worker, daemon=True).start()

    # ---- 2.97: "Set up GAM" window - install GAM, create its project, authorize -
    # Gabe 10-27-2026: install GAM7 and run 'gam oauth create/update' from a
    # pop-up that only appears when needed (no GAM, no admin sign-in, or a
    # command that failed because of the sign-in). The facts are in
    # gam_setup.py; steps 2-4 run in their own terminal window because they
    # open a browser and ask questions.
    def _offer_gam_setup(self):
        # After a command failed with a sign-in / project error: ask once per
        # session (a CSV run could fail the same way on every row).
        if getattr(self, "_setup_error_offered", False):
            return
        self._setup_error_offered = True
        if messagebox.askyesno(APP_NAME, "That looks like a GAM sign-in or project "
                               "problem.\n\nOpen Set up GAM (authorize the admin, add "
                               "scopes, check the service account)?"):
            self._open_gam_setup()

    def _open_gam_setup(self, reason=""):
        win = getattr(self, "_setup_win", None)
        if win is not None and win.winfo_exists():
            win.deiconify()
            win.lift()
            self._setup_check()
            return
        win = tk.Toplevel(self)
        self._setup_win = win
        win.title(APP_NAME + " - Set up GAM")
        win.transient(self)
        body = ttk.Frame(win, padding=10)
        body.pack(fill="both", expand=True)
        if reason:
            ttk.Label(body, text=reason, foreground="#b3261e",
                      wraplength=600, justify="left").pack(anchor="w", pady=(0, 6))
        ttk.Label(body, wraplength=600, justify="left", text=(
            "GAM's first-time setup, in GAM's own order. Steps 2-4 open their own "
            "window and a web browser: finish there, then click Check again.")
            ).pack(anchor="w")
        self._setup_status = {}

        def row(number, title, buttons):
            box = ttk.LabelFrame(body, text="%d. %s" % (number, title), padding=6)
            box.pack(fill="x", pady=4)
            status = ttk.Label(box, text="(checking...)", wraplength=580, justify="left")
            status.pack(anchor="w")
            line = ttk.Frame(box)
            line.pack(anchor="w", pady=(4, 0))
            for text, command in buttons:
                ttk.Button(line, text=text, command=command).pack(side="left", padx=(0, 6))
            return status, line

        self._setup_status["install"], _ = row(1, "GAM7", [
            ("Install GAM7...", self._setup_install), ("Locate gam...", self._locate_gam)])
        self._setup_status["project"], _ = row(2, "Google Cloud project and service account", [
            ("Create project (gam create project)", lambda: self._setup_launch("project"))])
        self._setup_status["admin"], line = row(3, "Admin sign-in", [
            ("Authorize admin (gam oauth create)", lambda: self._setup_launch("admin")),
            ("Add or remove scopes (gam oauth update)", lambda: self._setup_launch("scopes"))])
        ttk.Label(line, text="Admin email:").pack(side="left", padx=(6, 4))
        self._setup_admin_var = tk.StringVar()
        ttk.Entry(line, textvariable=self._setup_admin_var, width=30).pack(side="left")
        self._setup_status["serviceaccount"], line = row(
            4, "Access to users' data (service account)", [
                ("Check service account", lambda: self._setup_launch("serviceaccount"))])
        ttk.Label(line, text="A regular (non-admin) user's email:").pack(side="left", padx=(6, 4))
        self._setup_user_var = tk.StringVar()
        ttk.Entry(line, textvariable=self._setup_user_var, width=30).pack(side="left")
        self._setup_status["serviceaccount"].config(text=(
            "Checks that GAM's service account may work with users' Gmail, Drive and "
            "Calendar. If it is not approved yet, GAM prints an Admin console link a "
            "super admin opens to approve it."))
        self._setup_folder = ttk.Label(body, text="", wraplength=600, justify="left")
        self._setup_folder.pack(anchor="w", pady=(6, 0))
        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Close", command=win.destroy).pack(side="right")
        ttk.Button(buttons, text="Check again", command=self._setup_check).pack(side="right", padx=6)
        self._setup_check()

    def _setup_set(self, key, text):
        label = getattr(self, "_setup_status", {}).get(key)
        win = getattr(self, "_setup_win", None)
        if label is not None and win is not None and win.winfo_exists():
            label.config(text=text)

    def _setup_check(self):
        # Reads GAM's version, its admin sign-in ('gam [select] oauth info')
        # and the project files - in the background - then fills the window.
        folder, source = self._effective_cfg_dir()
        section = self.domain_section or ""
        self._setup_folder.config(text="GAM config folder: %s (%s)%s" % (
            folder, source, "    Section: " + section if section else ""))
        for key in ("install", "project", "admin"):
            self._setup_set(key, "(checking...)")
        gam = self.gam_path
        prefix = self._domain_prefix()

        def worker():
            version, oauth = "", ("error", "")
            if gam:
                try:
                    first = subprocess.run([gam, "version"], capture_output=True, text=True,
                                           encoding="utf-8", errors="replace", timeout=60,
                                           creationflags=NO_WINDOW).stdout
                    found = re.search(r"^GAM (\d+\.\d+(?:\.\d+)?)", first or "", re.M)
                    version = found.group(1) if found else ""
                    done = subprocess.run([gam] + prefix + ["oauth", "info"],
                                          capture_output=True, text=True, encoding="utf-8",
                                          errors="replace", timeout=90, creationflags=NO_WINDOW)
                    oauth = gam_setup.oauth_state(done.returncode, (done.stdout or "")
                                                  + (getattr(done, "stderr", "") or ""))
                except Exception as exc:
                    oauth = ("error", str(exc))
            files = gam_setup.project_files(folder)
            self.output_queue.put(lambda: self._setup_show(gam, version, oauth, files, folder))
        threading.Thread(target=worker, daemon=True).start()

    def _setup_show(self, gam, version, oauth, files, folder):
        if gam and version:
            self._setup_set("install", "Installed: GAM %s  (%s)" % (version, gam))
        elif gam:
            self._setup_set("install", "Found %s, but it did not answer 'gam version' - "
                            "Install GAM7 or Locate gam..." % gam)
        else:
            self._setup_set("install", "GAM was not found on this computer. Install GAM7, "
                            "or Locate gam... if it is somewhere GAMGUI did not look.")
        missing = [name for name, there in files.items() if not there]
        if not missing:
            self._setup_set("project", "Found client_secrets.json and oauth2service.json "
                            "in the GAM config folder.")
        else:
            self._setup_set("project", "Not found in %s: %s. On a new GAM, create the "
                            "project first (it makes both files). If gam.cfg keeps them "
                            "somewhere else, this step is already done."
                            % (folder, ", ".join(missing)))
        state, detail = oauth
        if state == "ok":
            self._setup_set("admin", "GAM signs in as %s. Run oauth update to add a "
                            "service (scope) a task needs." % detail)
            if not self._setup_admin_var.get().strip():
                self._setup_admin_var.set(detail)
        elif state == "missing":
            self._setup_set("admin", "No admin is authorized yet. Type the admin's email "
                            "and click Authorize admin.")
        elif gam:
            self._setup_set("admin", "Could not check the sign-in: %s" % (detail or "no answer"))
        else:
            self._setup_set("admin", "Install GAM first.")

    def _setup_install(self):
        # Step 1: download GAM's newest release (Windows: its installer,
        # SHA-256 checked; macOS / Linux: GAM's install script) after asking.
        if self._gam_busy():
            messagebox.showinfo(APP_NAME, "A command is running - install GAM when it "
                                "has finished.", parent=self._setup_win)
            return
        self._setup_set("install", "Asking GitHub for GAM's newest version...")

        def worker():
            release, err = {}, ""
            try:
                request = urllib.request.Request(
                    gam_install.GAM_LATEST_API,
                    headers={"User-Agent": "GAMGUI-GAM-Setup",
                             "Accept": "application/vnd.github+json"})
                with urllib.request.urlopen(request, timeout=20) as response:
                    release = json.loads(response.read().decode("utf-8"))
            except Exception as exc:
                err = str(exc)
            self.output_queue.put(lambda: self._setup_install_ask(release, err))
        threading.Thread(target=worker, daemon=True).start()

    def _setup_install_ask(self, release, err):
        parent = getattr(self, "_setup_win", None) or self
        tag = gam_install.release_version(release)
        if err or not tag:
            self._setup_set("install", "Could not ask GitHub for GAM's newest version: "
                            + (err or "no release found"))
            return
        lines, problem = gam_setup.install_plan(release, platform.system(), platform.machine())
        if problem:
            self._setup_set("install", problem)
            if messagebox.askyesno(APP_NAME, problem + "\n\nOpen GAM's Releases page?",
                                   parent=parent):
                webbrowser.open(gam_install.GAM_RELEASES_URL)
            return
        if not messagebox.askyesno(APP_NAME + " - Install GAM7", (
                "Install GAM %s?%s\n\nGAMGUI will:\n" % (
                    tag, ("\n\n(This replaces nothing: GAMGUI now uses " + self.gam_path
                          + ".)") if self.gam_path else "")
                + "".join("  - " + s + "\n" for s in lines)), parent=parent):
            self._setup_set("install", "Not installed.")
            return
        put = self.output_queue.put
        self._gam_update_running = True
        self.run_button.config(state="disabled")
        self._setup_set("install", "Installing GAM %s - see the output pane..." % tag)
        put("\n===== INSTALL GAM %s =====\n" % tag)
        self._log("GAM INSTALL: %s" % tag)

        def worker():
            gam = ""
            try:
                gam = gam_setup.perform_install(release, platform.system(),
                                                platform.machine(), put,
                                                creationflags=NO_WINDOW)
                put("\nGAM is installed: %s\n" % gam)
                self._log("GAM INSTALL: finished - " + gam)
            except Exception as exc:
                put("\nGAM was NOT installed: " + str(exc) + "\n")
                self._log("GAM INSTALL FAILED: " + str(exc))
            finally:
                self._gam_update_running = False
                put(None)                                   # re-enable Run
                put(lambda: self._setup_installed(gam))
        threading.Thread(target=worker, daemon=True).start()

    def _setup_installed(self, gam):
        if gam:
            self.gam_path = gam
            self._save_setting("gam_path", gam)
            self._update_path_label()
            self.domain_combo.config(values=self._domain_choices())
            self._refresh_gam_account()
        if getattr(self, "_setup_win", None) is not None and self._setup_win.winfo_exists():
            self._setup_check()

    def _setup_launch(self, step):
        # Steps 2-4 in their own terminal window (browser sign-in, GAM's
        # questions and scope menu need a real keyboard).
        parent = getattr(self, "_setup_win", None) or self
        if not self.gam_path:
            messagebox.showinfo(APP_NAME, "Install GAM first (step 1).", parent=parent)
            return
        admin = self._setup_admin_var.get().strip()
        user = self._setup_user_var.get().strip()
        if admin and not EMAIL_NO_QUOTES.fullmatch(admin):
            messagebox.showerror(APP_NAME, "The admin email does not look like an email "
                                 "address.", parent=parent)
            return
        if step == "serviceaccount" and not EMAIL_NO_QUOTES.fullmatch(user):
            messagebox.showerror(APP_NAME, "Type a REGULAR (non-admin) user's email address "
                                 "- GAM checks its access to that user's data.", parent=parent)
            return
        argv = [self.gam_path] + self._domain_prefix() + gam_setup.step_argv(step, admin, user)
        section = self.domain_section or "default"
        command = gam_setup.console_command(argv, "GAM setup (" + section + ")",
                                            platform.system(), os.environ.get("GAMCFGDIR", ""))
        shown = " ".join(quote_if_needed(a) for a in argv)
        if not command:
            messagebox.showinfo(APP_NAME, "GAMGUI found no terminal program to open. Run "
                                "this in a terminal:\n\n" + shown, parent=parent)
            return
        try:
            subprocess.Popen(command)
        except OSError as exc:
            messagebox.showerror(APP_NAME, "Could not open a terminal window: %s\n\nRun "
                                 "this in a terminal:\n\n%s" % (exc, shown), parent=parent)
            return
        self._append_output("\n[Set up GAM - launched in its own window: " + shown + "]\n"
                            "Finish there (browser sign-in, GAM's questions), then click "
                            "Check again in Set up GAM.\n")
        self._log("SETUP LAUNCH [" + section + "]: " + " ".join(argv[1:]))

    # ---- 2.86: GAM as a Python library ('pip install gam7') -------------------
    def _python_for_pip(self):
        # The Python pip runs with: the one running GAMGUI (from source or a
        # pip install) - or, for the built app (no Python inside it), one
        # found on the PATH. "" when there is none.
        if not getattr(sys, "frozen", False):
            exe = sys.executable
            # The no-console 'pythonw' cannot show pip's progress.
            if os.path.basename(exe).lower() == "pythonw.exe":
                console = os.path.join(os.path.dirname(exe), "python.exe")
                exe = console if os.path.isfile(console) else exe
            return exe
        for name in (["py"] if os.name == "nt" else []) + ["python3", "python"]:
            hit = shutil.which(name)
            if hit:
                return hit
        return ""

    def _install_gam_pip(self, ask=True):
        # Installs or updates GAM as a Python library (GAM wiki: Install GAM
        # as Python Library) - 'python -m pip install --upgrade gam7' - then
        # offers to use its 'gam' command. GAM 7 needs Python 3.10 or newer.
        # ask False (2.88): 'Update GAM' already asked.
        python = self._python_for_pip()
        if not python:
            messagebox.showinfo(APP_NAME, (
                "GAM as a Python library needs Python 3.10 or newer, and none "
                "was found on this computer.\n\nInstall Python from python.org "
                "(tick 'Add python.exe to PATH'), then try again."))
            return
        command = [python, "-m", "pip", "install", "--upgrade", "gam7"]
        if ask and not messagebox.askyesno(APP_NAME + " - GAM as a Python library", (
                "Install or update GAM as a Python library?\n\n"
                + " ".join(quote_if_needed(a) for a in command) + "\n\nThis "
                "downloads GAM from PyPI (the Python package index). Afterwards "
                "GAMGUI can use its 'gam' command.")):
            return
        self.run_button.config(state="disabled")
        put = self.output_queue.put
        put("\n===== GAM AS A PYTHON LIBRARY =====\n")

        def worker():
            found = ""
            try:
                version = subprocess.run(
                    [python, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                    capture_output=True, text=True, timeout=60,
                    creationflags=NO_WINDOW).stdout.strip()
                if self._version_tuple(version or "0") < (3, 10):
                    put("Python " + (version or "?") + " was found (" + python + ") - "
                        "GAM 7 needs Python 3.10 or newer. Nothing was installed.\n")
                    return
                put("> " + " ".join(quote_if_needed(a) for a in command) + "\n")
                self._log("PIP: " + repr(command))
                proc = subprocess.Popen(command, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True,
                                        encoding="utf-8", errors="replace",
                                        creationflags=NO_WINDOW)
                for line in proc.stdout:
                    put(line)
                proc.wait()
                if proc.returncode != 0:
                    put("\npip stopped with exit code %d - see the lines above.\n"
                        % proc.returncode)
                    return
                # Where pip put the 'gam' command for THAT Python.
                where = subprocess.run([python, "-c", (
                    "import sysconfig, json\n"
                    "out = [sysconfig.get_path('scripts')]\n"
                    "try:\n"
                    "    out.append(sysconfig.get_path('scripts', "
                    "sysconfig.get_preferred_scheme('user')))\n"
                    "except Exception:\n"
                    "    pass\n"
                    "print(json.dumps(out))")], capture_output=True, text=True,
                    timeout=60, creationflags=NO_WINDOW).stdout
                for folder in json.loads(where or "[]"):
                    for name in ("gam.exe", "gam"):
                        candidate = os.path.join(folder or "", name)
                        if folder and os.path.isfile(candidate):
                            found = found or candidate
                put("\nDone." + (" GAM's command: " + found if found else
                                 " (its 'gam' command was not found)") + "\n")
            except Exception as exc:
                put("\nERROR: " + str(exc) + "\n")
            finally:
                put(None)                                 # re-enable Run
                if found:
                    put(lambda: self._offer_gam_path(found))
        threading.Thread(target=worker, daemon=True).start()

    def _offer_gam_path(self, path):
        if os.path.normcase(path) == os.path.normcase(self.gam_path or ""):
            return
        if messagebox.askyesno(APP_NAME, "Use the GAM installed as a Python "
                               "library?\n\n" + path + "\n\n(Now: "
                               + (self.gam_path or "no gam") + ")"):
            self.gam_path = path
            self._save_setting("gam_path", path)
            self._update_path_label()
            self.domain_combo.config(values=self._domain_choices())
            self._refresh_gam_account()

    # ---- 2.88: update GAM itself, the way it was installed ---------------------
    # Gabe 10-13-2026: find out how GAM was installed (Windows installer, zip,
    # pip, macOS / Linux) and offer to update it the same way. The facts and
    # the file-level work are in gam_install.py.
    def _gam_busy(self):
        # Never swap GAM while a command or workflow is using it.
        return (self.running_proc is not None or self._gam_update_running
                or str(self.run_button.cget("state")) == "disabled")

    def _toggle_check_gam_updates(self):
        self.check_gam_updates = bool(self.check_gam_updates_var.get())
        self._save_setting("check_gam_updates", str(self.check_gam_updates).lower())

    def _toggle_auto_install(self):
        # 3.04: 'Install updates automatically'. It acts on the startup
        # checks, so switching it on switches both of them on too.
        self.auto_install_updates = bool(self.auto_install_var.get())
        self._save_setting("auto_install_updates", str(self.auto_install_updates).lower())
        if self.auto_install_updates:
            for name in ("check_updates", "check_gam_updates"):
                setattr(self, name, True)
                getattr(self, name + "_var").set(True)
                self._save_setting(name, "true")
            self._log("Install updates automatically: on")
        else:
            self._log("Install updates automatically: off")

    def _check_silent_update_result(self):
        # 3.04: an automatic update records the version it went for. If this
        # copy is still older, it did not finish: say so once, and ask before
        # trying that version again (so a failing update can never loop).
        pending = self.config_parser.get("gamgui", "silent_update_pending", fallback="")
        if not pending:
            return
        self._save_setting("silent_update_pending", "")
        if self._version_tuple(APP_VERSION) >= self._version_tuple(pending):
            self._log("Automatic update to " + pending + " finished.")
            return
        self._save_setting("silent_update_failed", pending)
        self._log("Automatic update to " + pending + " did not finish (still "
                  + APP_VERSION + ").")
        # 12-10-2026: the updater logs next to this copy's own logs (LOG_DIR):
        # the portable folder for a portable copy, %LOCALAPPDATA% for the
        # installed one (an administrator update no longer writes into a
        # folder other users can change).
        where = os.path.join(LOG_DIR, "GAMGUI-Update.log"
                             if sys.platform == "win32" else "gamgui-update.log")
        self.after(800, lambda: messagebox.showwarning(
            APP_NAME + " - Automatic update",
            "The automatic update to " + pending + " did not finish, so this is still "
            + APP_VERSION + ".\n\nDetails: " + where + "\n\n" + APP_NAME
            + " will ask before trying " + pending + " again."))

    def _silent_update_blocker(self, tag):
        # 3.04: "" when this copy can update itself with no question.
        import platform
        system = platform.system()
        pip = pip_installed()
        posix_kind, exe_install, updater_present = "", False, True
        if system == "Windows":
            appdir = app_dir()
            reg = registry_exe_install()
            exe_install = bool(reg and _same_path(appdir, reg.get("location", "")))
            updater_present = os.path.isfile(os.path.join(appdir, "updategamgui.ps1"))
        elif not pip:
            posix_kind, _target = gam_update.install_kind(
                system, sys.executable, getattr(sys, "frozen", False),
                lambda path: os.access(path, os.W_OK))
        return gam_update.silent_update_blocker(
            system, getattr(sys, "frozen", False), pip, self._gam_busy(), exe_install,
            updater_present, posix_kind,
            self.config_parser.get("gamgui", "silent_update_failed", fallback=""), tag)

    def _silent_self_update(self, tag):
        # 3.04: the update with no question. Windows: the bundled updater,
        # hidden (-Quiet), waits for GAMGUI to close, updates the portable copy
        # and reopens it (-Launch; it reopens the old copy if the update fails).
        # macOS / Linux: the same built-in updater as after a yes.
        self._save_setting("silent_update_pending", tag)
        self._log("Automatic update: " + APP_VERSION + " -> " + tag
                  + " ('Install updates automatically' is on - no question)")
        if sys.platform != "win32":
            self._self_update_posix(tag)
            return
        appdir = app_dir()
        updater = os.path.join(appdir, "updategamgui.ps1")
        inner = ("Start-Sleep -Seconds 3; & '" + updater.replace("'", "''")
                 + "' -InstallType zip -InstallRoot '" + appdir.replace("'", "''")
                 + "' -Quiet -Launch")
        try:
            subprocess.Popen(
                ["powershell", "-ExecutionPolicy", "Bypass", "-NoProfile",
                 "-WindowStyle", "Hidden", "-Command", inner],
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        except Exception as exc:
            self._log("Automatic update could not start: " + str(exc))
            self._save_setting("silent_update_pending", "")
            self._prompt_update(tag)
            return
        self._update_in_progress = True
        self.destroy()

    def _startup_gam_check(self):
        # Runs right after GAMGUI's own startup update check (so the two
        # questions never pop up together). Waits for GAM's version if it
        # has not been read yet.
        if not self.check_gam_updates or self._update_in_progress:
            return
        if getattr(self, "_gam_version", ""):
            self._maybe_check_gam_update()
        else:
            self._gam_check_waiting = True

    def _maybe_check_gam_update(self):
        # The quiet daily check, once GAM's version is known.
        if not self.check_gam_updates:
            return
        today = datetime.date.today().strftime("%m-%d-%Y")
        if self.config_parser.get("gamgui", "gam_update_checked", fallback="") == today:
            return
        self._save_setting("gam_update_checked", today)
        self._check_gam_update(auto=True)

    def _check_gam_update(self, auto):
        # Asks GitHub for GAM's newest release (background thread); the answer
        # goes to _on_gam_release. auto = the quiet daily check: say nothing
        # unless there is a newer GAM the person has not already said no to.
        if not self.gam_path:
            if not auto:
                messagebox.showinfo(APP_NAME, "GAMGUI has not found gam yet - use "
                                    "Settings > Locate gam... first.")
            return

        def worker():
            release, err = {}, ""
            try:
                request = urllib.request.Request(
                    gam_install.GAM_LATEST_API,
                    headers={"User-Agent": "GAMGUI-GAM-Update-Check",
                             "Accept": "application/vnd.github+json"})
                with urllib.request.urlopen(request, timeout=20) as response:
                    release = json.loads(response.read().decode("utf-8"))
            except Exception as exc:
                err = str(exc)
            # Back on the UI thread through the output queue (safe even if
            # the window closed meanwhile, unlike self.after from a thread).
            self.output_queue.put(lambda: self._on_gam_release(release, err, auto))
        threading.Thread(target=worker, daemon=True).start()

    def _gam_install_info(self):
        return gam_install.detect(
            self.gam_path, getattr(self, "_gam_version_line", ""), platform.system(),
            gam_install.windows_uninstall_entries() if os.name == "nt" else [],
            python_scripts_dirs())

    def _on_gam_release(self, release, err, auto):
        tag = gam_install.release_version(release)
        have = getattr(self, "_gam_version", "")
        if err or not tag:
            self._log("GAM update check failed: " + (err or "no release tag"))
            if not auto:
                messagebox.showwarning(APP_NAME, "Could not ask GitHub for GAM's "
                                       "newest version:\n" + (err or "no release tag"))
            return
        newer = version_tuple(tag) > version_tuple(have)
        self._log("GAM update check: installed %s, newest %s" % (have or "?", tag))
        if not newer:
            if not auto:
                messagebox.showinfo(APP_NAME, "GAM is up to date (%s)." % (have or tag))
            return
        if auto and self.config_parser.get("gamgui", "gam_update_skip", fallback="") == tag:
            return
        info = self._gam_install_info()
        steps, problem = gam_install.update_steps(info, release, platform.machine(),
                                                  self._python_for_pip())
        # 3.04: 'Install updates automatically' - GAM too, where no
        # administrator prompt is needed (gam_install.silent_update_ok).
        if (auto and getattr(self, "auto_install_updates", False) and not problem
                and not self._gam_busy()
                and gam_install.silent_update_ok(info)):
            self._log("Automatic GAM update: %s -> %s (%s)" % (have or "?", tag, info["kind"]))
            self._update_gam(info, release, tag)
            return
        text = ("GAM %s is out (this computer has GAM %s).\n\nGAM here was installed "
                "with %s:\n  %s\n\n" % (tag, have or "?", info["label"], self.gam_path))
        if problem:
            if messagebox.askyesno(APP_NAME + " - New GAM version", text + problem
                                   + "\n\nOpen GAM's Releases page?"):
                webbrowser.open(gam_install.GAM_RELEASES_URL)
            elif auto:
                self._save_setting("gam_update_skip", tag)
            return
        text += ("Update it the same way now? GAMGUI will:\n"
                 + "".join("  - " + s + "\n" for s in steps)
                 + "\nWhat changed: " + gam_install.GAM_RELEASES_URL
                 + ("\n\n(No = do not ask again for GAM %s.)" % tag if auto else ""))
        if not messagebox.askyesno(APP_NAME + " - New GAM version", text):
            if auto:
                self._save_setting("gam_update_skip", tag)
            return
        if self._gam_busy():
            messagebox.showinfo(APP_NAME, "A command is running - update GAM when it "
                                "has finished (Settings > Update GAM...).")
            return
        self._update_gam(info, release, tag)

    def _update_gam(self, info, release, tag):
        kind = info["kind"]
        if kind == "pip":
            self._install_gam_pip(ask=False)
            return
        put = self.output_queue.put
        self._gam_update_running = True
        self.run_button.config(state="disabled")
        put("\n===== UPDATE GAM to %s (%s) =====\n" % (tag, info["label"]))
        self._log("GAM UPDATE: %s -> %s via %s (%s)" % (
            getattr(self, "_gam_version", "?"), tag, kind, self.gam_path))

        def worker():
            # The download / SHA-256 check / install is gam_install.perform_update
            # (the browser version runs the same code).
            try:
                gam_install.perform_update(info, release, platform.machine(), put,
                                           creationflags=NO_WINDOW)
                put("\nDone - checking the GAM version...\n")
                self._log("GAM UPDATE: finished")
            except Exception as exc:
                put("\nGAM was NOT updated: " + str(exc) + "\n")
                self._log("GAM UPDATE FAILED: " + str(exc))
            finally:
                self._gam_update_running = False
                put(None)                                   # re-enable Run
                put(self._gam_moved_check)                  # 3.11: GAM may have moved
                put(self._refresh_gam_account)              # shows the new version
        threading.Thread(target=worker, daemon=True).start()

    def _gam_moved_check(self):
        # 3.11: GAM's Windows installer may MOVE GAM when it updates it (GAM
        # issue #2091: C:\GAM7 -> C:\Program Files\GAM7). If the gam GAMGUI
        # uses is gone, find it again (find_gam) and save the new place.
        if self.gam_path and os.path.isfile(self.gam_path):
            return
        found = find_gam("")
        if not found:
            self.output_queue.put("GAM is no longer at %s - use Locate gam... to "
                                  "point GAMGUI at it.\n" % self.gam_path)
            return
        self.output_queue.put("GAM is now at %s - GAMGUI uses it from now on.\n" % found)
        self._log("gam path set to %s (GAM moved by its installer)" % found)
        self.gam_path = found
        self._save_setting("gam_path", found)
        self._update_path_label()
        self.domain_combo.config(values=self._domain_choices())

    def _locate_gam(self):
        # Pick the gam program itself. On macOS/Linux the file is just "gam"
        # (no extension); a Tk extension filter could grey it out, so those
        # systems show all files. On a Mac, GAM7's default is ~/bin/gam7/gam.
        if os.name == "nt":
            types = [("gam executable", "gam.exe"), ("All files", "*.*")]
            # 3.11: GAM's folder - Program Files\GAM7 or C:\GAM7 (GAM #2091).
            folders = [os.path.dirname(p) for p in gam_setup.windows_gam_candidates()]
            start = next((f for f in folders if os.path.isdir(f)), None)
        else:
            types = [("All files", "*")]
            start = os.path.join(os.path.expanduser("~"), "bin", "gam7")
            if not os.path.isdir(start):
                start = os.path.expanduser("~")
        if self.gam_path:
            start = os.path.dirname(self.gam_path)
        path = filedialog.askopenfilename(
            title="Locate gam.exe" if os.name == "nt" else "Locate gam",
            initialdir=start, filetypes=types)
        if path:
            self.gam_path = path
            self._save_setting("gam_path", path)
            self._update_path_label()
            # gam.cfg may live next to a newly chosen gam - refresh Domains.
            self.domain_combo.config(values=self._domain_choices())
            self._log("gam path set to " + path)
            self._refresh_gam_account()

    # ---- GAM config folder (where gam.cfg lives) ----------------------------
    def _apply_gam_cfg_dir(self):
        # Every gam GAMGUI starts (commands, workflows, the OAuth window)
        # inherits this process's environment, so setting GAMCFGDIR here is
        # what points them all at the chosen folder. With the setting blank,
        # the value GAMGUI was started with (if any) is put back.
        if self.gam_cfg_dir:
            os.environ["GAMCFGDIR"] = self.gam_cfg_dir
        elif ORIGINAL_GAMCFGDIR:
            os.environ["GAMCFGDIR"] = ORIGINAL_GAMCFGDIR
        else:
            os.environ.pop("GAMCFGDIR", None)

    def _effective_cfg_dir(self):
        # (folder, reason) - the folder gam will read gam.cfg from, in GAM's
        # own order: GAMCFGDIR if set (GAMGUI's setting sets it), else ~/.gam.
        if self.gam_cfg_dir:
            return self.gam_cfg_dir, "GAMGUI setting"
        if ORIGINAL_GAMCFGDIR:
            return os.path.expanduser(ORIGINAL_GAMCFGDIR), "GAMCFGDIR"
        return os.path.join(os.path.expanduser("~"), ".gam"), "GAM default"

    def _choose_cfg_dir(self):
        # "Locate gam.cfg..." (suggested by GAM developer Ross Scroggs): pick
        # the gam.cfg FILE itself. GAM is then pointed at the folder that
        # holds it (GAMCFGDIR), because GAM always reads a file named exactly
        # gam.cfg from that folder. On a Mac the default ~/.gam is hidden:
        # the dialog opens there when it exists; Cmd+Shift+. shows hidden
        # folders and Cmd+Shift+G types a path.
        start, _source = self._effective_cfg_dir()
        if not os.path.isdir(start):
            start = os.path.expanduser("~")
        path = filedialog.askopenfilename(
            title="Locate gam.cfg", initialdir=start,
            filetypes=[("GAM config", "*.cfg"), ("All files", "*")])
        if not path:
            return
        path = os.path.normpath(path)
        if os.path.basename(path).lower() != "gam.cfg":
            # GAM ignores any other name, so pointing at e.g. gam-old.cfg
            # would silently use (or create) a different gam.cfg next to it.
            messagebox.showerror(
                APP_NAME, "GAM only reads a file named gam.cfg.\n\nYou chose: "
                + os.path.basename(path) + "\n\nPick the gam.cfg file itself.")
            return
        folder = os.path.dirname(path)
        self.gam_cfg_dir = folder
        self._save_setting("gam_cfg_dir", folder)
        self._apply_gam_cfg_dir()
        self._after_cfg_change()

    def _clear_cfg_dir(self):
        # Forget GAMGUI's config-folder setting; GAM goes back to its own
        # default (GAMCFGDIR from the environment, else ~/.gam).
        self.gam_cfg_dir = ""
        self._save_setting("gam_cfg_dir", "")
        self._apply_gam_cfg_dir()
        self._after_cfg_change()

    def _after_cfg_change(self):
        # A different gam.cfg can mean different sections, so rebuild
        # that list (keeping the choice if it still exists), then report.
        self._update_path_label()
        self._refresh_gam_account()          # and possibly a different account
        choices = self._domain_choices()
        self.domain_combo.config(values=choices)
        if self.domain_var.get() not in choices:
            self.domain_var.set("(default)")
            self._on_domain_change(None)
        folder, source = self._effective_cfg_dir()
        cfg_file = os.path.join(folder, "gam.cfg")
        self._log("gam.cfg: " + cfg_file + " (" + source + ")")
        self._append_output("GAM now uses " + cfg_file + " (" + source
                            + "). To confirm, run Diagnostics > GAM version "
                            "(extended) - its Config File line shows the "
                            "gam.cfg GAM is using.\n")

    def _show_cfg_info(self):
        # Plain-language answer to "which gam.cfg is GAMGUI using?".
        folder, source = self._effective_cfg_dir()
        found = os.path.isfile(os.path.join(folder, "gam.cfg"))
        why = {"GAMGUI setting": "you chose it with Locate gam.cfg...",
               "GAMCFGDIR": "the GAMCFGDIR environment variable points there.",
               "GAM default": "no GAMCFGDIR is set, so GAM uses its default."}[source]
        account = getattr(self, "_gam_account", "") or "(not checked yet)"
        messagebox.showinfo(
            APP_NAME + " - gam.cfg",
            "gam: " + (self.gam_path or "(not found)") + "\n\n"
            "Config folder: " + folder + "\n  - " + why + "\n\n"
            "gam.cfg " + ("FOUND there." if found else "NOT found there.") + "\n\n"
            "GAM signs in as: " + account + "\n  - Drive uploads (Google "
            "Sheet output) go to this account, and GAM emails it a link "
            "unless todrive_noemail = true in gam.cfg.\n\n"
            "If yours is somewhere else, click Locate gam.cfg... and pick "
            "your gam.cfg file.")

    # ---- 2.86: Edit gam.cfg (gam_config.py) ---------------------------------
    def _gam_plain(self, argv, callback, timeout=300):
        # Runs gam WITHOUT the Section prefix (these commands name their
        # section themselves) on a background thread; callback(rc, output)
        # on the UI thread. The log gets the command with secrets masked and
        # never the output ('config verify' can print smtp_password).
        self._log("GAMCFG: gam " + " ".join(gam_config.shown_command(argv)))

        def worker():
            try:
                done = subprocess.run([self.gam_path] + argv, capture_output=True,
                                      text=True, encoding="utf-8", errors="replace",
                                      timeout=timeout, creationflags=NO_WINDOW)
                result = (done.returncode, (done.stdout or "") + (done.stderr or ""))
            except Exception as exc:
                result = (-1, "ERROR: " + str(exc))
            self.output_queue.put(lambda: callback(*result))
        threading.Thread(target=worker, daemon=True).start()

    def _open_cfg_editor(self):
        # GAM's settings file without editing it by hand: everyday settings
        # in plain words, every setting GAM knows, and the file itself as
        # text for experts. Saving goes THROUGH GAM ('gam select <section>
        # config <setting> <value> ... save' - GAM checks every value); the
        # command is shown first. A backup copy of gam.cfg is saved first,
        # every time - GAM rewrites the whole file and drops comments.
        if not self.gam_path:
            messagebox.showerror(APP_NAME, "gam was not found. Use Settings > "
                                 "Locate gam...")
            return
        dlg = self._tool_window("_cfg_dlg", "Edit gam.cfg", "1000x780", (760, 560))
        if dlg is None:
            return
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        folder, source = self._effective_cfg_dir()
        path = os.path.join(folder, "gam.cfg")
        body = ttk.Frame(dlg, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="gam.cfg: " + path + "   (" + source + ")",
                  wraplength=960, justify="left").pack(anchor="w")
        top = ttk.Frame(body)
        top.pack(fill="x", pady=(6, 0))
        ttk.Label(top, text="Section:").pack(side="left")
        section_pick = ttk.Combobox(top, state="readonly", width=30)
        section_pick.pack(side="left", padx=6)
        reload_btn = ttk.Button(top, text="Reload")
        reload_btn.pack(side="left")
        ttk.Button(top, text="GAM docs", command=lambda: webbrowser.open(
            gam_config.WIKI_URL)).pack(side="left", padx=6)
        status = ttk.Label(body, text="Reading the settings from GAM...")
        status.pack(anchor="w", pady=(6, 0))
        ttk.Label(body, wraplength=960, justify="left", text=(
            "Saving goes through GAM, which checks every value and then "
            "REWRITES gam.cfg: every setting is written out and comments are "
            "removed. A backup copy is saved next to gam.cfg first, every "
            "time.")).pack(anchor="w", pady=(4, 6))
        tabs = ttk.Notebook(body)
        tabs.pack(fill="both", expand=True)
        state = {"values": {}, "known": set(), "staged": {}, "section": "DEFAULT",
                 "vars": {}}

        # -- tab 1: the everyday settings ---------------------------------------
        common = ttk.Frame(tabs, padding=8)
        tabs.add(common, text="Common settings")
        holder = ttk.Frame(common)
        holder.pack(fill="both", expand=True)
        canvas = tk.Canvas(holder, bg=palette["bg"], highlightthickness=0)
        bar = ttk.Scrollbar(holder, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        grid = ttk.Frame(canvas)
        win = canvas.create_window((0, 0), window=grid, anchor="nw")
        grid.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win, width=e.width))
        yes, no = "Yes (true)", "No (false)"
        for row, (name, label, help_text, kind, choices, free) in enumerate(gam_config.COMMON):
            var = tk.StringVar()
            state["vars"][name] = var
            ttk.Label(grid, text=label).grid(row=row * 2, column=0, sticky="w", pady=(6, 0))
            if kind == "bool":
                widget = ttk.Combobox(grid, textvariable=var, state="readonly",
                                      values=[yes, no], width=14)
            elif kind == "choice":
                widget = ttk.Combobox(grid, textvariable=var, values=choices, width=40,
                                      state="normal" if free else "readonly")
            elif kind == "folder":
                widget = ttk.Frame(grid)
                ttk.Entry(widget, textvariable=var, width=46).pack(side="left")
                ttk.Button(widget, text="Browse...", command=lambda v=var: v.set(
                    filedialog.askdirectory(parent=dlg) or v.get())).pack(side="left", padx=4)
            else:
                widget = ttk.Entry(grid, textvariable=var, width=48)
            widget.grid(row=row * 2, column=1, sticky="w", padx=8, pady=(6, 0))
            ttk.Label(grid, text=name + ("   - " + help_text if help_text else ""),
                      foreground="gray", wraplength=880, justify="left").grid(
                row=row * 2 + 1, column=0, columnspan=2, sticky="w")

        # -- tab 2: every setting GAM knows ------------------------------------
        every = ttk.Frame(tabs, padding=8)
        tabs.add(every, text="All settings")
        find_row = ttk.Frame(every)
        find_row.pack(fill="x")
        ttk.Label(find_row, text="Find:").pack(side="left")
        find_var = tk.StringVar()
        ttk.Entry(find_row, textvariable=find_var, width=40).pack(side="left", padx=6)
        cols = ("value", "default", "allowed")
        tree = ttk.Treeview(every, columns=cols, height=14)
        tree.heading("#0", text="Setting")
        for col, title, width in (("value", "Value now", 260), ("default", "GAM default", 220),
                                  ("allowed", "Allowed", 260)):
            tree.heading(col, text=title)
            tree.column(col, width=width)
        tree.column("#0", width=230)
        tree.pack(fill="both", expand=True, pady=(6, 0))
        edit_row = ttk.Frame(every)
        edit_row.pack(fill="x", pady=(6, 0))
        edit_name = ttk.Label(edit_row, text="(click a setting)", width=34)
        edit_name.pack(side="left")
        edit_var = tk.StringVar()
        ttk.Entry(edit_row, textvariable=edit_var, width=50).pack(side="left", padx=6)
        set_btn = ttk.Button(edit_row, text="Change it")
        set_btn.pack(side="left")

        # -- tab 3: the file as text ---------------------------------------------
        expert = ttk.Frame(tabs, padding=8)
        tabs.add(expert, text="Edit the file (expert)")
        ttk.Label(expert, wraplength=920, justify="left", text=(
            "The gam.cfg file itself. Save file keeps a backup copy, checks "
            "the text, writes it, then has GAM read it back - if GAM cannot "
            "use it you are offered the backup. Your comments and layout stay "
            "exactly as you type them.")).pack(anchor="w")
        frame, text_box = self._themed_text(expert, 20)
        frame.pack(fill="both", expand=True, pady=(6, 0))
        expert_btns = ttk.Frame(expert)
        expert_btns.pack(fill="x", pady=(6, 0))
        save_file_btn = ttk.Button(expert_btns, text="Save file")
        save_file_btn.pack(side="left")
        ttk.Button(expert_btns, text="Reload from disk",
                   command=lambda: load_text()).pack(side="left", padx=6)

        # -- the command preview and Save (tabs 1 and 2) -----------------------------
        ttk.Label(body, text="The GAM command that saves your changes:").pack(
            anchor="w", pady=(8, 0))
        preview = tk.Text(body, height=3, wrap="word", bg=palette["entry_bg"],
                          fg=palette["fg"])
        preview.pack(fill="x")
        save_row = ttk.Frame(body)
        save_row.pack(fill="x", pady=(6, 0))
        save_btn = ttk.Button(save_row, text="Save (through GAM)", state="disabled")
        save_btn.pack(side="left")
        ttk.Button(save_row, text="Undo my changes", command=lambda: show_values()).pack(
            side="left", padx=6)
        ttk.Button(save_row, text="Close", command=dlg.destroy).pack(side="right")

        def wanted():
            # The page's values as (setting, value): common boxes + staged.
            out = []
            for name, label, _h, kind, _c, _f in gam_config.COMMON:
                value = state["vars"][name].get().strip()
                if kind == "bool":
                    value = "true" if value == yes else "false" if value == no else \
                        state["values"].get(name, "")
                out.append((name, value))
            out += [(n, v) for n, v in state["staged"].items() if n not in gam_config.COMMON_NAMES]
            return out

        def changes():
            known = {n: v for n, v in state["values"].items()}
            return gam_config.changes_between(known, [(n, v) for n, v in wanted()
                                                       if n in state["known"]])

        def refresh_preview(*_args):
            preview.delete("1.0", "end")
            todo = changes()
            if not todo:
                preview.insert("1.0", "(nothing changed yet)")
                save_btn.config(state="disabled")
                return
            argv = gam_config.save_command(state["section"], todo, state["known"])
            preview.insert("1.0", "gam " + " ".join(
                quote_if_needed(a) for a in gam_config.shown_command(argv)))
            save_btn.config(state="normal")

        def show_values():
            values = state["values"]
            state["staged"] = {}
            for name, _l, _h, kind, _c, _f in gam_config.COMMON:
                value = values.get(name, "")
                if kind == "bool":
                    value = yes if gam_config.bool_value(value) else no
                state["vars"][name].set(value)
            fill_tree()
            refresh_preview()

        def fill_tree(*_args):
            tree.delete(*tree.get_children())
            needle = find_var.get().strip().lower()
            for name in sorted(state["known"]):
                if needle and needle not in name:
                    continue
                facts = gam_config.cfg_var(name) or {}
                value = state["staged"].get(name, state["values"].get(name, ""))
                tree.insert("", "end", iid=name, text=name, values=(
                    gam_config.shown(name, value), facts.get("default", ""),
                    facts.get("allowed") or facts.get("range") or
                    ("true / false" if facts.get("kind") == "bool" else "")))

        def pick_row(_event=None):
            name = tree.focus()
            if not name:
                return
            edit_name.config(text=name)
            edit_var.set("" if gam_config.is_secret(name) else
                         state["staged"].get(name, state["values"].get(name, "")))

        def stage():
            name = edit_name.cget("text")
            if name not in state["known"]:
                return
            if gam_config.is_secret(name) and not edit_var.get():
                # Its value is never shown, so an empty box means "not
                # typed" - never wipe a saved password by accident.
                messagebox.showinfo(APP_NAME, "Type the new value first (the "
                                    "current one is not shown).", parent=dlg)
                return
            if name in gam_config.COMMON_NAMES:
                kind = [c[3] for c in gam_config.COMMON if c[0] == name][0]
                value = edit_var.get()
                state["vars"][name].set((yes if gam_config.bool_value(value) else no)
                                        if kind == "bool" else value)
            else:
                state["staged"][name] = edit_var.get()
            fill_tree()
            refresh_preview()

        def got_values(rc, out):
            if not dlg.winfo_exists():
                return
            reload_btn.config(state="normal")
            error = gam_config.gam_error(rc, out)
            section, values = gam_config.parse_verify(out)
            if error or not values:
                status.config(text="GAM could not read the settings: "
                              + (error or "no settings were listed"))
                return
            state["values"], state["known"] = values, gam_config.known_names(values)
            status.config(text="%d settings for section %s (values as GAM uses them - "
                          "this section, then DEFAULT, then GAM's own default)."
                          % (len(values), section or state["section"]))
            show_values()

        def load_values(*_args):
            state["section"] = section_pick.get() or "DEFAULT"
            reload_btn.config(state="disabled")
            status.config(text="Reading the settings from GAM...")
            self._gam_plain(gam_config.verify_command(state["section"]), got_values)

        def load_text():
            text_box.delete("1.0", "end")
            try:
                with open(path, encoding="utf-8", newline="") as handle:
                    text = handle.read()
                # Keep the file's own line endings when it is saved again.
                state["crlf"] = "\r\n" in text
                text = text.replace("\r\n", "\n")
            except OSError as exc:
                text_box.insert("1.0", "# gam.cfg could not be read: " + str(exc) + "\n")
                save_file_btn.config(state="disabled")
                section_pick.config(values=["DEFAULT"])
                return
            save_file_btn.config(state="normal")
            text_box.insert("1.0", text)
            text_box.edit_reset()
            try:
                names = gam_config.sections_in(text)
            except Exception:
                names = ["DEFAULT"]
            section_pick.config(values=names)
            wanted_section = state["section"] if state["section"] in names else (
                self.domain_section if getattr(self, "domain_section", "") in names
                else "DEFAULT")
            section_pick.set(wanted_section)

        def reload_all():
            load_text()
            load_values()

        def save_through_gam():
            todo = changes()
            if not todo:
                return
            try:
                argv = gam_config.save_command(state["section"], todo, state["known"])
            except ValueError as exc:
                messagebox.showerror(APP_NAME, str(exc), parent=dlg)
                return
            shown = "gam " + " ".join(quote_if_needed(a) for a in gam_config.shown_command(argv))
            if not messagebox.askyesno(APP_NAME + " - Save gam.cfg", (
                    "Run this?\n\n" + shown + "\n\nGAM checks the values, then rewrites "
                    "gam.cfg (comments are removed). A backup copy is saved first."),
                    parent=dlg):
                return
            try:
                copy = gam_config.backup(path) if os.path.isfile(path) else ""
            except OSError as exc:
                messagebox.showerror(APP_NAME, "Could not save a backup copy, so nothing "
                                     "was changed:\n" + str(exc), parent=dlg)
                return
            save_btn.config(state="disabled")
            status.config(text="Saving through GAM...")

            def saved(rc, out):
                if not dlg.winfo_exists():
                    return
                error = gam_config.gam_error(rc, out)
                self._append_output("\n> " + shown + "\n" + ("ERROR: " + error if error
                                    else "Saved.") + "\n")
                if error:
                    # GAM refused: the file was not changed, the copy is not needed.
                    try:
                        if copy:
                            os.remove(copy)
                    except OSError:
                        pass
                    status.config(text="GAM did not save it: " + error)
                    messagebox.showerror(APP_NAME, "GAM did not save it - nothing was "
                                         "changed:\n\n" + error, parent=dlg)
                    refresh_preview()
                    return
                status.config(text="Saved." + (" Backup: " + copy if copy else ""))
                self._log("GAMCFG saved; backup " + (copy or "(none - new file)"))
                reload_all()
            self._gam_plain(argv, saved)

        def save_file():
            text = text_box.get("1.0", "end-1c")
            error, warning = gam_config.check_text(text, state["known"] or None)
            if error:
                messagebox.showerror(APP_NAME, "This cannot be saved - GAM could not "
                                     "read it:\n\n" + error, parent=dlg)
                return
            if warning and not messagebox.askyesno(APP_NAME + " - Check", warning
                                                   + "\n\nSave anyway?", parent=dlg):
                return
            if not messagebox.askyesno(APP_NAME + " - Save gam.cfg", (
                    "Save your text as gam.cfg?\n\n" + path + "\n\nA backup copy is "
                    "saved first."), parent=dlg):
                return
            try:
                copy = gam_config.backup(path)
                with open(path, "w", encoding="utf-8", newline="") as handle:
                    handle.write(text.replace("\n", "\r\n") if state.get("crlf") else text)
            except OSError as exc:
                messagebox.showerror(APP_NAME, "Could not save:\n" + str(exc), parent=dlg)
                return
            self._log("GAMCFG text saved; backup " + copy)
            status.config(text="Saved. GAM is reading it back...")

            def checked(rc, out):
                if not dlg.winfo_exists():
                    return
                error = gam_config.gam_error(rc, out)
                if error and messagebox.askyesno(APP_NAME, (
                        "GAM cannot use the new gam.cfg:\n\n" + error + "\n\nPut the "
                        "backup copy back?\n" + copy), parent=dlg):
                    shutil.copy2(copy, path)
                    status.config(text="The backup was put back: " + copy)
                elif not error:
                    status.config(text="Saved, and GAM reads it. Backup: " + copy)
                reload_all()
            self._gam_plain(gam_config.verify_command(state["section"]), checked)

        for var in state["vars"].values():
            var.trace_add("write", refresh_preview)
        find_var.trace_add("write", fill_tree)
        tree.bind("<<TreeviewSelect>>", pick_row)
        set_btn.config(command=stage)
        section_pick.bind("<<ComboboxSelected>>", load_values)
        reload_btn.config(command=reload_all)
        save_btn.config(command=save_through_gam)
        save_file_btn.config(command=save_file)
        reload_all()

    # ---- theme (light / dark) ----------------------------------------------
    def _apply_theme(self):
        # Repaint the whole window in the current mode. ttk widgets are styled
        # by class (so widgets created later automatically match), and the two
        # classic Tk Text widgets are colored directly because they ignore ttk.
        dark = self.dark_mode
        p = DARK_PALETTE if dark else LIGHT_PALETTE
        style = self.style
        if dark:
            # "clam" is the ttk theme that honors custom colors on Windows.
            style.theme_use("clam")
            style.configure(".", background=p["bg"], foreground=p["fg"],
                            fieldbackground=p["entry_bg"], bordercolor=p["entry_bg"],
                            lightcolor=p["bg"], darkcolor=p["bg"],
                            troughcolor=p["trough"], insertcolor=p["fg"],
                            arrowcolor=p["fg"])
            style.configure("TFrame", background=p["bg"])
            style.configure("TLabel", background=p["bg"], foreground=p["fg"])
            style.configure("TPanedwindow", background=p["bg"])
            style.configure("TButton", background=p["button_bg"], foreground=p["fg"])
            style.map("TButton",
                      background=[("active", p["button_active"]),
                                  ("disabled", p["bg"])],
                      foreground=[("disabled", p["disabled"])])
            style.configure("TEntry", fieldbackground=p["entry_bg"],
                            foreground=p["fg"], insertcolor=p["fg"])
            style.configure("TCombobox", fieldbackground=p["entry_bg"],
                            foreground=p["fg"], background=p["button_bg"],
                            arrowcolor=p["fg"])
            style.map("TCombobox",
                      fieldbackground=[("readonly", p["entry_bg"])],
                      foreground=[("readonly", p["fg"])],
                      selectbackground=[("readonly", p["entry_bg"])],
                      selectforeground=[("readonly", p["fg"])])
            style.configure("Treeview", background=p["entry_bg"],
                            fieldbackground=p["entry_bg"], foreground=p["fg"])
            style.map("Treeview", background=[("selected", p["select_bg"])],
                      foreground=[("selected", p["select_fg"])])
        else:
            # Light mode: hand every ttk widget back to the native theme.
            style.theme_use(self._default_theme)
        # The Combobox dropdown list is a classic Tk Listbox created on demand;
        # option_add settings applied now take effect the next time it opens.
        self.option_add("*TCombobox*Listbox.background", p["entry_bg"])
        self.option_add("*TCombobox*Listbox.foreground", p["fg"])
        self.option_add("*TCombobox*Listbox.selectBackground", p["select_bg"])
        self.option_add("*TCombobox*Listbox.selectForeground", p["select_fg"])
        # Root window plus the two classic Text widgets (preview + output).
        self.configure(bg=p["bg"])
        for txt in (getattr(self, "preview_box", None),
                    getattr(self, "output_box", None)):
            if txt is not None:
                txt.configure(bg=p["entry_bg"], fg=p["fg"],
                              insertbackground=p["fg"],
                              selectbackground=p["select_bg"],
                              selectforeground=p["select_fg"])
        # Switching the ttk theme resets per-theme settings such as the task
        # tree's row height, so re-apply it for the current text size.
        if getattr(self, "_base_font_sizes", None) is not None:
            self._apply_rowheight()

    def _toggle_dark(self):
        # Flip the mode, repaint, and remember the choice in gamgui.ini so the
        # window opens the same way next time.
        self.dark_mode = bool(self.dark_var.get())
        self._apply_theme()
        try:
            if not self.config_parser.has_section("gamgui"):
                self.config_parser.add_section("gamgui")
            self.config_parser.set("gamgui", "dark_mode",
                                   "true" if self.dark_mode else "false")
            with open(INI_PATH, "w", encoding="utf-8") as handle:
                self.config_parser.write(handle)
        except Exception:
            pass                              # a settings-save failure is not fatal

    # ---- built-in update check / self-update -------------------------------
    # ---- What's new (2.64) ---------------------------------------------------
    def _maybe_show_whats_new(self):
        # Remembers the version that last ran here; when it is older than this
        # one, shows the changelog entries in between. A brand-new install
        # (nothing remembered) just records the version - no pop-up.
        last = self.config_parser.get("gamgui", "last_run_version", fallback="")
        if last != APP_VERSION:
            try:
                self._save_setting("last_run_version", APP_VERSION)
            except Exception:
                pass
        if last and self._version_tuple(last) < self._version_tuple(APP_VERSION):
            if not self.show_whats_new:
                self._log("Updated from " + last + " to " + APP_VERSION
                          + " - What's new pop-up is turned off (Help menu).")
                return
            self._log("Updated from " + last + " to " + APP_VERSION
                      + " - showing what's new.")
            self._show_whats_new(last)

    # ---- folders other people can change (3.13) -------------------------------
    def _folder_targets(self):
        # (label, folder, program) for each program GAMGUI runs: itself (the
        # .exe, or GAMGUI.py run from source) and GAM.
        me = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
        out = [("GAMGUI", app_dir(), me)]
        gam = self.gam_path or ""
        if gam and os.path.isabs(gam) and os.path.isfile(gam):
            out.append(("GAM", os.path.dirname(gam), gam))
        return out

    def _check_folders_async(self, auto):
        # Reads the folders' permissions on a background thread (a network
        # folder can be slow) and hands the findings back to the UI thread.
        if os.name != "nt":
            return
        targets = self._folder_targets()

        # The worker only fills in 'result'; the UI thread looks for it every
        # 200 ms (tkinter must never be called from the worker thread).
        result = []

        def work():
            found = []
            for label, folder, program in targets:
                finding = folder_safety.check(label, folder, program)
                if finding:
                    found.append(finding)
            result.append(found)

        def wait(tries=0):
            if result:
                self._on_folder_check(result[0], targets, auto)
            elif tries < 300:                     # give up after a minute
                self.after(200, lambda: wait(tries + 1))
        threading.Thread(target=work, daemon=True).start()
        self.after(200, wait)

    def _on_folder_check(self, found, targets, auto):
        for f in found:
            self._log("Folder check: " + f["label"] + " (" + (f["program"] or f["folder"])
                      + ") can be changed by " + ", ".join(f["groups"])
                      + " - found on " + f["where"])
        if auto:
            if not self.folder_warning:
                return
            shown = [f for f in found if folder_safety.key(f["folder"]) not in self.folder_ignore]
            if shown:
                self._folder_window(shown, auto=True)
            return
        if not found:
            messagebox.showinfo(
                APP_NAME + " - Folders",
                "No problem found: only administrators (or you alone) can change "
                "the folders these programs run from:\n\n"
                + "\n".join("  " + label + ": " + program for label, _f, program in targets))
            return
        self._folder_window(found, auto=False)

    def _folder_window(self, found, auto):
        # The warning. auto=True (startup): Remind me next time / Don't warn
        # me about these folders. auto=False (Help menu): Close, and "Warn me
        # again" for folders the person chose not to be warned about.
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        win = tk.Toplevel(self)
        win.title(APP_NAME + " - A folder other people can change")
        win.configure(bg=palette["bg"])
        win.transient(self)
        win.geometry("760x400")
        box = scrolledtext.ScrolledText(win, wrap="word", width=90, height=16)
        box.configure(bg=palette["entry_bg"], fg=palette["fg"],
                      insertbackground=palette["fg"])
        box.pack(fill="both", expand=True, padx=8, pady=(8, 4))
        box.insert("1.0",
                   "Other people who sign in to this computer can change the folder "
                   "these programs run from:\n\n" + folder_safety.describe(found)
                   + "\n\nAny of them could put their own program in its place. The "
                   "next time you open it, their program would run as YOU - with "
                   "your Google Workspace administrator sign-in.\n\nHow to fix... "
                   "shows two ways: install " + APP_NAME + " with its Setup.exe "
                   "(C:\\Program Files, which only administrators can change), or "
                   "secure the folder yourself with a few commands.\n\nIf you accept "
                   "the risk: 'Don't warn me about these folders' (a different folder "
                   "still warns), or turn the warning off for good with Help > Warn at "
                   "startup about folders other people can change.")
        box.configure(state="disabled")
        buttons = ttk.Frame(win)
        buttons.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(buttons, text="How to fix...",
                   command=lambda: self._folder_fix_window(found)).pack(side="left")
        if auto:
            def ignore():
                for f in found:
                    k = folder_safety.key(f["folder"])
                    if k not in self.folder_ignore:
                        self.folder_ignore.append(k)
                self._save_folder_ignore()
                win.destroy()
            ttk.Button(buttons, text="Remind me next time",
                       command=win.destroy).pack(side="right")
            ttk.Button(buttons, text="Don't warn me about these folders",
                       command=ignore).pack(side="right", padx=(0, 8))
        else:
            ttk.Button(buttons, text="Close", command=win.destroy).pack(side="right")
            quiet = [f for f in found if folder_safety.key(f["folder"]) in self.folder_ignore]
            if quiet or not self.folder_warning:
                def again():
                    keys = [folder_safety.key(f["folder"]) for f in found]
                    self.folder_ignore = [k for k in self.folder_ignore if k not in keys]
                    self._save_folder_ignore()
                    if not self.folder_warning:
                        self.folder_warning_var.set(True)
                        self._toggle_folder_warning()
                    win.destroy()
                ttk.Button(buttons, text="Warn me about these at startup again",
                           command=again).pack(side="right", padx=(0, 8))

    def _folder_fix_text(self, found):
        # folder_safety.fix_text with GAMGUI's own advice for each program.
        hints, notes = {}, {}
        if getattr(sys, "frozen", False) and not pip_installed():
            reg = registry_exe_install()
            location = (reg or {}).get("location", "")
            if location and not _same_path(location, app_dir()):
                hints["GAMGUI"] = ("GAMGUI is already installed in " + location
                                   + " (Setup.exe). Use that copy (Start menu) and "
                                   "delete this one: " + app_dir() + " - and any "
                                   "shortcuts to it.")
            else:
                hints["GAMGUI"] = ("download GAMGUI-" + APP_VERSION + "-Setup.exe from "
                                   "the Releases page (button below) and run it. It "
                                   "installs GAMGUI in C:\\Program Files\\GAMGUI, which "
                                   "only administrators can change, and later updates "
                                   "go there too. Then delete this copy (" + app_dir()
                                   + ") and any shortcuts to it.")
                if _same_path(DATA_DIR, app_dir()):
                    hints["GAMGUI"] += (" To keep your settings, copy gamgui.ini from "
                                        "this folder to %LOCALAPPDATA%\\GAMGUI first.")
        gam = [f for f in found if f["label"] == "GAM"]
        if gam and os.path.basename(gam[0]["folder"]).lower() == "gam7":
            notes["GAM"] = ("GAM's own Windows installer puts GAM in C:\\GAM7 today. "
                            "The GAM team is moving it to C:\\Program Files\\GAM7 "
                            "(GAM issue #2091); once that GAM version is out, updating "
                            "GAM (Settings > Update GAM...) moves it there and this "
                            "warning stops. Until then:")
        elif gam:
            hints["GAM"] = ("move GAM to a folder only administrators can change - for "
                            "example C:\\Program Files\\GAM7 - and point GAMGUI at it "
                            "with Settings > Locate gam...")
        writes = ("Only administrators can change a secured folder. Anything that "
                  "writes into it then needs 'Run as administrator' (or a different "
                  "folder):\n"
                  "  - the in-app updater of a portable GAMGUI copy kept there;\n"
                  "  - scripts or scheduled reports that save logs or files there;\n"
                  "  - a gam.cfg / oauth2.txt kept there (GAM's own default is the\n"
                  "    .gam folder in your profile, which is not affected).\n"
                  "A portable GAMGUI keeps its settings next to it; once it cannot\n"
                  "write there, it keeps them in %LOCALAPPDATA%\\GAMGUI instead - copy\n"
                  "gamgui.ini there first to keep them.")
        closing = ("Check again any time: Help > Check for folders other people can "
                   "change... If you accept the risk, turn the startup warning off "
                   "there too.")
        return folder_safety.fix_text(APP_NAME, found, hints, writes, notes, closing)

    def _folder_fix_window(self, found):
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        win = tk.Toplevel(self)
        win.title(APP_NAME + " - How to fix a folder other people can change")
        win.configure(bg=palette["bg"])
        win.transient(self)
        win.geometry("900x600")
        box = scrolledtext.ScrolledText(win, wrap="none", width=110, height=32,
                                        font=("Consolas", 10))
        box.configure(bg=palette["entry_bg"], fg=palette["fg"],
                      insertbackground=palette["fg"])
        box.pack(fill="both", expand=True, padx=8, pady=(8, 4))
        box.insert("1.0", self._folder_fix_text(found))
        box.configure(state="disabled")
        buttons = ttk.Frame(win)
        buttons.pack(fill="x", padx=8, pady=(0, 8))

        def copy():
            self.clipboard_clear()
            self.clipboard_append(folder_safety.all_commands(found))
            messagebox.showinfo(APP_NAME, "The commands are on the clipboard. Paste "
                                "them into Command Prompt opened with 'Run as "
                                "administrator'.", parent=win)
        ttk.Button(buttons, text="Copy the commands", command=copy).pack(side="left")
        ttk.Button(buttons, text="Releases page (Setup.exe)",
                   command=lambda: webbrowser.open(UPDATE_RELEASES_URL)).pack(
                       side="left", padx=(8, 0))
        ttk.Button(buttons, text="Close", command=win.destroy).pack(side="right")

    def _save_folder_ignore(self):
        # '%' doubled: gamgui.ini is read with interpolation, where a single
        # '%' in a folder name would make the whole file unreadable.
        self._save_setting("folder_warning_ignore",
                           "|".join(self.folder_ignore).replace("%", "%%"))

    def _toggle_folder_warning(self):
        # Help > Warn at startup about folders other people can change.
        self.folder_warning = bool(self.folder_warning_var.get())
        self._save_setting("folder_warning", "true" if self.folder_warning else "false")

    def _toggle_whats_new(self):
        # Saves the "Show What's new after an update" choice to gamgui.ini.
        self.show_whats_new = bool(self.whats_new_var.get())
        self._save_setting("show_whats_new",
                           "true" if self.show_whats_new else "false")

    def _show_whats_new(self, since):
        # since=None (Help menu): the five newest versions.
        try:
            with open(resource_path("CHANGELOG.txt"), encoding="utf-8") as handle:
                text = handle.read()
        except OSError:
            text = ""
        entries = gam_update.changelog_since(text, since or "0", APP_VERSION)
        if since is None:
            entries = entries[:5]
        palette = DARK_PALETTE if self.dark_mode else LIGHT_PALETTE
        win = tk.Toplevel(self)
        self._whats_new_win = win
        win.title(APP_NAME + " - What's new" + (
            " since " + since if since else ""))
        win.configure(bg=palette["bg"])
        win.transient(self)
        win.geometry("820x560")
        box = scrolledtext.ScrolledText(win, wrap="word", width=100, height=30)
        box.configure(bg=palette["entry_bg"], fg=palette["fg"],
                      insertbackground=palette["fg"])
        box.pack(fill="both", expand=True, padx=8, pady=(8, 4))
        box.insert("1.0", gam_update.format_whats_new(entries) if entries else
                   "The list of changes is not available in this copy. See "
                   "the Releases page for every version's notes.")
        box.configure(state="disabled")
        buttons = ttk.Frame(win)
        buttons.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(buttons, text="All releases on GitHub",
                   command=lambda: webbrowser.open(UPDATE_RELEASES_URL)).pack(side="left")
        ttk.Button(buttons, text="Close", command=win.destroy).pack(side="right")
        # Same setting as Help > "Show What's new after an update".
        ttk.Checkbutton(buttons, text="Show this after every update",
                        variable=self.whats_new_var,
                        command=self._toggle_whats_new).pack(side="right", padx=(0, 12))

    def _version_tuple(self, text):
        # Turns a version/tag string like "2.26" or "v2.26" into a tuple of ints
        # (2, 26) so versions compare NUMERICALLY - otherwise "2.9" would look
        # newer than "2.26" as a string. Non-digit junk in a part becomes 0.
        cleaned = (text or "").strip().lstrip("vV")
        parts = []
        for piece in cleaned.split("."):
            digits = "".join(ch for ch in piece if ch.isdigit())
            parts.append(int(digits) if digits else 0)
        return tuple(parts) if parts else (0,)

    def _toggle_check_updates(self):
        # Persist the "check at startup" preference to gamgui.ini.
        self.check_updates = bool(self.check_updates_var.get())
        try:
            if not self.config_parser.has_section("gamgui"):
                self.config_parser.add_section("gamgui")
            self.config_parser.set("gamgui", "check_updates",
                                   "true" if self.check_updates else "false")
            with open(INI_PATH, "w", encoding="utf-8") as handle:
                self.config_parser.write(handle)
        except Exception:
            pass

    def _open_manual(self, pdf=False):
        # 3.17: Help > Manual and Help > Manual as PDF. The manual is the
        # program's GitHub wiki; the PDF is the same text in one file, for
        # printing or reading offline. Both open in the default web browser.
        url = MANUAL_PDF_URL if pdf else MANUAL_URL
        try:
            opened = webbrowser.open(url)
        except Exception:                     # no usable browser at all
            opened = False
        if not opened:
            # No browser could be started (for example on a computer without
            # a desktop session): show the address so it can be copied.
            messagebox.showinfo(APP_NAME, "Open this address in a web browser:\n\n" + url,
                                parent=self)

    def _show_about(self):
        # Simple About box with the version and repo.
        messagebox.showinfo(
            "About " + APP_NAME,
            APP_NAME + " " + APP_VERSION + "\n\n"
            "A graphical front-end for GAM7.\n"
            + UPDATE_RELEASES_URL)

    def _check_updates_async(self, auto):
        # Starts the update check on a background thread so the UI never freezes
        # (a slow or unreachable network would otherwise hang the window).
        # 'auto' True = the silent startup check (say nothing unless an update
        # exists); False = the user clicked "Check for updates now" (always give
        # feedback, including "you are up to date" and errors).
        if self._update_in_progress:
            return
        worker = threading.Thread(target=self._check_updates_worker,
                                  args=(auto,), daemon=True)
        worker.start()

    def _check_updates_worker(self, auto):
        # Runs OFF the UI thread. Asks GitHub for the latest release tag, then
        # hands the result back to the UI thread with self.after (tkinter is not
        # thread-safe, so all UI work must happen there).
        tag = ""
        err = ""
        if auto and not self.check_updates:
            # Only the GAM check (2.88) is switched on.
            self.after(0, lambda: self._on_update_check_result("", "skipped", auto))
            return
        try:
            request = urllib.request.Request(
                UPDATE_API_URL,
                headers={"User-Agent": "GAMGUI-Updater",
                         "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(request, timeout=12) as response:
                data = json.loads(response.read().decode("utf-8"))
            tag = str(data.get("tag_name", "")).strip()
            if not tag:
                err = "GitHub did not return a release tag."
        except Exception as exc:
            err = str(exc)
        # Marshal back onto the UI thread.
        self.after(0, lambda: self._on_update_check_result(tag, err, auto))

    def _on_update_check_result(self, tag, err, auto):
        # Runs ON the UI thread with the check's outcome. 2.88: the startup
        # check then looks at GAM itself (_startup_gam_check).
        try:
            self._on_update_check_result_inner(tag, err, auto)
        finally:
            if auto:
                self._startup_gam_check()

    def _on_update_check_result_inner(self, tag, err, auto):
        if err == "skipped":
            return
        if err or not tag:
            # A silent startup check stays silent on failure (e.g. offline); a
            # manual check tells the user what went wrong.
            if not auto:
                messagebox.showwarning(
                    APP_NAME + " - Update check",
                    "Could not check for updates:\n" + (err or "unknown error"))
            self._log("Update check failed: " + (err or "no tag"))
            return
        if self._version_tuple(tag) > self._version_tuple(APP_VERSION):
            # 3.04: 'Install updates automatically' - no question where none
            # is needed; otherwise (and for the menu's manual check) ask.
            if auto and getattr(self, "auto_install_updates", False):
                why = self._silent_update_blocker(tag)
                if not why:
                    self._silent_self_update(tag)
                    return
                self._log("Automatic update to " + tag + " needs a question: " + why)
            self._prompt_update(tag)
        else:
            self._log("Update check: up to date (" + APP_VERSION + ").")
            if not auto:
                messagebox.showinfo(
                    APP_NAME + " - Update check",
                    "You are on the latest version (" + APP_VERSION + ").")

    def _prompt_update(self, tag):
        # Offers the update. GAMGUI never updates without this explicit yes.
        self._log("Update available: " + APP_VERSION + " -> " + tag)
        answer = messagebox.askyesno(
            APP_NAME + " - Update available",
            "A newer version of " + APP_NAME + " is available.\n\n"
            "    Installed: " + APP_VERSION + "\n"
            "    Latest:    " + tag + "\n\n"
            "Update now? " + APP_NAME + " will close, update itself, and "
            "reopen when it is done.")
        if answer:
            self._do_self_update(tag)

    def _do_self_update(self, tag):
        # Launches the bundled updater in a DETACHED process, then closes this
        # app so its files unlock and can be replaced. The updater waits a few
        # seconds first (so we are fully gone), updates, and relaunches GAMGUI.
        if self._update_in_progress:
            return

        # 2.86: a copy installed with pip is updated with pip.
        if pip_installed():
            self._self_update_pip(tag)
            return

        # macOS / Linux (2.63+): the built-in updater in gam_update.py - no
        # PowerShell. Windows keeps the PowerShell updater below.
        if sys.platform != "win32":
            self._self_update_posix(tag)
            return

        appdir = app_dir()
        updater = os.path.join(appdir, "updategamgui.ps1")
        if not os.path.isfile(updater):
            # No bundled updater (e.g. running from source): fall back to the
            # Releases page rather than failing.
            webbrowser.open(UPDATE_RELEASES_URL)
            messagebox.showinfo(
                APP_NAME,
                "The updater script was not found next to the app, so the "
                "Releases page has been opened in your browser instead.")
            return

        # Is THIS running copy the registered Setup.exe (Program Files) install,
        # or a portable one? Decide from the REGISTRY, not from whether the
        # folder is writable - an admin can often write to Program Files, which
        # made the old write-probe wrongly treat the installed copy as portable
        # (so it updated files but never the installer/registry entry). If our
        # folder matches the recorded InstallLocation, it is the exe install and
        # must be updated by re-running Setup.exe (which needs admin).
        reg = registry_exe_install()
        installed = bool(reg and _same_path(appdir, reg.get("location", "")))

        ps_updater = updater.replace("'", "''")
        ps_appdir = appdir.replace("'", "''")
        try:
            if installed:
                # Launch the updater ELEVATED (UAC) so it can re-run Setup.exe.
                # The installer's /CLOSEAPPLICATIONS closes this app itself, so
                # we do not pre-sleep. ShellExecuteW with the "runas" verb is the
                # reliable way for a non-elevated app to request elevation - the
                # previous nested "Start-Process -Verb RunAs" inside a detached
                # PowerShell was fragile and could silently do nothing.
                import ctypes
                params = ('-ExecutionPolicy Bypass -NoProfile -File "'
                          + updater + '" -InstallType exe -Launch')
                rc = ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", "powershell.exe", params, None, 1)
                if int(rc) <= 32:
                    # <=32 means ShellExecute failed (e.g. the UAC prompt was
                    # declined). Do not close the app; tell the user.
                    messagebox.showwarning(
                        APP_NAME,
                        "The update needs administrator approval and it was not "
                        "granted, so nothing was changed. Try again and choose "
                        "Yes at the Windows prompt, or update manually from:\n"
                        + UPDATE_RELEASES_URL)
                    return
            else:
                # Portable copy: robocopy needs this app closed first, so the
                # updater sleeps briefly. Its own console window shows progress.
                inner = ("Start-Sleep -Seconds 3; & '" + ps_updater + "' "
                         "-InstallType zip -InstallRoot '" + ps_appdir
                         + "' -Launch")
                cre  = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
                creT = cre | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                subprocess.Popen(
                    ["powershell", "-ExecutionPolicy", "Bypass", "-NoProfile",
                     "-Command", inner],
                    creationflags=creT)
        except Exception as exc:
            messagebox.showerror(
                APP_NAME,
                "Could not start the updater:\n" + str(exc)
                + "\n\nYou can update manually from:\n" + UPDATE_RELEASES_URL)
            return

        self._update_in_progress = True
        self._log("Self-update launched (" + APP_VERSION + " -> " + tag
                  + (installed and ", installer" or ", portable") + ").")
        # Close the app so the updater can replace its files. destroy() ends the
        # mainloop; the process then exits and its file locks release.
        self.destroy()

    # ---- 2.86: a pip install updates with pip ----------------------------------
    def _self_update_pip(self, tag):
        # pip installs the release's source from GitHub (no git needed: the
        # tag's zip), after GAMGUI has closed (on Windows its 'gamgui' command
        # is in use while it runs), then starts GAMGUI again. On Windows the
        # update shows in its own console window; elsewhere it is logged.
        python = self._python_for_pip()
        url = ("https://github.com/" + UPDATE_REPO + "/archive/refs/tags/"
               + tag + ".zip")
        command = [python, "-m", "pip", "install", "--upgrade", "gamgui @ " + url]
        if not messagebox.askyesno(APP_NAME + " - Update with pip", (
                "This copy of " + APP_NAME + " was installed with pip.\n\nUpdate "
                "it now? " + APP_NAME + " closes, pip updates it, then it starts "
                "again:\n\n" + " ".join(quote_if_needed(a) for a in command))):
            return
        log = os.path.join(LOG_DIR, "pip-update.log")
        code = (
            "import subprocess, sys, time\n"
            "time.sleep(3)\n"
            "with open(%r, 'a', encoding='utf-8') as log:\n"
            "    log.write('pip update to %s\\n')\n"
            "    rc = subprocess.call(%r, stdout=None if sys.platform == 'win32' else log,"
            " stderr=subprocess.STDOUT)\n"
            "    log.write('pip exit code %%d\\n' %% rc)\n"
            "subprocess.Popen([%r, '-m', 'GAMGUI'])\n"
            % (log, tag, command, python))
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            if os.name == "nt":
                subprocess.Popen([python, "-c", code],
                                 creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
            else:
                subprocess.Popen([python, "-c", code], start_new_session=True)
        except Exception as exc:
            messagebox.showerror(APP_NAME, "Could not start pip:\n" + str(exc)
                                 + "\n\nUpdate by hand:\n" + " ".join(command))
            return
        self._update_in_progress = True
        self._log("Self-update with pip launched (" + APP_VERSION + " -> " + tag + ").")
        self.destroy()

    # ---- macOS / Linux self-update (2.63) ------------------------------------
    def _self_update_posix(self, tag):
        # Decides how THIS copy was installed, then downloads + verifies the
        # matching release asset on a background thread (see gam_update.py).
        import platform
        kind, target = gam_update.install_kind(
            platform.system(), sys.executable, getattr(sys, "frozen", False),
            lambda path: os.access(path, os.W_OK))
        if kind in ("source", "unknown"):
            webbrowser.open(UPDATE_RELEASES_URL)
            messagebox.showinfo(APP_NAME, (
                "This copy is running from source code" if kind == "source" else
                "GAMGUI cannot replace itself here (its folder is not writable "
                "by your account)") + ", so the Releases page has been opened "
                "in your browser instead.")
            return
        tool = None
        if kind == "linux-package":
            tool = next((t for t in ("apt", "dnf", "yum", "zypper")
                         if shutil.which(t)), "rpm")
        name = gam_update.asset_name(kind, tag, tool)
        self._update_in_progress = True
        self._append_output("\n===== UPDATING TO " + tag + " =====\n"
                            "Downloading " + name + " ...\n")
        threading.Thread(target=self._posix_update_worker,
                         args=(tag, kind, target, name, tool),
                         daemon=True).start()

    def _posix_update_worker(self, tag, kind, target, name, tool):
        # OFF the UI thread: download, check the SHA-256 against the release
        # notes, unpack, write the swap script. Nothing on disk that GAMGUI
        # runs from is touched here - the script does that after GAMGUI
        # closes. Any problem -> _posix_update_failed, nothing changed.
        say = self.output_queue.put
        try:
            request = urllib.request.Request(
                UPDATE_API_URL, headers={"User-Agent": "GAMGUI-Updater",
                                         "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(request, timeout=20) as response:
                data = json.loads(response.read().decode("utf-8"))
            if str(data.get("tag_name", "")).strip() != tag:
                raise RuntimeError("the latest release changed while updating - "
                                   "please try again")
            want = gam_update.published_sha256(data.get("body", ""), name)
            if not want:
                raise RuntimeError("the release notes do not list a SHA-256 for "
                                   + name + " yet (they are added right after "
                                   "each build) - please try again later")
            url = next((a.get("browser_download_url") for a in data.get("assets", [])
                        if a.get("name") == name), None)
            if not url:
                raise RuntimeError(name + " is not attached to release " + tag)
            if kind == "linux-package":
                work = None
                folder = os.path.join(os.path.expanduser("~"), "Downloads")
                os.makedirs(folder, exist_ok=True)
                path = os.path.join(folder, name)
            else:
                work = tempfile.mkdtemp(prefix="gamgui-update-")
                path = os.path.join(work, name)
            digest = hashlib.sha256()
            with urllib.request.urlopen(urllib.request.Request(
                    url, headers={"User-Agent": "GAMGUI-Updater"}), timeout=60) as resp, \
                    open(path, "wb") as out:
                size = int(resp.headers.get("Content-Length") or 0)
                done, shown = 0, 0
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    out.write(chunk)
                    digest.update(chunk)
                    done += len(chunk)
                    if size and done * 10 // size > shown:
                        shown = done * 10 // size
                        say("  %d%%\n" % (shown * 10))
            if digest.hexdigest().upper() != want:
                os.remove(path)
                raise RuntimeError("the download does NOT match the SHA-256 in "
                                   "the release notes, so it was deleted")
            say("SHA-256 matches the release notes.\n")
            if kind == "linux-package":
                self.output_queue.put(lambda: self._posix_update_package_done(tool, path))
                return
            new_root = os.path.join(work, "new")
            os.makedirs(new_root)
            log = os.path.join(LOG_DIR, "gamgui-update.log")
            os.makedirs(LOG_DIR, exist_ok=True)
            if kind == "mac-app":
                # ditto (Apple's tool) keeps the app's symlinks and signature.
                if subprocess.run(["ditto", "-x", "-k", path, new_root]).returncode:
                    raise RuntimeError("could not unpack " + name)
                new_item = next((os.path.join(dirpath, d)
                                 for dirpath, dirs, _files in os.walk(new_root)
                                 for d in dirs if d == "GAMGUI.app"), None)
                if not new_item:
                    raise RuntimeError(name + " does not contain GAMGUI.app")
                script = gam_update.mac_update_script(
                    os.getpid(), target, new_item, app_dir(), DATA_DIR, work,
                    log, APP_VERSION)
            else:
                gam_update.safe_extract_tar(path, new_root)
                new_item = os.path.join(new_root, "GAMGUI")
                if not os.path.isfile(os.path.join(new_item, "GAMGUI")):
                    raise RuntimeError(name + " does not contain GAMGUI/GAMGUI")
                script = gam_update.linux_update_script(
                    os.getpid(), target, new_item, work, log, APP_VERSION)
            script_path = os.path.join(work, "update.sh")
            with open(script_path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(script)
            os.chmod(script_path, 0o700)
            self.output_queue.put(lambda: self._posix_update_launch(script_path, tag))
        except Exception as exc:
            message = str(exc)
            self.output_queue.put(lambda: self._posix_update_failed(message))

    def _posix_update_launch(self, script_path, tag):
        # Starts the swap script in its own session (it outlives GAMGUI),
        # then closes GAMGUI so its files are free to replace.
        self._log("Self-update launched (" + APP_VERSION + " -> " + tag + ", "
                  + sys.platform + ").")
        subprocess.Popen(["/bin/bash", script_path], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=True)
        self.destroy()

    def _posix_update_failed(self, message):
        self._update_in_progress = False
        self._log("Self-update failed: " + message)
        if messagebox.askyesno(
                APP_NAME + " - Update", "The update did not run - " + message
                + ".\n\nNothing was changed. Open the Releases page to "
                "download it yourself?"):
            webbrowser.open(UPDATE_RELEASES_URL)

    def _posix_update_package_done(self, tool, path):
        # .deb / .rpm installs live in /opt (root-owned): GAMGUI never asks
        # for root itself - it hands the admin the one command to run.
        self._update_in_progress = False
        command = gam_update.package_command(tool, path)
        self.clipboard_clear()
        self.clipboard_append(command)
        self._append_output("Downloaded and verified: " + path + "\n"
                            "Install it with (copied to the clipboard):\n  "
                            + command + "\n")
        messagebox.showinfo(
            APP_NAME + " - Update downloaded",
            "The new version was downloaded and its SHA-256 matches the "
            "release notes:\n" + path + "\n\nThis copy was installed as a "
            "package, so installing needs your password. In a terminal, run "
            "(already copied to the clipboard):\n\n" + command + "\n\nThen "
            "reopen GAMGUI.")

    # ---- domain (gam.cfg section) selection --------------------------------
    def _domain_prefix(self):
        # Leading gam args that scope THIS command to the chosen gam.cfg
        # section. Empty list when running as the saved default. Verified to
        # be a one-shot that does not persist the selection.
        if ENV_CFG_SECTION:
            return []                       # GAM takes the section from GAMCFGSECTION
        if getattr(self, "domain_section", ""):
            return ["select", self.domain_section]
        return []

    def _gam_cfg_path(self):
        # Locate gam.cfg the way gam will: GAMGUI's config-folder setting or
        # GAMCFGDIR, else ~/.gam (_effective_cfg_dir). Next to the gam program
        # is checked last as a best-effort extra. Returns "" if none found so
        # the selector still works with only manual entries.
        folder, _source = self._effective_cfg_dir()
        candidates = [os.path.join(folder, "gam.cfg")]
        if self.gam_path:
            candidates.append(os.path.join(os.path.dirname(self.gam_path), "gam.cfg"))
        for candidate in candidates:
            try:
                if os.path.isfile(candidate):
                    return candidate
            except OSError:
                continue                    # unreachable share must not crash us
        return ""

    def _domain_choices(self):
        # "(default)" + only the gam.cfg sections that are GENUINELY separate
        # tenants (they define their OWN config_dir, i.e. their own credentials
        # folder - the way an MSP keeps client domains apart). Sections that
        # merely preset other variables and inherit config_dir from [DEFAULT]
        # (for example cros-reporting shortcuts) are NOT different domains, so
        # they are intentionally hidden here to keep the Section list meaningful.
        # Manually added entries (the + button) are always shown.
        # interpolation=None so a value containing '%' cannot raise.
        if ENV_CFG_SECTION:
            return [ENV_CFG_SECTION + " (GAMCFGSECTION)"]   # the only one GAM allows
        choices = ["(default)"]
        cfg_path = self._gam_cfg_path()
        if cfg_path:
            parser = configparser.ConfigParser(interpolation=None)
            try:
                parser.read(cfg_path)
                default_cfgdir = parser.get("DEFAULT", "config_dir", fallback="")
                for section in parser.sections():
                    if section.lower() == "default":
                        continue
                    sec_cfgdir = parser.get(section, "config_dir", fallback="")
                    # A real separate tenant overrides config_dir to its own,
                    # different credentials folder. Same/inherited = not a domain.
                    if sec_cfgdir and sec_cfgdir != default_cfgdir \
                            and section not in choices:
                        choices.append(section)
            except Exception:
                pass                        # a malformed/unreachable cfg is non-fatal
        manual = self.config_parser.get("gamgui", "domains", fallback="")
        for name in [m.strip() for m in manual.split(";") if m.strip()]:
            if name not in choices:
                choices.append(name)
        return choices

    def _on_domain_change(self, _event):
        # Translate the dropdown choice into the section token used per command.
        selection = self.domain_var.get()
        self.domain_section = "" if selection == "(default)" else selection
        self._log("Section set to: " + (self.domain_section or "(default)"))
        # A section can have its own credentials: re-check the account.
        if hasattr(self, "path_label"):
            self._refresh_gam_account()

    def _add_domain(self):
        # Let the user add a section name by hand (for tenants not present in
        # gam.cfg). Stored in gamgui.ini so it persists across sessions.
        if ENV_CFG_SECTION:
            messagebox.showinfo(APP_NAME, "The GAMCFGSECTION environment variable is set "
                                "to '" + ENV_CFG_SECTION + "' on this computer, so GAM uses "
                                "that section for every command and will not switch. "
                                "Clear the variable to choose sections here.")
            return
        name = simpledialog.askstring(
            APP_NAME, "gam.cfg section name to add to the Section list:")
        if not name:
            return
        name = name.strip()
        if not name:
            return
        if not self.config_parser.has_section("gamgui"):
            self.config_parser.add_section("gamgui")
        existing = self.config_parser.get("gamgui", "domains", fallback="")
        names = [m.strip() for m in existing.split(";") if m.strip()]
        if name not in names:
            names.append(name)
            self.config_parser.set("gamgui", "domains", ";".join(names))
            with open(INI_PATH, "w", encoding="utf-8") as handle:
                self.config_parser.write(handle)
        self.domain_combo.config(values=self._domain_choices())
        self.domain_var.set(name)
        self._on_domain_change(None)


# =============================================================================
# SECTION: Entry point
# =============================================================================

def main():
    # 2.86: the 'gamgui' command of a pip install (pyproject.toml) - and
    # 'python GAMGUI.py' / 'python -m GAMGUI'.
    app = GamGui()
    app.mainloop()


if __name__ == "__main__":
    main()
