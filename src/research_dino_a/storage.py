"""Keep explicit input, model and output paths away from network shares."""
import os
from pathlib import Path


def local_path(path):
    path = Path(path)
    if str(path).startswith(("\\\\", "//")):
        raise OSError("Choose local storage.")
    if os.name == "nt":
        import ctypes
        absolute = path.absolute()
        if absolute.drive.startswith("\\\\") or ctypes.windll.kernel32.GetDriveTypeW(absolute.anchor) == 4:
            raise OSError("Choose local storage.")
    return path

SYNC_WARNING = "This folder appears to be synced. Saving here may upload your report."


def appears_synced(path):
    """Best effort only, without inspecting cloud service settings."""
    path = local_path(path).absolute()
    prefixes = ("onedrive", "dropbox", "google drive", "icloud drive", "iclouddrive", "box sync")
    if any(part.casefold().startswith(prefixes) for part in path.parts[:-1]):
        return True
    return any(path.is_relative_to(Path(value)) for key in
               ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")
               if (value := os.environ.get(key)))
