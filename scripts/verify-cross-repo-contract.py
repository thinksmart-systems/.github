#!/usr/bin/env python3
"""ThinkSmart Systems Cross-Repo Contract Verifier.

Exercises live compiled `alan`, `slowpage`, `m3`, and `cadio` binaries inside an
isolated temporary `$HOME` under macOS Seatbelt to guarantee the unified
App-as-FileServer (`/mnt/{slowpage,m3,cadio}`), embedded coexistence, and
`desktopfs` (`nsh-agent/0.3` `app.json`) contracts never drift across repos.

Run `--self-test` for fast schema/manifest checks without compiled binaries.
"""

from __future__ import annotations

import argparse
import json
import os
import select
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

EXPECTED_PROTOCOL = "nsh-agent/0.3"
THINKSMART_APPS = (
    ("slowpage", "systems.thinksmart.slowpage", "Library/Application Support/app.slowpage.reader"),
    ("m3", "systems.thinksmart.m3", "Library/Application Support/M3"),
    ("cadio", "systems.thinksmart.cadio", "Library/Caches/Cadio/run"),
)


def make_app_manifest(app: str, app_id: str, sock_path: Path) -> dict[str, Any]:
    return {
        "protocol": EXPECTED_PROTOCOL,
        "app": app,
        "app_id": app_id,
        "pid": os.getpid(),
        "uid": os.getuid(),
        "socketPath": str(sock_path),
        "socket": str(sock_path),
        "startedAtMs": int(time.time() * 1000),
        "capabilities": ["snapshot", "query", "act"],
    }


def validate_app_manifest_schema(manifest: dict[str, Any]) -> None:
    assert manifest.get("protocol") == EXPECTED_PROTOCOL, f"bad protocol: {manifest}"
    assert manifest.get("app") and manifest.get("app_id"), f"missing app/app_id: {manifest}"
    assert manifest.get("socket") == manifest.get("socketPath"), f"socket mismatch: {manifest}"
    assert isinstance(manifest.get("pid"), int) and manifest["pid"] > 0
    assert isinstance(manifest.get("uid"), int) and manifest["uid"] >= 0


def validate_package_manifests(repos: dict[str, Path | None]) -> None:
    expected = {
        "slowpage": ("packages/slowpage-fileserver", "slowpage-fileserver", "slowpage", "bin/slowpagefs"),
        "m3": ("packages/m3-fileserver", "m3-fileserver", "m3", "bin/m3fs"),
        "cadio": ("packages/cadio-fileserver", "cadio-fileserver", "cadio", "bin/cadiofs"),
    }
    for name, (rel_pkg, pkg_id, fs_id, rel_bin) in expected.items():
        repo = repos.get(name)
        if not repo:
            continue
        pkg_dir = repo / rel_pkg
        manifest_path = pkg_dir / "alan-package.toml"
        bin_path = pkg_dir / rel_bin
        assert manifest_path.is_file(), f"missing {manifest_path}"
        assert bin_path.is_file(), f"missing {bin_path}"
        assert os.access(bin_path, os.X_OK), f"entrypoint not executable: {bin_path}"
        text = manifest_path.read_text(encoding="utf-8")
        assert 'kind = "fileserver"' in text, f"missing fileserver kind in {manifest_path}"
        assert f'id = "{pkg_id}"' in text or f'id = "{fs_id}"' in text, (
            f"missing expected id in {manifest_path}"
        )
        assert 'type = "stdio"' in text, f"missing stdio transport in {manifest_path}"
        subprocess.run(["bash", "-n", str(bin_path)], check=True)


def run_alan(
    alan_bin: Path,
    args: list[str],
    env: dict[str, str],
    *,
    expect_ok: bool = True,
    input_bytes: bytes | None = None,
) -> subprocess.CompletedProcess[bytes]:
    res = subprocess.run(
        [str(alan_bin), *args],
        env=env,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
    )
    if expect_ok and res.returncode != 0:
        raise AssertionError(
            f"alan {' '.join(args)} failed (rc={res.returncode}):\n"
            f"stdout={res.stdout.decode(errors='replace')}\n"
            f"stderr={res.stderr.decode(errors='replace')}"
        )
    if not expect_ok and res.returncode == 0:
        raise AssertionError(
            f"alan {' '.join(args)} unexpectedly succeeded:\n"
            f"stdout={res.stdout.decode(errors='replace')}"
        )
    return res


def _terminate_proc(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is None:
        proc.kill()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def read_line_with_timeout(
    proc: subprocess.Popen[bytes],
    buf: bytearray,
    deadline: float,
    label: str,
) -> bytes | None:
    assert proc.stdout is not None
    fd = proc.stdout.fileno()
    while True:
        nl = buf.find(b"\n")
        if nl != -1:
            line = bytes(buf[: nl + 1])
            del buf[: nl + 1]
            return line
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            _terminate_proc(proc)
            raise AssertionError(f"timed out waiting for {label}")
        ready, _, _ = select.select([fd], [], [], remaining)
        if not ready:
            _terminate_proc(proc)
            raise AssertionError(f"timed out waiting for {label}")
        chunk = os.read(fd, 4096)
        if not chunk:
            if buf:
                line = bytes(buf)
                buf.clear()
                return line
            return None
        buf.extend(chunk)


def spawn_host_serve(
    alan_bin: Path,
    args: list[str],
    env: dict[str, str],
    *,
    timeout: float = 25.0,
) -> tuple[subprocess.Popen[bytes], dict[str, Any]]:
    proc = subprocess.Popen(
        [str(alan_bin), "host", "serve", *args],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    deadline = time.monotonic() + timeout
    buf = bytearray()
    while True:
        raw_line = read_line_with_timeout(proc, buf, deadline, "instance_ready")
        if raw_line is None:
            err = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
            _terminate_proc(proc)
            raise AssertionError(f"alan host serve exited early (rc={proc.poll()}): {err}")
        decoded = raw_line.decode(errors="replace").strip()
        if decoded.startswith("{"):
            payload = json.loads(decoded)
            if payload.get("event") == "instance_ready":
                return proc, payload


def stop_host_serve(proc: subprocess.Popen[bytes]) -> None:
    if proc.stdin and not proc.stdin.closed:
        proc.stdin.close()
    try:
        rc = proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)
        raise AssertionError("alan host serve failed to exit cleanly on stdin EOF")
    if rc != 0:
        err = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
        raise AssertionError(f"alan host serve exited with rc={rc}: {err}")


def start_mock_nsh_agent(sock_path: Path, app_id: str, ref_id: str) -> tuple[socket.socket, threading.Event]:
    if sock_path.exists():
        sock_path.unlink()
    sock_path.parent.mkdir(parents=True, exist_ok=True)
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(str(sock_path))
    os.chmod(sock_path, 0o600)
    srv.listen(8)
    srv.settimeout(0.2)
    stop = threading.Event()

    def loop() -> None:
        while not stop.is_set():
            try:
                conn, _ = srv.accept()
            except TimeoutError:
                continue
            except OSError:
                break
            with conn:
                buf = b""
                while not stop.is_set():
                    chunk = conn.recv(65536)
                    if not chunk:
                        break
                    buf += chunk
                    while b"\n" in buf:
                        raw, buf = buf.split(b"\n", 1)
                        if not raw.strip():
                            continue
                        req = json.loads(raw.decode())
                        rid = req.get("id", "1")
                        op = req.get("op", "")
                        if op == "snapshot":
                            resp = {
                                "protocol": EXPECTED_PROTOCOL,
                                "id": rid,
                                "ok": True,
                                "result": {
                                    "app": app_id,
                                    "refs": [{"ref": ref_id, "role": "region", "label": app_id}],
                                },
                            }
                        else:
                            resp = {"protocol": EXPECTED_PROTOCOL, "id": rid, "ok": True, "result": {}}
                        conn.sendall((json.dumps(resp) + "\n").encode())

    threading.Thread(target=loop, daemon=True).start()
    return srv, stop


def ap_rpc(
    proc: subprocess.Popen[bytes],
    tag: int,
    req: dict[str, Any],
    *,
    buf: bytearray | None = None,
    timeout: float = 15.0,
) -> dict[str, Any]:
    assert proc.stdin is not None and proc.stdout is not None
    proc.stdin.write((json.dumps({"tag": tag, "request": req}) + "\n").encode())
    proc.stdin.flush()
    op = req.get("op", "unknown")
    line = read_line_with_timeout(
        proc,
        buf if buf is not None else bytearray(),
        time.monotonic() + timeout,
        f"desktopfs aP response (tag={tag}, op={op})",
    )
    assert line, f"EOF reading aP response (tag={tag}, op={op})"
    return json.loads(line.decode())


def journey_1_slowpage(alan_bin: Path, slowpage_bin: Path, slowpage_repo: Path) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="tsc_j1_", dir="/tmp"))
    try:
        home = tmp / "home"
        sp_dir = home / "Library" / "Application Support" / "app.slowpage.reader"
        kc_dir = home / "Library" / "Keychains"
        sp_dir.mkdir(parents=True)
        kc_dir.mkdir(parents=True)
        (kc_dir / "canary.db").write_text("SECRET_KEYCHAIN", encoding="utf-8")

        # Seed WAL SQLite annotations DB via real slowpage CLI / SQLite
        db_path = sp_dir / "annotations.sqlite"
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute(
            """CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id TEXT NOT NULL,
                page INTEGER NOT NULL DEFAULT 0,
                spine INTEGER NOT NULL DEFAULT 0,
                passage TEXT NOT NULL DEFAULT '',
                body TEXT NOT NULL DEFAULT '',
                author TEXT NOT NULL DEFAULT 'reader',
                region_json TEXT,
                unresolved INTEGER NOT NULL DEFAULT 0,
                order_chapter INTEGER NOT NULL DEFAULT 0,
                order_block INTEGER NOT NULL DEFAULT 0,
                created_at INTEGER NOT NULL DEFAULT 1700000000,
                updated_at INTEGER NOT NULL DEFAULT 1700000000
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                author TEXT NOT NULL,
                body TEXT NOT NULL,
                alan_rollout_id TEXT,
                created_at INTEGER NOT NULL DEFAULT 1700000000
            )"""
        )
        conn.execute(
            "INSERT INTO notes (book_id, page, passage, body) VALUES (?, ?, ?, ?)",
            ("file:contract-book-1", 12, "Compound knowledge", "BASE CONTRACT NOTE"),
        )
        conn.commit()
        conn.close()
        (sp_dir / "settings.json").write_text('{"recent_books":["file:contract-book-1"]}', encoding="utf-8")

        env = os.environ.copy()
        env["HOME"] = str(home)
        env["TMPDIR"] = str(tmp)
        env["SLOWPAGE_BIN"] = str(slowpage_bin)
        env["PATH"] = f"{slowpage_bin.parent}:{alan_bin.parent}:{env.get('PATH', '')}"

        run_alan(alan_bin, ["q", "install", str(slowpage_repo / "packages" / "slowpage-fileserver")], env)
        # Sensitive grant-dir must fail closed
        run_alan(
            alan_bin,
            ["q", "enable", "slowpage-fileserver", "--access", "ro", "--grant-dir", f"{kc_dir}:ro"],
            env,
            expect_ok=False,
        )
        # Enable :ro on real ~/Library/Application Support/app.slowpage.reader
        run_alan(
            alan_bin,
            ["q", "enable", "slowpage-fileserver", "--access", "ro", "--grant-dir", f"{sp_dir}:ro"],
            env,
        )
        proc, ready = spawn_host_serve(alan_bin, [], env)
        try:
            ns_env = {**env, "ALAN_INSTANCE_RUNTIME_DIR": str(Path(ready["socket"]).parent)}
            out = run_alan(alan_bin, ["ns", "cat", "/mnt/slowpage/annotations/index.json"], ns_env)
            assert b"BASE CONTRACT NOTE" in out.stdout, out.stdout

            # Commit uncheckpointed live WAL note while Alan keeps running
            wal_conn = sqlite3.connect(db_path)
            wal_conn.execute("PRAGMA wal_autocheckpoint = 0;")
            wal_conn.execute(
                "INSERT INTO notes (book_id, page, passage, body) VALUES (?, ?, ?, ?)",
                ("file:contract-book-1", 15, "Live sync", "LIVE WAL NOTE WHILE ALAN RUNNING"),
            )
            wal_conn.commit()
            try:
                out2 = run_alan(alan_bin, ["ns", "cat", "/mnt/slowpage/annotations/index.json"], ns_env)
                assert b"LIVE WAL NOTE WHILE ALAN RUNNING" in out2.stdout, out2.stdout
            finally:
                wal_conn.close()

            # Write must fail closed under :ro
            run_alan(
                alan_bin,
                ["ns", "write", "/mnt/slowpage/books/file:contract-book-1/annotations/1/replies"],
                ns_env,
                expect_ok=False,
                input_bytes=b'{"author":"@alan","body":"blocked"}',
            )
        finally:
            stop_host_serve(proc)
        print("PASS Journey 1: /mnt/slowpage (:ro live WAL refresh + write block + Secret Guard)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def journey_2_m3(alan_bin: Path, m3_bin: Path, m3_repo: Path) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="tsc_j2_", dir="/tmp"))
    try:
        home = tmp / "home"
        m3_dir = home / "Library" / "Application Support" / "M3"
        ws = m3_dir / "workspace"
        (ws / "dossiers").mkdir(parents=True)
        (ws / "watchlist.json").write_text(
            json.dumps({"items": [{"ticker": "AAPL", "name": "Apple Inc.", "bucket": "watching"}]}),
            encoding="utf-8",
        )
        (ws / "journal.json").write_text(
            json.dumps({"entries": [{"id": "j1", "ticker": "AAPL", "date": "2026-01-01", "decision": "watch"}]}),
            encoding="utf-8",
        )
        (ws / "dossiers" / "AAPL.json").write_text(
            json.dumps(
                {
                    "ticker": "AAPL",
                    "human_judgment": {"my_stance": "hold", "notes": "human only"},
                    "draft": {},
                }
            ),
            encoding="utf-8",
        )

        env = os.environ.copy()
        env["HOME"] = str(home)
        env["TMPDIR"] = str(tmp)
        env["M3_BIN"] = str(m3_bin)
        env["PATH"] = f"{m3_bin.parent}:{alan_bin.parent}:{env.get('PATH', '')}"

        run_alan(alan_bin, ["q", "install", str(m3_repo / "packages" / "m3-fileserver")], env)
        run_alan(
            alan_bin,
            ["q", "enable", "m3-fileserver", "--access", "rw", "--grant-dir", f"{m3_dir}:rw"],
            env,
        )
        proc, ready = spawn_host_serve(alan_bin, [], env)
        try:
            ns_env = {**env, "ALAN_INSTANCE_RUNTIME_DIR": str(Path(ready["socket"]).parent)}
            wl = run_alan(alan_bin, ["ns", "cat", "/mnt/m3/watchlist.json"], ns_env)
            assert b"AAPL" in wl.stdout, wl.stdout
            hj = run_alan(alan_bin, ["ns", "cat", "/mnt/m3/dossiers/AAPL/human_judgment.json"], ns_env)
            assert b"human only" in hj.stdout, hj.stdout
            # Human sovereignty & journal immutability must fail closed even under :rw
            run_alan(
                alan_bin,
                ["ns", "write", "/mnt/m3/dossiers/AAPL/human_judgment.json"],
                ns_env,
                expect_ok=False,
                input_bytes=b'{"my_stance":"forged"}',
            )
            run_alan(
                alan_bin,
                ["ns", "write", "/mnt/m3/journal.json"],
                ns_env,
                expect_ok=False,
                input_bytes=b'{"entries":[]}',
            )
        finally:
            stop_host_serve(proc)
        print("PASS Journey 2: /mnt/m3 (reads + hard NoAccess on human_judgment.json & journal.json)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def journey_3_coexistence(alan_bin: Path) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="tsc_j3_", dir="/tmp"))
    try:
        home = tmp / "home"
        home.mkdir(parents=True)
        env = {**os.environ, "HOME": str(home), "TMPDIR": str(tmp)}
        canon_proc, canon_ready = spawn_host_serve(alan_bin, ["--no-auto-mount"], env)
        try:
            # Must auto-isolate even when caller omits --isolated
            emb_proc, emb_ready = spawn_host_serve(
                alan_bin, ["--app-id", "slowpage", "--no-auto-mount"], env
            )
            try:
                assert canon_ready["socket"] != emb_ready["socket"]
                assert canon_ready["boot_id"] != emb_ready["boot_id"]
            finally:
                stop_host_serve(emb_proc)
            status = run_alan(alan_bin, ["host", "status", "--json"], env)
            assert b"ready" in status.stdout.lower(), status.stdout
        finally:
            stop_host_serve(canon_proc)
        print("PASS Journey 3: canonical host serve + embedded --app-id coexistence")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def journey_4_desktopfs(alan_bin: Path) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="tsc_j4_", dir="/tmp"))
    sock_dir = Path(tempfile.mkdtemp(prefix="tsc_s_", dir="/tmp"))
    os.chmod(sock_dir, 0o700)
    servers: list[tuple[socket.socket, threading.Event]] = []
    try:
        home = tmp / "home"
        for app, app_id, rel_dir in THINKSMART_APPS:
            d = home / rel_dir
            d.mkdir(parents=True, exist_ok=True)
            sock = sock_dir / f"{app}.sock"
            servers.append(start_mock_nsh_agent(sock, app_id, f"ref-{app}"))
            manifest = make_app_manifest(app, app_id, sock)
            validate_app_manifest_schema(manifest)
            mpath = d / "app.json"
            mpath.write_text(json.dumps(manifest), encoding="utf-8")
            os.chmod(mpath, 0o600)

        env = {**os.environ, "HOME": str(home), "TMPDIR": str(tmp)}
        env.pop("ALAN_DESKTOPFS_NSH_DISCOVERY_DIRS", None)
        proc = subprocess.Popen(
            [
                str(alan_bin),
                "__fileserver-desktop",
                "--allow-app",
                "systems.thinksmart.slowpage",
                "--allow-app",
                "systems.thinksmart.m3",
                "--allow-app",
                "systems.thinksmart.cadio",
            ],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            tag = 1
            rpc_buf = bytearray()
            for _, app_id, _ in THINKSMART_APPS:
                r1 = ap_rpc(
                    proc,
                    tag,
                    {"op": "walk", "fid": 0, "newfid": tag, "names": ["apps", app_id, "snapshot"]},
                    buf=rpc_buf,
                )
                assert r1.get("status") == "ok", f"walk failed for {app_id}: {r1}"
                r2 = ap_rpc(proc, tag + 1, {"op": "open", "fid": tag, "mode": "read"}, buf=rpc_buf)
                assert r2.get("status") == "ok", f"open failed for {app_id}: {r2}"
                r3 = ap_rpc(
                    proc, tag + 2, {"op": "read", "fid": tag, "offset": 0, "count": 65536}, buf=rpc_buf
                )
                assert r3.get("status") == "ok", f"read failed for {app_id}: {r3}"
                body = bytes(r3["response"]["data"]).decode()
                assert app_id in body, f"snapshot missing {app_id}: {body}"
                ap_rpc(proc, tag + 3, {"op": "clunk", "fid": tag}, buf=rpc_buf)
                tag += 4
        finally:
            if proc.stdin and not proc.stdin.closed:
                proc.stdin.close()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                _terminate_proc(proc)
        print("PASS Journey 4: desktopfs auto-discovers slowpage, m3, and cadio app.json")
    finally:
        for srv, stop in servers:
            stop.set()
            srv.close()
        shutil.rmtree(sock_dir, ignore_errors=True)
        shutil.rmtree(tmp, ignore_errors=True)


def journey_5_cadio(alan_bin: Path, cadio_bin: Path, cadio_repo: Path) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="tsc_j5_", dir="/tmp"))
    try:
        home = tmp / "home"
        proj = home / "Documents" / "cadio-contract"
        proj.mkdir(parents=True)
        env = os.environ.copy()
        env["HOME"] = str(home)
        env["TMPDIR"] = str(tmp)
        env["CADIO_BIN"] = str(cadio_bin)
        env["PATH"] = f"{cadio_bin.parent}:{alan_bin.parent}:{env.get('PATH', '')}"

        run_alan(alan_bin, ["q", "install", str(cadio_repo / "packages" / "cadio-fileserver")], env)
        run_alan(
            alan_bin,
            ["q", "enable", "cadio-fileserver", "--access", "ro", "--grant-dir", f"{proj}:ro"],
            env,
        )
        proc, ready = spawn_host_serve(alan_bin, [], env)
        try:
            ns_env = {**env, "ALAN_INSTANCE_RUNTIME_DIR": str(Path(ready["socket"]).parent)}
            cat = run_alan(alan_bin, ["ns", "cat", "/mnt/cadio/commands/catalog.json"], ns_env)
            assert len(cat.stdout) > 500, "expected full command catalog"
            run_alan(
                alan_bin,
                ["ns", "write", "/mnt/cadio/ctl"],
                ns_env,
                expect_ok=False,
                input_bytes=b'{"command":"doc.create_body","params":{}}',
            )
        finally:
            stop_host_serve(proc)
        print("PASS Journey 5: /mnt/cadio (:ro catalog read + write block)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def self_test(repos: dict[str, Path | None]) -> None:
    sock_dir = Path(tempfile.mkdtemp(prefix="tsc_st_", dir="/tmp"))
    os.chmod(sock_dir, 0o700)
    servers: list[tuple[socket.socket, threading.Event]] = []
    try:
        for app, app_id, _ in THINKSMART_APPS:
            sock = sock_dir / f"{app}.sock"
            assert len(str(sock).encode("utf-8")) < 96, f"socket path too long: {sock}"
            servers.append(start_mock_nsh_agent(sock, app_id, f"ref-{app}"))
            m = make_app_manifest(app, app_id, sock)
            validate_app_manifest_schema(m)
    finally:
        for srv, stop in servers:
            stop.set()
            srv.close()
        shutil.rmtree(sock_dir, ignore_errors=True)

    # Verify spawn_host_serve enforces its readiness timeout even when stdout blocks silently.
    stub_dir = Path(tempfile.mkdtemp(prefix="tsc_to_", dir="/tmp"))
    try:
        stub = stub_dir / "silent-alan"
        stub.write_text("#!/bin/sh\nsleep 30\n", encoding="utf-8")
        os.chmod(stub, 0o755)
        t0 = time.monotonic()
        try:
            spawn_host_serve(stub, [], os.environ.copy(), timeout=0.3)
        except AssertionError as exc:
            assert "timed out" in str(exc), f"unexpected error: {exc}"
            elapsed = time.monotonic() - t0
            assert elapsed < 3.0, f"timeout took too long: {elapsed:.2f}s"
        else:
            raise AssertionError("silent stub unexpectedly succeeded")

        # Verify ap_rpc enforces its response timeout and terminates a silent subprocess.
        silent_rpc = subprocess.Popen(
            [str(stub)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        t1 = time.monotonic()
        try:
            ap_rpc(silent_rpc, 1, {"op": "stat", "fid": 0}, timeout=0.3)
        except AssertionError as exc:
            assert "timed out" in str(exc), f"unexpected ap_rpc error: {exc}"
            assert silent_rpc.poll() is not None, "timed-out subprocess was not reaped"
            assert time.monotonic() - t1 < 3.0
        else:
            _terminate_proc(silent_rpc)
            raise AssertionError("silent ap_rpc unexpectedly succeeded")
    finally:
        shutil.rmtree(stub_dir, ignore_errors=True)

    validate_package_manifests(repos)
    print("verify-cross-repo-contract: self-test PASS")


def main() -> int:
    parser = argparse.ArgumentParser(description="ThinkSmart Systems Cross-Repo Contract Verifier")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--alan-bin", type=Path)
    parser.add_argument("--slowpage-bin", type=Path)
    parser.add_argument("--m3-bin", type=Path)
    parser.add_argument("--cadio-bin", type=Path)
    parser.add_argument("--alan-repo", type=Path)
    parser.add_argument("--slowpage-repo", type=Path)
    parser.add_argument("--m3-repo", type=Path)
    parser.add_argument("--cadio-repo", type=Path)
    args = parser.parse_args()

    repos = {
        "alan": args.alan_repo,
        "slowpage": args.slowpage_repo,
        "m3": args.m3_repo,
        "cadio": args.cadio_repo,
    }
    if args.self_test:
        self_test(repos)
        return 0

    for flag in ("alan_bin", "slowpage_bin", "m3_bin", "cadio_bin", "slowpage_repo", "m3_repo", "cadio_repo"):
        if getattr(args, flag) is None:
            parser.error(f"--{flag.replace('_', '-')} is required unless --self-test is set")

    validate_package_manifests(repos)
    journey_1_slowpage(args.alan_bin, args.slowpage_bin, args.slowpage_repo)
    journey_2_m3(args.alan_bin, args.m3_bin, args.m3_repo)
    journey_3_coexistence(args.alan_bin)
    journey_4_desktopfs(args.alan_bin)
    journey_5_cadio(args.alan_bin, args.cadio_bin, args.cadio_repo)
    print("ALL 5 CROSS-REPO CONTRACT JOURNEYS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
