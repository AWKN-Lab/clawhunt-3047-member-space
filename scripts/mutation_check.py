#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异自证：证明端到端测试真能抓住回归，不是恒绿。

A 相：原样跑 pytest，全过。
B 相：把 web/spaces.js 里向 URL 写筛选条件的那行换成空操作
     （筛选本身仍工作，但刷新后条件丢失），只跑 AC1 端到端测试，
     预期失败（刷新后筛选条件与结果不再保持）。
C 相：把 spaces.js 恢复原样（SHA256 须与 A 相前一致），再跑 pytest 全过。
任一相不符合预期即 exit 1。
用法：python3 scripts/mutation_check.py [python解释器]
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = ROOT / "web" / "spaces.js"
TARGET = 'history.replaceState(null, "", buildSearch(filters) || window.location.pathname);'
MUTATED = "// MUTATED: URL write removed — filter no longer persists across reload"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(py: str, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [py, "-m", "pytest", "-q", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=600,
    )


def main() -> int:
    py = sys.argv[1] if len(sys.argv) > 1 else sys.executable
    original = JS.read_text(encoding="utf-8")
    assert TARGET in original, "mutation anchor not found in web/spaces.js"
    sha_before = sha(JS)

    a = run(py, ["tests/"])
    print("A-phase:", a.stdout.strip().splitlines()[-1] if a.stdout.strip() else "")
    if a.returncode != 0:
        print("MUTATION CHECK: FAIL (A phase did not pass)")
        print(a.stdout[-2000:], a.stderr[-2000:])
        return 1

    JS.write_text(original.replace(TARGET, MUTATED), encoding="utf-8")
    try:
        b = run(py, ["tests/test_e2e.py::test_ac1_filter_persists_after_reload"])
    finally:
        JS.write_text(original, encoding="utf-8")
    sha_after = sha(JS)
    print("B-phase returncode:", b.returncode)
    b_failed_right = b.returncode != 0 and (
        "assert" in b.stdout or "Error" in b.stdout or "FAILED" in b.stdout
    )
    print("B-phase failed as expected:", b_failed_right)
    if not b_failed_right:
        print("MUTATION CHECK: FAIL (B phase did not go red)")
        print(b.stdout[-2000:], b.stderr[-2000:])
        return 1
    if sha_after != sha_before:
        print("MUTATION CHECK: FAIL (spaces.js not restored byte-identical)")
        return 1

    c = run(py, ["tests/"])
    print("C-phase:", c.stdout.strip().splitlines()[-1] if c.stdout.strip() else "")
    if c.returncode != 0:
        print("MUTATION CHECK: FAIL (C phase did not pass)")
        print(c.stdout[-2000:], c.stderr[-2000:])
        return 1

    print(f"MUTATION CHECK: PASS (spaces.js sha256 unchanged {sha_before[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
