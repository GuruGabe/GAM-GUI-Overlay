# folder_safety.py
#
# Script:   folder_safety.py
# Author:   Gabriel Clifton (built with Claude)
# Created:  12-14-2026
# Modified: 12-17-2026
# Version:  1.1
#
# Purpose:
#   Read-only check: can people other than administrators (and the person
#   using the computer) change the folder a program runs from? Shared,
#   unchanged, by GAMGUI, M365GUI and Chromebook Toggle - edit the master
#   copy and copy it to all three.
#
# Notes:
#   Windows only (any other system: no finding). Never changes permissions,
#   never raises. See the docstring below for the rules.
#   1.1 (12-17-2026): path handling uses ntpath (Windows rules) on every
#   system, so the unit tests give the same answers on Linux and macOS
#   (GitHub Actions) as on Windows. On Windows nothing changes.

"""folder_safety.py - is a program in a folder OTHER people can change?

Shared by GAMGUI, M365GUI and Chromebook Toggle (the same file in each).

Why: a program run from a folder that every signed-in user can change (for
example C:\\GAM7, made at the top of C: and given "Authenticated Users:
Modify" by Windows) can be swapped by any of those users. The next person who
opens it runs their program instead - with that person's rights, Google /
Microsoft sign-ins included. C:\\Program Files only lets administrators
change it, and a folder in your own profile only lets you.

How: Windows only. The folder's permissions (its DACL, read with
GetNamedSecurityInfoW and turned into SDDL text) are checked for "allow"
entries that give a group of OTHER people - Everyone, Authenticated Users,
Users, INTERACTIVE, Domain Users, Guests... - a right that changes things:
add or replace files, delete, change permissions or take ownership. The
program file is checked the same way, and so is every folder above it: a
folder above that other people can rename or delete (DELETE on it, or
DELETE_CHILD on its parent) lets them put a whole new folder in its place.

Only reads permissions; never changes anything. Any error means "no
finding" (a warning that cannot be checked is never shown), and nothing
here ever raises.
"""
import ntpath   # Windows path rules everywhere: these are always Windows paths
import os
import re
import sys

# Groups of OTHER people: SDDL short names and the SIDs they stand for.
_BROAD_NAMES = {
    "WD": "Everyone", "AU": "Authenticated Users", "BU": "Users",
    "IU": "INTERACTIVE", "DU": "Domain Users", "AN": "ANONYMOUS LOGON",
    "BG": "Guests", "DG": "Domain Guests", "NU": "NETWORK", "PU": "Power Users",
    "S-1-1-0": "Everyone", "S-1-5-11": "Authenticated Users",
    "S-1-5-32-545": "Users", "S-1-5-4": "INTERACTIVE", "S-1-5-7": "ANONYMOUS LOGON",
    "S-1-5-32-546": "Guests", "S-1-5-2": "NETWORK", "S-1-5-32-547": "Power Users",
}
# Domain Users (RID 513) and Domain Guests (514) of any domain.
_DOMAIN_GROUP = re.compile(r"^S-1-5-21-\d+-\d+-\d+-(513|514)$")
# SDDL short name -> SID (icacls takes *SID in any Windows language).
_SHORT_SIDS = {"WD": "S-1-1-0", "AU": "S-1-5-11", "BU": "S-1-5-32-545", "IU": "S-1-5-4",
               "AN": "S-1-5-7", "BG": "S-1-5-32-546", "NU": "S-1-5-2", "PU": "S-1-5-32-547"}
# Always removed by the secure commands (a "remove" of a group that is not
# there does nothing).
STANDARD_REMOVE = ["S-1-1-0", "S-1-5-11", "S-1-5-4", "S-1-5-7", "S-1-5-32-546",
                   "S-1-5-2", "S-1-5-32-547"]

# Access-mask bits that change a file or folder.
FILE_WRITE_DATA = 0x2          # write a file / ADD A FILE to a folder
FILE_APPEND_DATA = 0x4         # append / ADD A SUBFOLDER
FILE_DELETE_CHILD = 0x40       # delete anything inside a folder
DELETE = 0x10000               # delete or RENAME this item
WRITE_DAC = 0x40000            # change its permissions
WRITE_OWNER = 0x80000          # take ownership
GENERIC_ALL = 0x10000000
GENERIC_WRITE = 0x40000000
CHANGE_MASK = (FILE_WRITE_DATA | FILE_APPEND_DATA | FILE_DELETE_CHILD | DELETE | WRITE_DAC
               | WRITE_OWNER | GENERIC_ALL | GENERIC_WRITE)
# A folder ABOVE: can its own entry be renamed / deleted (DELETE), or can
# anything in it be deleted (DELETE_CHILD)? Either lets a new folder be put
# where ours was.
ABOVE_MASK = DELETE | FILE_DELETE_CHILD | GENERIC_ALL | WRITE_DAC | WRITE_OWNER

# SDDL right letters (file objects) -> mask bits. Read-only letters are left
# out on purpose: they add nothing to CHANGE_MASK.
_RIGHT_LETTERS = {
    "GA": GENERIC_ALL, "GW": GENERIC_WRITE, "FA": 0x1F01FF, "FW": 0x120116,
    "KA": 0xF003F, "KW": 0x20006, "DC": FILE_WRITE_DATA, "LC": FILE_APPEND_DATA,
    "DT": FILE_DELETE_CHILD, "SD": DELETE, "WD": WRITE_DAC, "WO": WRITE_OWNER,
}
_ACE = re.compile(r"\(([^()]*)\)")


def rights_mask(text):
    # "0x1301bf" or "SDGXGWGR" -> the access mask (only the bits that matter).
    text = (text or "").strip()
    if text.lower().startswith("0x"):
        try:
            return int(text, 16)
        except ValueError:
            return 0
    mask = 0
    for i in range(0, len(text) - 1, 2):
        mask |= _RIGHT_LETTERS.get(text[i:i + 2].upper(), 0)
    return mask


def broad_group(sid):
    # "AU" -> "Authenticated Users"; "" for anything that is not a group of
    # other people (an administrator group, SYSTEM, one person, CREATOR OWNER).
    sid = (sid or "").strip()
    if sid.upper() in _BROAD_NAMES:
        return _BROAD_NAMES[sid.upper()]
    if _DOMAIN_GROUP.match(sid):
        return "Domain Users" if sid.endswith("-513") else "Domain Guests"
    return ""


def full_sid(sid):
    # "AU" -> "S-1-5-11"; a full SID stays. DU / DG (Domain Users / Guests)
    # carry no domain in their short name: Windows itself turns them into
    # this computer's domain SID (ConvertStringSidToSidW); "" if it cannot.
    sid = (sid or "").strip()
    if sid.upper().startswith("S-1-"):
        return sid.upper()
    if sid.upper() in _SHORT_SIDS:
        return _SHORT_SIDS[sid.upper()]
    return _windows_sid(sid.upper()) if sid.upper() in ("DU", "DG") else ""


def _windows_sid(short):
    # A short SDDL name -> its full SID text, by Windows itself ("" on error).
    if os.name != "nt":
        return ""
    try:
        import ctypes
        advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        raw = ctypes.c_void_p()
        if not advapi32.ConvertStringSidToSidW(ctypes.c_wchar_p(short), ctypes.byref(raw)):
            return ""
        text = ctypes.c_wchar_p()
        try:
            if not advapi32.ConvertSidToStringSidW(raw, ctypes.byref(text)):
                return ""
            value = text.value or ""
            kernel32.LocalFree(text)
            return value.upper() if value.upper().startswith("S-1-") else ""
        finally:
            kernel32.LocalFree(raw)
    except Exception:
        return ""


def dacl_aces(sddl):
    # The DACL's entries as (type, flags, mask, sid). Only the "D:" part is
    # read (an owner "O:" or group "G:" part before it is skipped).
    text = sddl or ""
    start = text.find("D:")
    if start < 0:
        return []
    end = text.find("S:", start)                  # a SACL part, if any
    part = text[start + 2:end if end > 0 else len(text)]
    out = []
    for body in _ACE.findall(part):
        fields = body.split(";")
        if len(fields) < 6:
            continue
        out.append((fields[0].upper(), fields[1].upper(), rights_mask(fields[2]), fields[5]))
    return out


def risky_groups(sddl, mask, include_inherit_only=True):
    # The groups of other people an "allow" entry gives any right in mask.
    # include_inherit_only=False skips entries that only apply to what is
    # INSIDE (flag IO) - used for the folders above, where only the folder's
    # own entry counts.
    groups = []
    for kind, flags, rights, sid in dacl_aces(sddl):
        if kind != "A":
            continue
        if not include_inherit_only and "IO" in flags:
            continue
        name = broad_group(sid)
        if name and rights & mask and name not in groups:
            groups.append(name)
    return groups


def risky_sids(sddl, mask, include_inherit_only=True):
    # The full SIDs behind risky_groups (for icacls /remove:g). Users
    # (S-1-5-32-545) is left out: the secure commands give it read-and-run.
    out = []
    for kind, flags, rights, sid in dacl_aces(sddl):
        if kind != "A" or (not include_inherit_only and "IO" in flags):
            continue
        full = full_sid(sid)
        if broad_group(sid) and rights & mask and full and full != "S-1-5-32-545" \
                and full not in out:
            out.append(full)
    return out


def _read_sddl(path):
    # The item's DACL as SDDL text, or "" (not Windows, missing, no access...).
    if os.name != "nt":
        return ""
    try:
        import ctypes
        advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        dacl_info = 0x4                       # DACL_SECURITY_INFORMATION
        descriptor = ctypes.c_void_p()
        rc = advapi32.GetNamedSecurityInfoW(ctypes.c_wchar_p(path), 1, dacl_info, None, None,
                                            None, None, ctypes.byref(descriptor))
        if rc != 0 or not descriptor.value:
            return ""
        text = ctypes.c_wchar_p()
        try:
            ok = advapi32.ConvertSecurityDescriptorToStringSecurityDescriptorW(
                descriptor, 1, dacl_info, ctypes.byref(text), None)
            return (text.value or "") if ok else ""
        finally:
            if text.value is not None:
                kernel32.LocalFree(text)
            kernel32.LocalFree(descriptor)
    except Exception:
        return ""


def _parents(folder):
    # C:\A\B\C -> [C:\A\B, C:\A] (the drive root and a share root are left
    # out: they cannot be renamed).
    out = []
    here = ntpath.normpath(folder)
    while True:
        up = ntpath.dirname(here)
        if not up or up == here:
            break
        drive, rest = ntpath.splitdrive(up)
        if rest in ("", "\\", "/"):
            break
        out.append(up)
        here = up
    return out


def check(label, folder, program="", read=None):
    # One finding for a program and its folder, or None when it is safe (or
    # cannot be checked). read: a stand-in for _read_sddl (tests).
    #   {"label", "folder", "program", "groups": [...], "where": "<path>",
    #    "secure": <the folder to secure>}
    # "where" is the item the problem was found on; "secure" is the highest
    # folder (below the drive root) that needs securing - securing only a
    # folder inside it would still leave it renamable.
    if os.name != "nt" and read is None:
        return None
    read = read or _read_sddl
    try:
        folder = ntpath.normpath(folder)
        found = []                                     # (path, groups, sids)
        sddl = read(folder)
        if not sddl:
            return None
        groups = risky_groups(sddl, CHANGE_MASK)
        if groups:
            found.append((folder, groups, risky_sids(sddl, CHANGE_MASK)))
        if program:
            psddl = read(program)
            pgroups = risky_groups(psddl, CHANGE_MASK) if psddl else []
            if pgroups:
                found.append((program, pgroups, risky_sids(psddl, CHANGE_MASK)))
        for up in _parents(folder):
            usddl = read(up)
            ugroups = risky_groups(usddl, ABOVE_MASK, include_inherit_only=False) if usddl else []
            if ugroups:
                found.append((up, ugroups, risky_sids(usddl, ABOVE_MASK, False)))
        if not found:
            return None
        groups, sids = [], []
        for _path, names, ids in found:
            groups += [n for n in names if n not in groups]
            sids += [i for i in ids if i not in sids]
        # The highest folder that is part of the problem (the program file
        # itself counts as its folder).
        folders = [ntpath.dirname(p) if p == program else p for p, _n, _i in found]
        secure = min(folders, key=len)
        return {"label": label, "folder": folder, "program": program or "",
                "groups": groups, "sids": sids, "where": found[0][0], "secure": secure}
    except Exception:
        return None


def key(path):
    # How a folder is remembered in "do not warn me about this folder again"
    # (case and slashes do not matter on Windows).
    return ntpath.normcase(ntpath.normpath(path or "")).rstrip("\\/")


def secure_commands(folder, sids=()):
    # The commands that secure a folder (administrator Command Prompt):
    #   1. Administrators own it and everything in it (an owner can always
    #      change permissions back);
    #   2. it stops inheriting permissions from the folder above;
    #   3. the groups of other people lose every entry set on it directly
    #      (the standard groups, plus any other found, e.g. Domain Users);
    #   4. SYSTEM and Administrators get full control, Users read-and-run;
    #   5. everything inside goes back to inheriting exactly those.
    # SIDs, not names, so they work in any Windows language.
    quoted = '"%s"' % folder
    inside = '"%s"' % ntpath.join(folder, "*")
    remove = list(STANDARD_REMOVE) + [s for s in sids if s not in STANDARD_REMOVE]
    return [
        "icacls %s /setowner *S-1-5-32-544 /T /C" % quoted,
        "icacls %s /inheritance:r" % quoted,
        "icacls %s /remove:g %s" % (quoted, " ".join("*" + s for s in remove)),
        "icacls %s /grant:r *S-1-5-18:(OI)(CI)F *S-1-5-32-544:(OI)(CI)F "
        "*S-1-5-32-545:(OI)(CI)RX" % quoted,
        "icacls %s /reset /T /C" % inside,
    ]


def _covered(findings, index):
    # The earlier finding whose folder to secure already includes this one's
    # (the same folder, or a folder above it), or None.
    mine = key(findings[index]["secure"])
    for f in findings[:index]:
        theirs = key(f["secure"])
        if mine == theirs or mine.startswith(theirs + "\\"):
            return f
    return None


def all_commands(findings):
    # Every command to run, each folder once, as one block for the clipboard.
    out = []
    for i, f in enumerate(findings):
        if _covered(findings, i) is None:
            out += secure_commands(f["secure"], f.get("sids", ()))
    return "\r\n".join(out)


def describe(findings):
    # The findings as lines of plain text for a message.
    lines = []
    for f in findings:
        lines.append("  %s: %s" % (f["label"], f["program"] or f["folder"]))
        lines.append("      can be changed by: %s (problem found on %s)"
                     % (", ".join(f["groups"]), f["where"]))
    return "\n".join(lines)


def fix_text(app, findings, install_hint, writes_note="", notes=None, closing=""):
    # The "How to fix" text. install_hint: per-label advice for moving to a
    # safe install (e.g. {"GAMGUI": "Install GAMGUI with ...Setup.exe ..."}).
    # notes: per-label text shown before the commands (e.g. why there is no
    # safe install yet). writes_note: what stops working once a folder is
    # secured. closing: where to check again / turn the warning off.
    notes = notes or {}
    out = ["WHY THIS MATTERS", "",
           "Everyone in the groups named below can add, replace or delete files in",
           "these folders (or rename a folder above them). Any of them could put",
           "their own program in place of the real one. The next time you - or",
           "another administrator - open it, their program runs with YOUR rights,",
           "including your sign-ins to Google / Microsoft. %s cannot tell the" % app,
           "difference.", "", "FOUND", "", describe(findings), "",
           "FIX IT ONE OF TWO WAYS", ""]
    for i, f in enumerate(findings):
        out += ["%s - %s" % (f["label"], f["program"] or f["folder"]), ""]
        hint = install_hint.get(f["label"], "")
        if hint:
            out += ["  1. Recommended: " + hint, ""]
        if notes.get(f["label"]):
            out += ["  " + notes[f["label"]], ""]
        earlier = _covered(findings, i)
        if earlier is not None:
            out += ["  %s. Or keep it where it is: securing %s (above, for %s) covers it too."
                    % ("2" if hint else "1", earlier["secure"], earlier["label"]), ""]
            continue
        out += ["  %s. Or keep it where it is and secure the folder %s so only" %
                ("2" if hint else "1", f["secure"]),
                "     administrators can change it. Open Command Prompt with 'Run as",
                "     administrator' and run these five commands, in order:", ""]
        out += ["       " + c for c in secure_commands(f["secure"], f.get("sids", ()))]
        out += ["",
                "     What they do: make Administrators the owner of the folder and",
                "     everything in it; stop it inheriting permissions from the folder",
                "     above; take every entry away from groups of other people; give",
                "     SYSTEM and Administrators full control and Users read-and-run",
                "     only; then make everything inside use exactly those permissions.", ""]
    if writes_note:
        out += ["AFTER SECURING A FOLDER", ""] + ["  " + l for l in writes_note.split("\n")] + [""]
    if closing:
        out += [closing]
    return "\n".join(out)
