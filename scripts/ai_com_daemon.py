"""Persistent Windows COM Bridge Daemon for Local Desktop Adobe Illustrator (CC / 2024 / 2025+).

Why a persistent daemon is required on Windows agent sandboxes:
- Agent shell commands execute in an isolated non-interactive WindowStation, whereas DCOM launches
  Illustrator.exe in interactive WinSta0. Separate short-lived processes cannot call GetActiveObject
  across WindowStations (MK_E_UNAVAILABLE), while a second CoCreateInstance hits Illustrator's
  single-instance mutex (0x80080005 / CO_E_SERVER_EXEC_FAILURE).
- Running one persistent background daemon holds the live marshaled IDispatch pointer across all
  figure builds and auto-reconnects if Illustrator is closed or reset.

Usage:
    <python_with_pywin32> ai_com_daemon.py --queue-dir <workspace>/illustrator_figures/com_queue
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
import traceback
from pathlib import Path
import pythoncom
import pywintypes
import win32com.client

RECOVERABLE_HRESULTS = (
    -2147023174,  # 0x800706BA RPC_S_SERVER_UNAVAILABLE
    -2147023170,  # 0x800706BE RPC_S_CALL_FAILED
    -2147417848,  # 0x80010108 RPC_E_DISCONNECTED
    -2147417851,  # 0x80010105 RPC_E_SERVERFAULT
    -2146959355,  # 0x80080005 CO_E_SERVER_EXEC_FAILURE
)


def connect_illustrator(status_file: Path):
    last_err = None
    for attempt in range(1, 6):
        try:
            print(f"Connecting to Adobe Illustrator via COM (attempt {attempt})...", flush=True)
            app = win32com.client.Dispatch("Illustrator.Application")
            ver = str(app.Version)
            init_info = str(
                app.DoJavaScript(
                    "(function(){"
                    "app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;"
                    "var wanted = ['ArialMT','Arial-BoldMT','Arial-ItalicMT',"
                    "'TimesNewRomanPSMT','TimesNewRomanPS-BoldMT','TimesNewRomanPS-ItalicMT','Calibri','Calibri-Bold'];"
                    "var found = [];"
                    "for (var i=0; i<wanted.length; i++){ try { found.push(app.textFonts.getByName(wanted[i]).name); } catch(e){} }"
                    "return app.version + '|' + app.locale + '|' + found.join(',');"
                    "})();"
                )
            )
            status_file.write_text(
                json.dumps({"ready": True, "version": ver, "init_info": init_info, "ts": time.time()}, indent=2),
                encoding="utf-8",
            )
            print(f"DAEMON READY: version={ver} info={init_info}", flush=True)
            return app
        except pywintypes.com_error as ce:
            last_err = ce
            print(f"  COM connect attempt {attempt} got {ce.hresult}, sleeping 4s...", flush=True)
            time.sleep(4.0)
    raise last_err


def main():
    parser = argparse.ArgumentParser(description="Persistent Adobe Illustrator Windows COM bridge daemon")
    parser.add_argument(
        "--queue-dir",
        default=os.environ.get("AI_COM_QUEUE_DIR", "./com_queue"),
        help="Directory watched for *.job.json requests",
    )
    args = parser.parse_args()

    queue_dir = Path(args.queue_dir).resolve()
    queue_dir.mkdir(parents=True, exist_ok=True)
    status_file = queue_dir / "daemon_status.json"

    pythoncom.CoInitialize()
    app = connect_illustrator(status_file)
    jobs_in_session = 0

    while True:
        pythoncom.PumpWaitingMessages()
        jobs = sorted(queue_dir.glob("*.job.json"))
        for jf in jobs:
            res_file = Path(str(jf).replace(".job.json", ".done.json"))
            try:
                if jobs_in_session >= 2:
                    print("[CYCLE] Gracefully cycling Illustrator.Application after 2 jobs...", flush=True)
                    try:
                        app.Quit()
                    except Exception:
                        pass
                    for _ in range(25):
                        chk = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Illustrator.exe"], capture_output=True, text=True)
                        if "Illustrator.exe" not in chk.stdout:
                            break
                        time.sleep(0.5)
                    else:
                        subprocess.run(["taskkill", "/F", "/IM", "Illustrator.exe"], capture_output=True)
                    time.sleep(2.5)
                    app = connect_illustrator(status_file)
                    jobs_in_session = 0

                spec = json.loads(jf.read_text(encoding="utf-8"))
                t0 = time.perf_counter()
                jsx_code = Path(spec["jsx_file"]).read_text(encoding="utf-8") if "jsx_file" in spec else spec["jsx"]
                try:
                    out = str(app.DoJavaScript(jsx_code))
                except pywintypes.com_error as ce:
                    if ce.hresult in RECOVERABLE_HRESULTS:
                        print(f"[RECONNECT] COM fault ({ce.hresult}), recycling Illustrator.exe and reconnecting...", flush=True)
                        subprocess.run(["taskkill", "/F", "/IM", "Illustrator.exe"], capture_output=True)
                        time.sleep(3.5)
                        app = connect_illustrator(status_file)
                        jobs_in_session = 0
                        out = str(app.DoJavaScript(jsx_code))
                    else:
                        raise
                jobs_in_session += 1
                dt = time.perf_counter() - t0
                res = {"ok": True, "result": out, "elapsed_sec": round(dt, 3)}
                print(f"[JOB OK] {jf.name} in {dt:.3f}s -> {out[:160]}", flush=True)
                for _ in range(10):
                    pythoncom.PumpWaitingMessages()
                    time.sleep(0.1)
            except Exception as exc:
                res = {"ok": False, "error": str(exc), "tb": traceback.format_exc()}
                print(f"[JOB ERR] {jf.name} -> {exc}", flush=True)
            finally:
                try:
                    jf.unlink(missing_ok=True)
                except Exception:
                    pass
                res_file.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.15)


if __name__ == "__main__":
    main()
