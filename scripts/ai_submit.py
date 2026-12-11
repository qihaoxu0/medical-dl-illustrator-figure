"""Queue client to submit generated ExtendScript (.jsx) jobs to ai_com_daemon.py."""
from __future__ import annotations

import argparse
import json
import os
import time
import uuid
from pathlib import Path


def submit_jsx_file(
    jsx_path: str | Path,
    *,
    queue_dir: str | Path | None = None,
    timeout_sec: float = 120.0,
) -> dict:
    qdir = Path(queue_dir or os.environ.get("AI_COM_QUEUE_DIR", "./com_queue")).resolve()
    qdir.mkdir(parents=True, exist_ok=True)
    status_file = qdir / "daemon_status.json"

    t_wait = time.time()
    while not status_file.exists() and (time.time() - t_wait) < 30.0:
        time.sleep(0.25)
    if not status_file.exists():
        raise RuntimeError(f"Illustrator COM daemon status file not found in {qdir}")

    jid = f"{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}"
    job_file = qdir / f"{jid}.job.json"
    done_file = qdir / f"{jid}.done.json"
    job_file.write_text(
        json.dumps({"jsx_file": str(Path(jsx_path).resolve())}, ensure_ascii=False),
        encoding="utf-8",
    )

    t0 = time.time()
    while (time.time() - t0) < timeout_sec:
        if done_file.exists():
            res = json.loads(done_file.read_text(encoding="utf-8"))
            try:
                done_file.unlink(missing_ok=True)
            except Exception:
                pass
            return res
        time.sleep(0.2)
    raise TimeoutError(f"Timed out after {timeout_sec}s waiting for Illustrator COM daemon on {jsx_path}")


def main():
    parser = argparse.ArgumentParser(description="Submit a .jsx script to the persistent Illustrator COM daemon")
    parser.add_argument("jsx_file", help="Path to .jsx file")
    parser.add_argument("--queue-dir", default=os.environ.get("AI_COM_QUEUE_DIR", "./com_queue"))
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args()
    res = submit_jsx_file(args.jsx_file, queue_dir=args.queue_dir, timeout_sec=args.timeout)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if not res.get("ok") or not str(res.get("result", "")).startswith("OK|"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
