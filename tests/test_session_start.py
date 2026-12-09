#!/usr/bin/env python3
"""session-start-context.sh 시험 — 임시 폴더에 HANDOFF·LESSONS를 만들고 훅 출력을 확인한다.

실행: python3 tests/test_session_start.py   (실패가 있으면 종료 코드 1)
"""
from __future__ import annotations

import datetime as dt
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "plugins/hfd/hooks/session-start-context.sh"
OLD = (dt.date.today() - dt.timedelta(days=5)).isoformat()
HANDOFF = f"# HANDOFF\nupdated: {OLD}\n\n## 지난 세션\n- 하던 일: 맨위핸드오프내용\n"
LESSONS = """# 교훈

## 작업
### 살아 있는 교훈 #coding
지금도 지키는 것.

### 옛 교훈 #coding
예전 방식.
- 바뀜: 2026-12-09 없앴다 — 새 규칙으로 대체
"""


def hook(files: dict[str, str]) -> str:
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        conf = root / "_conf"  # 사용자 설정에 옛 훅이 있으면 건너뛰므로 빈 설정 폴더로
        conf.mkdir()
        env = {**os.environ, "CLAUDE_CONFIG_DIR": str(conf)}
        r = subprocess.run(["bash", str(HOOK)], cwd=root, env=env, capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr
        return r.stdout


CASES = [
    # (이름, 파일, 있어야 할 문구, 없어야 할 문구)
    ("맨 위 HANDOFF.md 내용을 주입", {"HANDOFF.md": HANDOFF}, ["맨위핸드오프내용"], ["<handoff-conflict>"]),
    ("HANDOFF 두 곳이면 경고", {"HANDOFF.md": HANDOFF, ".claude/HANDOFF.md": HANDOFF.replace("맨위", "킷자리")},
     ["<handoff-conflict>", "맨위핸드오프내용"], ["킷자리핸드오프내용"]),
    ("킷 자리 .claude/HANDOFF.md만 있어도 주입(기존 동작)", {".claude/HANDOFF.md": HANDOFF}, ["맨위핸드오프내용", "Last session"], []),
    ("사람 없는 자동화 — 질문·강제 문구 없음", {"HANDOFF.md": HANDOFF}, ["do that task right away"], ["Where should we start", "MANDATORY"]),
    ("없앤 교훈은 주입 안 함", {"Retros/LESSONS.md": LESSONS}, ["살아 있는 교훈"], ["옛 교훈"]),
]


def main() -> int:
    bad = 0
    for name, files, want, unwanted in CASES:
        out = hook(files)
        miss = [w for w in want if w not in out] + [f"(없어야 함) {u}" for u in unwanted if u in out]
        bad += bool(miss)
        print(("PASS " if not miss else "FAIL ") + name + ("" if not miss else f"  — {miss}"))
    print(f"\n{len(CASES) - bad}/{len(CASES)} 통과")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
