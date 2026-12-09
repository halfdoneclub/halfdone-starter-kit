#!/usr/bin/env python3
"""session-start-context.sh 시험 — 임시 폴더에 HANDOFF·LESSONS를 만들고 훅 출력을 확인한다.

실행: python3 tests/test_session_start.py   (실패가 있으면 종료 코드 1)
"""
from __future__ import annotations

import datetime as dt
import os
import re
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

### 중복 요청 교훈 #coding
중복 요청을 없앴다. 요청 ID로 재시도를 차단한다.

### 부분 취소선 교훈 #coding
~~옛 이름~~ 새 이름으로 부른다.

### 제목표식 교훈 (바뀜) #coding
예전 방식 하나.

### 줄머리표식 교훈 #coding
예전 방식 둘.
- 바뀜: 2026-12-09 새 규칙으로 대체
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
    ("사람 없는 자동화 — 질문·강제 문구 없음", {"HANDOFF.md": HANDOFF}, ["do that task right away", "never ask anything"],
     ["Where should we start", "MANDATORY"]),
    ("교훈: 일반 낱말 「없앴다」·부분 ~~ 는 그대로 주입(오탐 없음)", {"Retros/LESSONS.md": LESSONS},
     ["살아 있는 교훈", "중복 요청 교훈", "부분 취소선 교훈"], []),
    ("교훈: 제목 「(바뀜)」 표식은 뺌", {"Retros/LESSONS.md": LESSONS}, ["살아 있는 교훈"], ["제목표식 교훈"]),
    ("교훈: 줄 머리 `- 바뀜` 표식은 뺌", {"Retros/LESSONS.md": LESSONS}, ["살아 있는 교훈"], ["줄머리표식 교훈"]),
]


def unconditional_questions(out: str) -> list[str]:
    """질문하라는 줄은 「사람이 있을 때」 조건과 함께여야 한다 — 무인 실행 금지 줄과 충돌하지 않게(⑫)."""
    lines = out.splitlines()
    bad = []
    for i, ln in enumerate(lines):
        if re.search(r"\bask\b", ln, re.I) and "never ask" not in ln and "person is present" not in " ".join(lines[i:i + 2]):
            bad.append(ln)
    return bad


def main() -> int:
    bad = 0
    for name, files, want, unwanted in CASES:
        out = hook(files)
        miss = [w for w in want if w not in out] + [f"(없어야 함) {u}" for u in unwanted if u in out]
        bad += bool(miss)
        print(("PASS " if not miss else "FAIL ") + name + ("" if not miss else f"  — {miss}"))
    stray = unconditional_questions(hook({"HANDOFF.md": HANDOFF}))
    bad += bool(stray)
    print(("PASS " if not stray else "FAIL ") + "질문 지시는 「사람이 있고 첫 말에 일이 없을 때」 조건과 함께만"
          + ("" if not stray else f"  — {stray}"))
    total = len(CASES) + 1
    print(f"\n{total - bad}/{total} 통과")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
