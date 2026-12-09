#!/usr/bin/env python3
"""harness_check.py 새 항목 시험 — 가짜 프로젝트를 임시 폴더에 만들어 PASS/FAIL을 확인한다.

실행: python3 tests/test_harness_check.py   (실패가 있으면 종료 코드 1)
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

CHECK = Path(__file__).resolve().parent.parent / "plugins/hfd/skills/harness/scripts/harness_check.py"

GOOD_CLAUDE = """# 테스트 프로젝트

## 파일 맵
- [docs/index.md](docs/index.md) — 문서 지도
- [CHANGELOG.md](CHANGELOG.md) — 현재 상태 + 세션 기록
"""
GOOD_DOCS_INDEX = """# docs
- [PRD.md](PRD.md) — 기획
- [contracts/](contracts/index.md) — 계약
"""
GOOD_PRD = """# 테스트

## 문제 정의
- 해결하는 문제: 계약서를 한곳에서 찾기 어렵다
- 성공 기준: done when 거래처 이름으로 계약서를 3초 안에 연다

## 하네스 설정
- 프로젝트 성격: 웹앱
- 검증 수단: 테스트 + 브라우저 자동 클릭 확인
- 꼭 막을 것: 테스트가 실패하면 완료 금지
- 평가 방식: 기능이 실제로 동작하는지 별도 확인

## 기능 목록
| 기능 | 확인 방법 | 상태 |
|---|---|---|
| 거래처 검색 | 이름 입력 → 목록에 표시 | 실패 |
"""
import datetime as _dt
_TODAY = _dt.date.today().isoformat()
HANDOFF_THIN = f"""# HANDOFF
updated: {_TODAY}

## 트랙
- [ ] 할 일 하나
"""
LAST = """## 지난 세션 (2026-10-06 00:00)
- 하던 일: [트랙] 계약서 검색 화면을 만들던 중
- 끝낸 것: 검색창 `src/search.tsx`
- 멈춘 곳·첫 행동: 결과 정렬 전 → 정렬 기준을 사용자에게 묻기

"""
HANDOFF_GOOD = f"""# HANDOFF
updated: {_TODAY}

{LAST}## 트랙
목표(사용자 원문): "계약서를 빨리 찾고 싶다"
- [ ] 할 일 하나
**읽는 순서:** 1. `docs/PRD.md`
"""
CHANGELOG = """# Changelog

## 현재 상태
| 트랙 | 상태 | 어디 |
|---|---|---|

## 세션 로그
<!-- ⚠️ APPEND ONLY — 아래 항목을 절대 삭제/수정하지 마세요. 새 항목은 이 줄 바로 아래에 추가합니다. -->
"""


def make(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def run(root: Path, extra: list[str] | None = None) -> tuple[int, str]:
    mem = root / "_mem"
    mem.mkdir(exist_ok=True)
    (mem / "MEMORY.md").write_text("# 메모리\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(CHECK), "--project", str(root), "--memory", str(mem)] + (extra or []),
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


def base() -> dict[str, str]:
    return {
        "CLAUDE.md": GOOD_CLAUDE,
        "CHANGELOG.md": CHANGELOG,
        "docs/index.md": GOOD_DOCS_INDEX,
        "docs/PRD.md": GOOD_PRD,
        "docs/contracts/index.md": "# contracts\n- [a사.md](a사.md) — A사 계약\n",
        "docs/contracts/a사.md": "# A사\n",
    }


REFS_DIR = {"docs/references/index.md": "# references\n", "docs/index.md": GOOD_DOCS_INDEX + "- [references/](references/index.md) — 근거\n"}
_OLD = (_dt.date.today() - _dt.timedelta(days=5)).isoformat()
AGENTS_CLAUDE = "@AGENTS.md\n\n## Claude Code 전용\n- plan mode로 계획을 먼저 확인받는다\n"
RULE = "- 배포 전에는 단위 시험과 화면 확인을 모두 통과한 판만 올리고 결과를 기록에 남긴다\n"


def skill(name: str, body: str = "") -> str:
    return f"---\nname: {name}\ndescription: {name} 순서\n---\n# {name}\n{body}"


def table(*names: str) -> str:
    """「이 일이면 → 연다」 표 — 스킬마다 한 행."""
    return "\n## 이 일이면 → 연다\n| 이 일이면 | 연다 |\n|---|---|\n" + "".join(f"| {n} 일 | `{n}` 스킬 |\n" for n in names)


AGENTS_WITH = lambda *names, extra="": GOOD_CLAUDE + table(*names) + extra  # noqa: E731 — AGENTS.md 정본 판
DECISION = "## 2026-12-09 판매중지는 훈련장 먼저\n- 결정: 판매중지 응대는 훈련장에서 확인한 뒤에만 운영판에 올린다\n"

CASES = [
    # (이름, 바꿀 파일들, 기대 종료 코드, 결과에 있어야 할 문구)
    ("정상 — 고유 폴더(contracts)가 있어도 통과", {}, 0, "문서 지도 (docs/)"),
    ("CLAUDE.md 201줄", {"CLAUDE.md": GOOD_CLAUDE + "\n" * 200}, 1, "CLAUDE.md 길이"),
    ("파일 맵 칸 없음", {"CLAUDE.md": "# 테스트\n"}, 1, "「## 파일 맵」 칸 없음"),
    ("파일 맵에 docs/index.md 없음", {"CLAUDE.md": "# 테스트\n\n## 파일 맵\n- [CHANGELOG.md](CHANGELOG.md)\n"}, 1, "docs/index.md가 파일 맵에 없음"),
    ("고아 문서", {"docs/contracts/b사.md": "# B사\n"}, 1, "index.md에 없는 항목"),
    ("폴더에 index.md 없음", {"docs/designs/final.md": "# 최종\n", "docs/index.md": GOOD_DOCS_INDEX + "- [designs/](designs/final.md) — 디자인\n"}, 1, "docs/designs/ 에 index.md 없음"),
    ("깨진 링크", {"docs/index.md": GOOD_DOCS_INDEX + "- [없음.md](없음.md)\n"}, 1, "깨진 링크"),
    ("하네스 설정 빈 칸", {"docs/PRD.md": GOOD_PRD.replace("평가 방식: 기능이 실제로 동작하는지 별도 확인", "평가 방식:")}, 1, "평가 방식 비어 있음"),
    ("기능 확인 방법 빈 칸", {"docs/PRD.md": GOOD_PRD.replace("| 거래처 검색 | 이름 입력 → 목록에 표시 | 실패 |", "| 거래처 검색 |  | 실패 |")}, 1, "확인 방법 빈 줄"),
    ("archive는 등록 안 해도 됨", {"docs/archive/old.md": "# 옛날\n"}, 0, "문서 지도 (docs/)"),
    ("HANDOFF 할 일만 있고 목표·읽는 순서 없음", {".claude/HANDOFF.md": HANDOFF_THIN}, 1, "HANDOFF 맥락 칸"),
    ("HANDOFF 목표·읽는 순서 있음", {".claude/HANDOFF.md": HANDOFF_GOOD}, 0, "할 일 있는 트랙 모두 목표·읽는 순서 있음"),
    ("HANDOFF 지난 세션 칸 없음", {".claude/HANDOFF.md": HANDOFF_GOOD.replace(LAST, "")}, 1, "「## 지난 세션」 칸 없음"),
    ("HANDOFF 지난 세션 첫 행동 빈 칸", {".claude/HANDOFF.md": HANDOFF_GOOD.replace("멈춘 곳·첫 행동: 결과 정렬 전 → 정렬 기준을 사용자에게 묻기", "멈춘 곳·첫 행동:")}, 1, "첫 행동 비어 있음"),
    ("HANDOFF 지난 세션 칸 있음", {".claude/HANDOFF.md": HANDOFF_GOOD}, 0, "하던 일·끝낸 것·첫 행동 있음"),
    # 기존 「키워드인데 원문 없음 → 1」은 원문 폴더가 있는 프로젝트 판으로 유지. 없는 판은 12사례 ①(작은 프로젝트)에 따라 WARN으로 의도 변경
    ("wrap 실행(키워드)인데 사용자 원문 없음 — docs/references/ 있는 프로젝트", {"__extra__": "--keywords 테스트", **REFS_DIR}, 1, "| FAIL | 사용자 원문"),
    ("wrap 실행(키워드)인데 사용자 원문 없음 — docs/references/ 없는 프로젝트는 WARN", {"__extra__": "--keywords 테스트"}, 0, "| WARN | 사용자 원문"),
    ("wrap 실행(키워드) + 사용자 원문 있음", {"__extra__": "--keywords 테스트", "docs/references/index.md": "# references\n- [2026-10-04-user-verbatim.md](2026-10-04-user-verbatim.md) — 원문\n", "docs/references/2026-10-04-user-verbatim.md": "# 원문\n", "docs/index.md": GOOD_DOCS_INDEX + "- [references/](references/index.md) — 근거\n"}, 0, "| PASS | 사용자 원문"),
    # ---- 0.2.0 자리 계약 — 설계 12사례(번호) ----
    ("① Claude만 쓰는 작은 프로젝트(AGENTS·LESSONS·HANDOFF·references 없음)", {"__extra__": "--keywords 테스트"}, 0, "| PASS | 키워드 '테스트'"),
    ("② CLAUDE.md=@AGENTS.md, 파일 맵은 AGENTS.md에", {"CLAUDE.md": AGENTS_CLAUDE, "AGENTS.md": GOOD_CLAUDE}, 0, "모두 존재 | AGENTS.md:"),
    ("② CLAUDE.md와 AGENTS.md 둘 다 파일 맵 — 합쳐서 docs/index.md를 찾음", {"CLAUDE.md": AGENTS_CLAUDE + "\n## 파일 맵\n- [CHANGELOG.md](CHANGELOG.md)\n", "AGENTS.md": GOOD_CLAUDE}, 0, "링크 3개 모두 존재"),
    ("③ 맨 위 HANDOFF.md 날짜가 지남", {"HANDOFF.md": HANDOFF_GOOD.replace(_TODAY, _OLD)}, 1, "| FAIL | HANDOFF 날짜"),
    ("③ 맨 위 HANDOFF.md 킷 꼴 칸 문제는 WARN", {"HANDOFF.md": HANDOFF_THIN}, 0, "| WARN | HANDOFF 맥락 칸"),
    ("④ HANDOFF 두 곳", {"HANDOFF.md": HANDOFF_GOOD, ".claude/HANDOFF.md": HANDOFF_GOOD}, 1, "| FAIL | HANDOFF 두 곳"),
    ("⑤ 첫 마무리 뒤 — 규칙 한 줄·결정 하나", {"CLAUDE.md": AGENTS_CLAUDE, "AGENTS.md": AGENTS_WITH("deploy", extra=RULE), "DECISIONS.md": "# 결정\n" + DECISION, ".claude/skills/deploy/SKILL.md": skill("deploy")}, 0, "| PASS | 같은 규칙 줄"),
    ("⑤ 두 번째 마무리가 같은 규칙 줄을 다시 더함", {"CLAUDE.md": AGENTS_CLAUDE, "AGENTS.md": AGENTS_WITH("deploy", extra=RULE + RULE), ".claude/skills/deploy/SKILL.md": skill("deploy")}, 1, "| FAIL | 같은 규칙 줄"),
    ("⑤ 두 번째 마무리가 같은 결정을 다시 넣음", {"CLAUDE.md": AGENTS_CLAUDE, "AGENTS.md": AGENTS_WITH("deploy"), "DECISIONS.md": "# 결정\n" + DECISION + DECISION, ".claude/skills/deploy/SKILL.md": skill("deploy")}, 1, "| FAIL | 같은 규칙 줄"),
    ("⑤ 같은 규칙 줄이 지침 파일과 스킬에 두 번", {"CLAUDE.md": GOOD_CLAUDE + table("deploy") + RULE, ".claude/skills/deploy/SKILL.md": skill("deploy", RULE)}, 1, "| FAIL | 같은 규칙 줄"),
    ("⑥ 결정만 생긴 세션 — 키워드가 DECISIONS.md에만", {"__extra__": "--keywords 판매중지결정", "DECISIONS.md": "# 결정\n## 2026-12-09 판매중지결정\n"}, 0, "| PASS | 키워드 '판매중지결정'"),
    ("⑨ 특정 일 규칙 = 스킬 본문 + AGENTS.md 표 한 행 → 통과", {"CLAUDE.md": AGENTS_CLAUDE, "AGENTS.md": AGENTS_WITH("deploy"), ".claude/skills/deploy/SKILL.md": skill("deploy", RULE)}, 0, "| PASS | 스킬 안내 표"),
    ("⑨ AGENTS 있고 CLAUDE.md에 체크리스트 칸", {"CLAUDE.md": AGENTS_CLAUDE + "\n## 체크리스트\n- [ ] 무엇\n", "AGENTS.md": GOOD_CLAUDE}, 1, "| FAIL | CLAUDE.md 체크리스트 칸"),
    ("⑨ 스킬이 지침 파일에 하나도 안 나옴", {".claude/skills/deploy/SKILL.md": skill("deploy")}, 1, "| FAIL | 스킬 안내 표"),
    ("⑨ 스킬 2개 중 1개만 표에 — 빠진 이름을 FAIL로", {"CLAUDE.md": GOOD_CLAUDE + table("deploy"), ".claude/skills/deploy/SKILL.md": skill("deploy"), ".claude/skills/review/SKILL.md": skill("review")}, 1, "표 행에 없음: review"),
    ("⑨ AGENTS 있는데 스킬이 CLAUDE.md 표에만", {"CLAUDE.md": AGENTS_CLAUDE + table("deploy"), "AGENTS.md": GOOD_CLAUDE, ".claude/skills/deploy/SKILL.md": skill("deploy")}, 1, "AGENTS.md 「이 일이면 → 연다」 표 행에 없음: deploy"),
    ("⑨ 스킬 이름이 표가 아닌 줄글에만", {"CLAUDE.md": GOOD_CLAUDE + "\n- 배포할 때는 `deploy` 스킬을 연다\n", ".claude/skills/deploy/SKILL.md": skill("deploy")}, 1, "표 행에 없음: deploy"),
    ("⑨ 스킬이 CLAUDE.md 안내 표에 있음(Claude만)", {"CLAUDE.md": GOOD_CLAUDE + table("deploy"), ".claude/skills/deploy/SKILL.md": skill("deploy")}, 0, "| PASS | 스킬 안내 표"),
    ("⑩ 3줄짜리 40KB CLAUDE.md", {"CLAUDE.md": "# 큰 파일\n## 파일 맵\n- [docs/index.md](docs/index.md) — " + "가" * 14000 + "\n"}, 1, "| FAIL | 지침 파일 크기"),
    ("⑩ 3줄짜리 40KB CLAUDE.md도 --rules-max-bytes를 키우면 통과", {"__extra__": "--rules-max-bytes 60000", "CLAUDE.md": "# 큰 파일\n## 파일 맵\n- [docs/index.md](docs/index.md) — " + "가" * 14000 + "\n"}, 0, "| PASS | 지침 파일 크기"),
    ("⑩ 따로는 한도 안, 두 파일 합산은 넘음", {"CLAUDE.md": AGENTS_CLAUDE + "\n## 파일 맵\n- [docs/index.md](docs/index.md) — " + "가" * 6000 + "\n", "AGENTS.md": "# 정본\n- " + "나" * 6000 + "\n"}, 1, "| FAIL | 지침 파일 크기"),
    ("bootstrap 틀의 형식 예시(코드 표시 안 링크)는 링크로 안 셈", {"docs/index.md": GOOD_DOCS_INDEX + "형식: `- [이름](경로) — 한 줄 설명`\n\n```markdown\n- [예시](없는파일.md)\n```\n"}, 0, "문서 지도 (docs/)"),
]


def git(*args: str, cwd: Path) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def memdir(project: Path, conf: Path) -> str:
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(conf)}  # 이 맥 사용자 설정이 끼지 않게
    r = subprocess.run([sys.executable, str(CHECK), "--project", str(project), "--print-memory-dir"],
                       capture_output=True, text=True, encoding="utf-8", check=True, env=env)
    return r.stdout.strip()


def test_print_memory_dir() -> list[str]:
    """⑪ git worktree 두 곳이 같은 메모리 폴더 · 설정 우선순위 local > project(.claude/settings.json) > 사용자."""
    errors = []
    with tempfile.TemporaryDirectory() as t:
        repo, wt, conf = Path(t) / "repo", Path(t) / "wt", Path(t) / "conf"
        repo.mkdir()
        conf.mkdir()
        git("init", "-q", cwd=repo)
        git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init", cwd=repo)
        git("worktree", "add", "-q", str(wt), cwd=repo)
        a, b = memdir(repo, conf), memdir(wt, conf)
        if a != b:
            errors.append(f"worktree 메모리 폴더가 다름: {a} ≠ {b}")
        if not a.endswith("-repo/memory"):
            errors.append(f"본 작업 폴더 기준이 아님: {a}")
        steps = [
            (conf / "settings.json", "~/user-mem", "사용자 settings.json"),
            (repo / ".claude/settings.json", "~/project-mem", ".claude/settings.json 이 사용자 설정을 이김"),
            (repo / ".claude/settings.local.json", "~/local-mem", "settings.local.json 이 .claude/settings.json 을 이김"),
        ]
        for path, val, what in steps:
            path.parent.mkdir(exist_ok=True)
            path.write_text(f'{{"autoMemoryDirectory": "{val}"}}', encoding="utf-8")
            got = memdir(repo, conf)
            if got != os.path.expanduser(val):  # 지정한 폴더가 없어도 그대로(다른 폴더로 바꾸지 않음)
                errors.append(f"{what}: 기대 {val} · 실제 {got}")
    return errors


def section_text(md: str, start: str, stop: str = "\n### ") -> str:
    i = md.index(start)
    j = md.find(stop, i + len(start))
    return md[i:j if j != -1 else len(md)]


def test_skill_docs() -> list[tuple[str, bool]]:
    """스킬 수행 자체는 시험할 수 없다 — 대신 스킬 글이 지시하는 결과물 조건을 잰다(①⑤⑥·지적 2·4·6)."""
    skills = CHECK.parent.parent.parent
    boot = (skills / "bootstrap/SKILL.md").read_text(encoding="utf-8")
    wrap = (skills / "wrap/SKILL.md").read_text(encoding="utf-8")
    step5 = section_text(boot, "### Step 5")
    upgrade = section_text(boot, "## Upgrade Mode", "\n## ")
    return [
        ("① bootstrap: Retros/LESSONS.md는 필요할 때만 만든다(Step 5)", "필요할 때만" in step5 and "만들지 않는다" in step5),
        ("① bootstrap: 파일 맵의 LESSONS 줄은 조건부", all("(교훈이 생기면)" in ln for ln in boot.splitlines() if ln.startswith("- [Retros/LESSONS.md]"))),
        ("① bootstrap: upgrade가 LESSONS를 무조건 만들지 않음", "`Retros/LESSONS.md`, `docs/index.md`) → create" not in upgrade and "LESSONS" in upgrade),
        ("① bootstrap: AGENTS.md는 Codex 「예」일 때만", "아니오 → 지금처럼 `CLAUDE.md` 하나" in boot),
        ("지적 2 wrap: AGENTS.md가 있으면 정본(존재로 판단), import 없으면 따로 알림", "`AGENTS.md`가 있으면 `AGENTS.md`" in wrap and "@AGENTS.md`를 넣자고 알린다" in wrap),
        ("지적 4·⑥ wrap: 결정·조사·규칙만 생긴 프로젝트도 대상", "결정·조사 결론·반복 규칙만 생긴 프로젝트도" in wrap),
        ("지적 4·⑥ wrap: quick에서도 새 결정이 있으면 1b", "새 결정이 있으면 1b는 한다" in wrap),
        ("지적 7 wrap: 명시 지정 메모리 폴더는 다른 폴더로 바꾸지 않음", "명시 지정이면 다른 폴더를 찾지 않는다" in wrap),
    ]


def main() -> int:
    bad = 0
    for name, change, want_code, want_text in CASES:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            files = base()
            files.update(change)
            extra = files.pop("__extra__", "").split()
            make(root, files)
            code, out = run(root, extra)
            ok = code == want_code and want_text in out
            bad += not ok
            print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  (종료 {code}, 기대 {want_code})"))
            if not ok:
                print("\n".join(l for l in out.splitlines() if l.startswith("| FAIL") or l.startswith("| WARN")))
    errors = test_print_memory_dir()
    print(("PASS " if not errors else "FAIL ") + "⑪ --print-memory-dir: worktree 두 곳 같은 경로 · 설정 우선순위(local > project > 사용자)")
    for e in errors:
        print("  " + e)
    bad += bool(errors)
    docs = test_skill_docs()
    for name, ok in docs:
        bad += not ok
        print(("PASS " if ok else "FAIL ") + name)
    total = len(CASES) + 1 + len(docs)
    print(f"\n{total - bad}/{total} 통과")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
