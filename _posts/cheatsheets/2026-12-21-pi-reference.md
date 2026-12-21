---
title: "Pi 치트시트"
description: "Pi의 모델 선택, 도구 실행, 세션 저장·재개, 확장 설정, 비대화형 실행을 정리한다."
date: "2026-12-21 08:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["pi", "coding-agent"]
permalink: "/reference/tools/pi/"
render_with_liquid: false
---

Pi는 모델을 선택하고, 작업 디렉터리에서 파일을 읽거나 수정하는 도구를 연결해 주는 터미널 코딩 에이전트다. 아래 명령과 기본 단축키는 Pi 1.10.0 기준이다.

```text
작업 디렉터리     → 지침·설정·리소스 탐색
프롬프트·첨부 파일 → Pi → 선택한 모델에 요청
                        └─ 모델이 도구 요청 → Pi가 실행 → 결과를 모델에 전달
대화·도구 결과     → 로컬 세션에 저장 → 재개 시 활성 분기를 대화 이력으로 사용
```

## 설치하고 모델 선택하기

Node.js 22.19 이상이 마련되어 있다면 npm으로 설치할 수 있다. 다른 설치 방법은 [공식 Quickstart](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/quickstart.md)를 참고한다.

```sh
npm install -g --ignore-scripts @earendil-works/pi-coding-agent
pi --version
pi                       # 작업할 디렉터리에서 실행
```

Pi 입력창에서 `/login`으로 지원하는 제공자에 로그인하고, `/model` 또는 `Ctrl+L`로 모델을 고른다. 제공자가 요구하면 API 키를 설정한다. `/thinking`으로 추론 강도를 바꾸거나 `Shift+Tab`으로 지원하는 단계만 순환한다. 셸에서는 `pi --list-models`로 후보를 확인하고 `pi --model <provider/id>`로 실행 시 모델을 지정한다.

## 프롬프트와 도구 실행

| 입력 | 동작 |
|---|---|
| `Enter` / `Shift+Enter` | 프롬프트 전송 / 줄바꿈 |
| `@`로 파일 검색 | 프롬프트에 파일 첨부 |
| `Esc` | 현재 응답 중단 |
| `Alt+Enter` | 현재 작업이 끝난 뒤 보낼 요청 예약 |
| `Ctrl+O` | 도구 출력 펼치기·접기 |
| `!git status` / `!!git status` | 셸 명령을 실행하고 출력을 모델 이력에 포함 / 실행하되 출력을 모델에 보내지 않음 |
| `/hotkeys` | 현재 적용된 단축키 확인 |

기본 도구는 `read`, `bash`, `edit`, `write`다. Pi는 도구를 호출할 때마다 승인을 묻지 않는다. 조사만 맡길 때는 `pi --tools read,grep,find,ls --no-mcp`로 모델에 제공할 도구를 제한할 수 있다. **이 옵션은 운영체제 샌드박스가 아니다.** 익숙하지 않은 프로젝트는 프로젝트 설정과 패키지를 검토한 뒤 신뢰하고, 무인 실행은 별도 격리 환경에서 한다.

## 세션 저장·재개

Pi는 대화를 기본적으로 `~/.pi/agent/sessions/`에 작업 디렉터리별로 저장한다. `--no-session`으로 시작하면 종료 후 재개할 수 없다.

**자주 쓰는 세션 찾기:** 기본 목록에는 상단 고정 기능이 없다. Pi 입력창에서 `/name release-check`처럼 이름을 붙인다. `/resume` 또는 셸의 `pi -r`로 목록을 연 뒤 `Ctrl+N`을 누르면 이름 있는 세션만 표시된다. 이름 일부를 입력해 검색한다. 목록에서 `Tab`은 다른 디렉터리의 세션까지 포함하고, `Ctrl+P`는 경로 표시를 전환한다.

| 할 일 | 명령 |
|---|---|
| 현재 디렉터리의 가장 최근 세션 재개 | 셸: `pi -c` (`--continue`) |
| 저장된 세션 직접 열기 | 셸: `pi --session <경로 또는 ID>`; 현재 세션의 값은 `/session`에서 확인 |
| 작업용 이름으로 같은 세션을 반복해서 열기 | 셸: `pi --session-id release-check`; 현재 디렉터리에 없으면 생성 |
| 세션 이름 변경·삭제 | 세션 목록: `Ctrl+R` / `Ctrl+D` |
| 새로 시작 | `/new` |
| 이전 지점으로 돌아가기 / 별도 세션으로 분기 | `/tree` / `/fork`; 현재 분기를 새 세션에 복사하려면 `/clone` |
| 모델에 보내는 오래된 이력 요약 | `/compact [지시]`; 원본 세션 기록은 남는다 |
| 로컬 파일로 내보내기 | `/export` (HTML 또는 JSONL); 파일 내용과 도구 출력이 포함될 수 있으니 공유 전에 검토 |

`/name`은 표시 이름만 바꾼다. `--session-id`는 저장된 세션을 식별하는 값이다. 목록에서 재개하면 해당 세션의 작업 디렉터리로 돌아간다. 다른 디렉터리에서 `--session`에 ID만 넘기면 현재 디렉터리로 복제할지 묻는 경우가 있으므로, 원래 세션을 열려면 목록에서 선택하거나 파일 경로를 지정한다. 자세한 동작은 [세션 공식 문서](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/sessions.md)를 참고한다.

## 설정과 확장

사용자 설정은 `~/.pi/agent/`, 프로젝트 설정은 `.pi/`에 둔다. 프로젝트 리소스는 신뢰를 부여한 뒤 로드된다. 다만 디렉터리의 `AGENTS.md` 같은 지침 파일 탐색은 프로젝트 신뢰 여부와 별개다.

| 바꿀 대상 | 파일 또는 위치 |
|---|---|
| 기본 모델·도구·리소스 경로 | `settings.json` 또는 `/settings` |
| 기본 단축키·사용자 지정 모델 | 사용자 `keybindings.json` / `models.json` |
| 디렉터리에서 따를 지침 | `AGENTS.md` 등 컨텍스트 파일 |
| 반복 프롬프트 / 필요할 때 읽는 작업 절차 | `prompts/`의 프롬프트 템플릿 / `skills/`의 `SKILL.md` (`/skill:<이름>`) |
| 새 명령·도구·이벤트 처리 / 외형 | `extensions/` / `themes/` |
| 외부 MCP 서버 | `mcp.json`; Pi에서 `/mcp`로 상태와 인증 관리 |

설정·리소스를 바꾼 뒤 `/reload`로 다시 읽는다. 개별 확장을 한 번만 로드하려면 `pi -e ./extension.ts`를 사용한다. 패키지는 확장·스킬·템플릿·테마를 묶어 배포한다. 신뢰하는 소스에 한해 `pi install <소스>`로 설치하고, `pi list`와 `pi remove <소스>`로 관리한다. `pi install -l <소스>`는 프로젝트 설정에 기록한다.

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 패키지 탐색 | [Pi Package Gallery](https://pi.dev/packages) | npm에 배포된 Pi 패키지 검색 |
| 확장 | [pi-extensions](https://github.com/clang-engineer/pi-extensions) | 알림·작업 반복 등 Pi 기능 추가 |
| 포크 | [Oh My Pi](https://github.com/can1357/oh-my-pi) | 도구를 더 많이 기본 제공하는 별도 CLI. Pi 패키지가 그대로 호환된다고 가정하지 않는다. |

## 셸과 프로그램에서 실행

```sh
pi -p --no-session @README.md '문서의 핵심을 세 줄로 요약해 줘'
pi --mode json --no-session '사용 가능한 도구를 설명해 줘' > events.jsonl
```

`-p`는 최종 응답을 표준 출력에 쓰고 종료한다. `--mode json`은 도구 호출 등을 포함한 이벤트를 JSON Lines로 출력한다. 다른 프로그램에서 양방향으로 제어하려면 `--mode rpc`, 앱 내부에 포함하려면 SDK를 사용한다. `--no-session`은 저장만 막으며 도구 실행 권한은 제한하지 않는다.

공식 문서: [CLI](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/cli.md) · [슬래시 명령](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/slash-commands.md) · [키맵](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/keybindings.md) · [설정](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/configuration.md) · [패키지](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/packages.md)

관련 글: [OMP와 Pi 비교](../ai/2026-11-04-omp-vs-pi-coding-agent.md)
