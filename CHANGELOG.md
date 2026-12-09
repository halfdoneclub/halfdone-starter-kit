# Changelog

## 현재 상태
<!-- /hfd:wrap이 매 세션 덮어씀. 15줄 이하. -->
| 트랙 | 상태 (2026-09-23) | 어디 |
|---|---|---|
| hfd v0.2.0 | 자리 계약(AGENTS.md 정본·맨 위 HANDOFF/DECISIONS·체크리스트 칸 없앰) — 갈래 `fix/rules-placement`, 아직 배포 안 함 | `plugins/hfd/.claude-plugin/plugin.json` |
| 남은 확인 | 윈도우 실기기 동작 | — |

## 세션 로그
<!-- ⚠️ APPEND ONLY — 아래 항목을 절대 삭제/수정하지 마세요. 새 항목은 이 줄 바로 아래에 추가합니다. -->
### 2026-12-09 — v0.2.0 자리 계약 (Claude·Codex 같이 쓰는 저장소에서 규칙이 CLAUDE.md 체크리스트 칸에 쌓이던 것)
- 원인: wrap·bootstrap이 반복 규칙을 CLAUDE.md 「체크리스트」 칸에 쌓게 해, Codex를 같이 쓰는 저장소에서 공통 규칙이 Codex가 못 읽는 CLAUDE.md에 27줄 쌓이고 날짜·사고 경위가 지침 파일에 누적됨
- 자리 계약 표(`harness/references/placement.md` 3절·`harness/SKILL.md`): 늘 지킬 규칙+「이 일이면 → 연다」=정본 지침 파일(AGENTS.md 있으면 그것) · 순서=스킬 · 규격=docs · 결정=docs/decisions(맨 위 DECISIONS.md 우선) · 다음 할 일=.claude/HANDOFF.md(맨 위 HANDOFF.md 우선) · 교훈=LESSONS. 근거: Claude Code memory 문서(@AGENTS.md import)·OpenAI Harness engineering(목차)·Vercel 실측(스킬만 56% 미열림)
- wrap: 반복 규칙을 「모든 일에 필요한가」로 가름 · 같은 뜻 grep 뒤 더함 · 메모리 폴더는 `--print-memory-dir`(git 공용 폴더 기준) · 작은 프로젝트에 AGENTS·LESSONS·HANDOFF·원문 억지로 안 만듦 / bootstrap: Codex도 쓰나 먼저 묻고 AGENTS.md 정본 틀 + 얇은 CLAUDE.md, 체크리스트 칸 없앰, 바이트 가드
- 검사기: 합산 32,768바이트 · @AGENTS.md 파일 맵 · 맨 위 HANDOFF(두 곳 FAIL) · 체크리스트 칸·스킬 안내 표·같은 규칙 줄 · references 없으면 원문 WARN / 훅: 맨 위 HANDOFF·MANDATORY 강제 없앰·없앤 교훈 빼기
- 다른 모델(Astra) 검수 지적 8건 반영: 교훈 빼기는 명시 표식만(제목 「(바뀜)」·줄 머리 `- 바뀜` — 「없앴다」·부분 `~~`는 안 봄) · 정본 = AGENTS.md 있으면 그것(import 없으면 따로 알림) · 스킬마다 정본 파일 표 행에 `이름` · 결정·조사·규칙만 생긴 프로젝트도 wrap 대상, quick도 새 결정이면 1b · LESSONS는 교훈이 생길 때만 · autoMemoryDirectory는 local > .claude/settings.json > 사용자 설정(명시 지정은 다른 폴더로 안 바꿈) · 질문은 사람이 있고 첫 말에 일이 없을 때만 · 같은 결정 두 번(DECISIONS.md 제목 겹침)도 FAIL
- 의도한 동작 변경: 기존 시험 18개 중 「키워드인데 원문 없음 → FAIL」은 `docs/references/` 있는 프로젝트에서만 FAIL, 없는 작은 프로젝트는 WARN(설계 12사례 ① — 작은 프로젝트에 원문 파일을 억지로 만들지 않음)
- 시험: 검사기 49/49(설계 12사례 번호 붙인 사례 + 스킬 글이 지시하는 결과물 조건 8개) · 훅 8/8 · 원문 4/4
- 시험 못 함: 실제 `/hfd:bootstrap`·`/hfd:wrap` 수행 결과(스킬은 모델이 글을 읽고 하는 일이라 기계 시험 불가 — 대신 스킬 글의 조건 문장과 결과물 검사기로 잼) · 관리 정책(policy)·`--settings`로 준 autoMemoryDirectory(위치가 실행마다 달라 검사기가 안 봄)
### 2026-10-04 — wrap 기록 누락 복구 (개선 전 wrap·뉴스 프로젝트 실사용 대비)
- 원인: 9/22 재작성·hfd 이식 때 HANDOFF 틀이 「할 일·확정·필독」만 남아 목표·맥락·막힌 것·승급 넘기기가 빠짐. 사용자 원문 저장은 어느 판에도 없었고 프로젝트 습관이었음 → halfdone-wiki-brain 첫 wrap이 얇게 나와 사용자 지적
- wrap: 1단계 f) 사용자 원문 전체 저장(`skills/wrap/scripts/export_user_verbatim.py`, quick에서도 필수) · 결정에 버린 안 · d) 저장소 안 산출물도 등록 · 2단계 기준 문서 상태 갱신 · HANDOFF 틀에 목표(원문)·막힌 것·읽는 순서·일하는 방법·하지 말 것 · 세션 로그 「무엇→왜→어디」 2~5줄 · 다른 프로젝트 교훈 검색 · 승급 「지금/넘기기/스킵」 · 보고 전 찾기 시험. (다른 세션의 미커밋 1단계 e) 용도·마감 포함)
- 검사기: 할 일 있는 HANDOFF 트랙에 목표·읽는 순서 없으면 FAIL, wrap 실행(키워드)일 때 최근 1일 사용자 원문 파일 없으면 FAIL. 시험 15/15
### 2026-09-23 — v0.1.0 첫 배포
- harness(공식 원문·자리표·검사기) · bootstrap · project-planner(하네스 인터뷰·기능 목록·plan mode 전환) · wrap(지도 정리·승급 제안·검사 후 커밋) · setup(준비물 설치·옛 cc-starter-kit 정리) · 훅 2개
- 확인: validate 엄격 통과 · 원문 누락 0/272 · 검사기 시험 11/11 · 흐름 시험(웹앱·콘텐츠) · setup 정리·복원 리허설
