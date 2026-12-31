"""Best-effort clipboard copy using tools already present on the system."""
import shutil
import subprocess
import sys

COMMANDS = {
    "win32": [["clip.exe"]],
    "darwin": [["pbcopy"]],
    "linux": [["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]],
}


def copy(text):
    """Return True if a clipboard tool accepted the text."""
    for command in COMMANDS.get(sys.platform, COMMANDS["linux"]):
        if not shutil.which(command[0]):
            continue
        data = text.encode("utf-16" if command[0] == "clip.exe" and not text.isascii() else "utf-8")
        try:
            # No pipes for output: xclip stays in the background and would hang them.
            subprocess.run(command, input=data, check=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except (OSError, subprocess.SubprocessError):
            continue
    return False
