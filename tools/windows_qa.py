"""Windows QA only. Sample endpoints of this build's own disposable processes."""
import argparse
import ctypes
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess
import tempfile
import time
import psutil

from research_dino_a import NAME
from tools.build_windows import EXE, ROOT

def window(pid):
    user = ctypes.WinDLL("user32", use_last_error=True)
    wins = []
    callback = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    user.GetWindowThreadProcessId.argtypes = (w.HWND, ctypes.POINTER(w.DWORD))
    user.GetWindowTextW.argtypes = (w.HWND, w.LPWSTR, ctypes.c_int)
    user.IsWindowVisible.argtypes = (w.HWND,)
    @callback
    def visit(hwnd, param):
        process = w.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(process))
        if process.value == pid and user.IsWindowVisible(hwnd):
            title = ctypes.create_unicode_buffer(128)
            user.GetWindowTextW(hwnd, title, len(title))
            if title.value == NAME:
                wins.append(hwnd)
        return True
    user.EnumWindows(visit, 0)
    return wins


def exercise(payload, script=None):
    with tempfile.TemporaryDirectory(prefix="Reader QA ") as temp:
        env = {k:v for k,v in os.environ.items() if k.upper() in {
            "SYSTEMROOT","WINDIR","LOCALAPPDATA","APPDATA","USERPROFILE","COMSPEC","SYSTEMDRIVE",
            "NUMBER_OF_PROCESSORS","PROCESSOR_ARCHITECTURE","PATHEXT","PROGRAMDATA","PROGRAMFILES"}}
        env.update(TMP=temp,TEMP=temp,HF_HOME=temp,TORCH_HOME=temp,
                   PATH=os.path.join(os.environ["SystemRoot"],"System32")+";"+os.environ["SystemRoot"])
        command = [payload / EXE] if not script else [payload/"runtime/python.exe","-I","-B",ROOT/"tools"/script]
        proc = psutil.Popen(command, cwd=temp, env=env)
        deadline = time.monotonic() + (360 if script else 60)
        samples = endpoints = missing = 0
        seen = set()
        showed = None
        closed = False
        while proc.poll() is None:
            if time.monotonic() > deadline:
                raise TimeoutError("QA timeout. Inspect the test window.")
            try:
                children = proc.children(recursive=True)
            except psutil.NoSuchProcess:
                children = []
            for child in [proc,*children]:
                try:
                    if not Path(child.exe()).resolve().is_relative_to(payload):
                        continue
                    seen.add(child.pid)
                    endpoints += len(child.net_connections(kind="inet"))
                    samples += 1
                    if not script and not closed and child.name().lower()=="pythonw.exe":
                        wins = window(child.pid)
                        if wins:
                            showed = showed or time.monotonic()
                            if time.monotonic()-showed >= 7:
                                user = ctypes.WinDLL("user32")
                                user.PostMessageW.argtypes = (w.HWND,w.UINT,w.WPARAM,w.LPARAM)
                                closed = bool(user.PostMessageW(wins[0],0x10,0,0))
                except psutil.NoSuchProcess:
                    pass
                except psutil.AccessDenied:
                    missing += 1
            time.sleep(.25)
        assert proc.returncode == 0 and (script or closed)
        print(script or "windowed launcher", "processes",len(seen),"samples",samples,
              "inaccessible",missing,"observed TCP/UDP endpoints",endpoints,flush=True)
        assert samples > 0 and not endpoints


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("portable",type=Path)
    args = parser.parse_args()
    payload = args.portable.resolve(strict=True)
    assert payload.is_relative_to(ROOT/"dist") and (payload/EXE).is_file()
    for script in (None,None,"verify_runtime.py","repeat_portable.py"):
        exercise(payload,script)
