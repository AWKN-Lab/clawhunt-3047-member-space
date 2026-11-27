"""pytest 共享夹具：生成静态页 + 本地 HTTP 伺服 dist/。"""
from __future__ import annotations

import functools
import http.server
import socketserver
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def site_url(tmp_path_factory):
    """生成页面并在临时端口伺服，返回 base url；会话结束关闭服务。"""
    import subprocess
    import sys

    gen = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_pages.py")],
        capture_output=True,
        text=True,
    )
    assert gen.returncode == 0, gen.stdout + gen.stderr
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(ROOT / "dist")
    )
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        httpd.shutdown()
        httpd.server_close()
