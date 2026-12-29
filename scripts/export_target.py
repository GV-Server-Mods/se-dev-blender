"""Where an export writes: warns when a .blend exports into another checkout of its own repository, and stops two
exports into one folder at once. Used by export_scenes.py; plain Python, no Blender.

A .blend keeps the absolute export folder it was last saved with, so the copy in a second git worktree still names the
first checkout and overwrites the models there [HARD, seen].
"""
import hashlib
import os
import tempfile
from typing import IO

GITDIR = "gitdir:"


def checkout_of(path: str) -> str | None:
    """Root of the git checkout that holds path, which need not exist yet; None outside git."""
    folder = os.path.abspath(path)
    while not os.path.exists(os.path.join(folder, ".git")):
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent
    return folder


def repository_of(checkout: str) -> str:
    """The .git folder a checkout shares with every worktree of the same repository."""
    git = os.path.join(checkout, ".git")
    if os.path.isdir(git):
        return os.path.normcase(os.path.realpath(git))
    with open(git, encoding="utf-8") as f:
        gitdir = f.read().strip().removeprefix(GITDIR).strip()
    worktree = os.path.join(checkout, gitdir)      # <repository>/.git/worktrees/<name>
    return os.path.normcase(os.path.realpath(os.path.join(worktree, "..", "..")))


def other_checkout(blend: str, folder: str) -> str | None:
    """The checkout an export folder lies in, when it is another one of the .blend's own repository."""
    mine, theirs = checkout_of(blend), checkout_of(folder)
    if not mine or not theirs or os.path.normcase(os.path.realpath(mine)) == os.path.normcase(os.path.realpath(theirs)):
        return None
    return theirs if repository_of(mine) == repository_of(theirs) else None


def warn_other_checkouts(blend: str, folders: list[str]) -> None:
    """Print a warning for each export folder in another checkout; some work processes export there on purpose."""
    for folder in folders:
        other = other_checkout(blend, folder)
        if other:
            print("EXPORT WARNING: %s is in another checkout of this repository (%s); exporting there anyway. If you "
                  "meant this checkout, pass --mod <mod folder of this checkout>." % (folder, other))


def lock(folder: str) -> IO[str]:
    """Hold folder for this process; the lock goes when the process ends. Raises RuntimeError if another export has it."""
    import msvcrt       # MwmBuilder runs on Windows only
    key = hashlib.sha1(os.path.normcase(os.path.realpath(folder)).encode()).hexdigest()[:16]
    handle = open(os.path.join(tempfile.gettempdir(), "se_export_%s.lock" % key), "w", encoding="utf-8")
    try:
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as error:
        handle.close()
        raise RuntimeError("EXPORT STOPPED, nothing written: another export is writing to %s. Run them one after "
                           "another." % folder) from error
    return handle
