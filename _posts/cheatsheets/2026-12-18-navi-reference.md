---
title: "navi — 인터랙티브 치트시트와 명령어 템플릿"
description: "작업 템플릿 검색과 동적 인자 선택·명령 완성."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["navi"]
permalink: "/reference/tools/navi/"
render_with_liquid: false
---

> navi는 등록된 작업을 검색하고, 실행 시점에 인자를 채워 셸 명령을 완성하는 CLI 도구다. fzf 또는 skim을 선택 인터페이스로 사용한다.

## 전체 작동 모델 — 작업 선택에서 명령 완성까지

```text
Cheatsheet sources (로컬 .cheat / .cheat.md 또는 명령별 외부 조회)
        │ 작업 정의
        ▼
Cheat selection (fzf / skim)
        │ 선택된 명령 템플릿
        ▼
Variable resolution ──> 후보 생성 명령 ──> stdout ──> 선택 UI
        │                    ▲                         │
        │                    └── 앞서 결정된 인자 ──────┘
        │ 직접 입력 또는 선택값 가공
        ▼
Command rendering
        ├─ CLI: 실행
        ├─ --print: stdout
        └─ Shell / tmux widget: 명령줄 삽입
```

명령 자체를 자동완성하는 것이 아니라 **작업을 선택한 후 필요한 인자를 결정**한다. 후보 생성 명령은 navi가 실행하고 선택 인터페이스는 fzf 등이 담당한다. 셸 위젯은 완성된 명령을 검토·수정할 수 있게 한다.

## 1. Cheat — 작업과 문법

```sh
% linux, permission

# Check user information
id <user>

$ user: getent passwd | cut -d: -f1
```

| 문법 | 역할 |
|---|---|
| `%` | 태그와 컨텍스트 시작 |
| `#` | 작업 설명 |
| 일반 행 | 실행할 명령 또는 여러 줄 스니펫 |
| `<var>` | 채울 변수 (영숫자와 밑줄) |
| `$ var: command` | 변수 후보 생성 |
| `@` | 다른 태그 컨텍스트의 변수 재사용 |
| `;` | 메타 주석 |

`<var>`에 대응하는 후보 정의가 없으면 값을 직접 입력한다. 여러 줄 명령과 Markdown 코드 블록도 사용할 수 있다.

## 2. Variable — 입력과 동적 후보

```sh
% linux, network

# Find listener by port
ss -lntp 'sport = :<port>'

% systemd

# Show service logs
journalctl -u <service> -n <lines>

$ service: systemctl list-units --type=service --all --no-legend --plain | awk '{print $1}'
$ lines: printf '50\n100\n200\n'
```

```text
Show service logs
  → service 후보 조회 → sshd.service 선택
  → lines 후보 조회   → 100 선택
  → journalctl -u sshd.service -n 100
```

### 인자 간 의존성

```sh
% filesystem

# Inspect directory
ls -la "<directory>"

$ root: printf '/etc\n/var\n'
$ directory: find "<root>" -maxdepth 1 -type d
```

`<root>`는 후보 생성 명령에서도 참조할 수 있다(암시적 의존성). 명시적 의존성은 먼저 결정된 변수를 `$root` 형태로 참조한다. 자세한 해석 규칙은 공식 문법의 Variable dependency를 참고한다.

### 컨텍스트 재사용

```sh
% common, users

$ user: getent passwd | cut -d: -f1

% linux, identity
@ common, users

# Show groups
id <user>
```

`@`는 파일 경로 import가 아니라 태그로 다른 컨텍스트를 참조하는 문법이다.

## 3. Selection — 후보 표시·선택·가공

```text
$ variable: generator --- options
              │             ├─ fzf: 검색·미리보기·다중 선택
              │             └─ navi: 열 추출·가공·인자 확장
              └─ stdout 후보 목록
```

| 옵션 | 역할 |
|---|---|
| `--column N` | 선택 행의 N번째 열 추출 |
| `--delimiter REGEX` | 열 구분 기준 |
| `--header-lines N` / `--header TEXT` | 목록 헤더 |
| `--query TEXT` / `--filter TEXT` | 초기 검색어 / 비대화형 필터 |
| `--preview CMD` / `--preview-window SPEC` | 현재 후보 미리보기 / 창 배치 |
| `--multi` | 여러 후보 선택 (Tab) |
| `--expand` | 각 선택 행을 별도 인자로 확장 |
| `--map CMD` | 선택값 가공 |
| `--prevent-extra` | 목록 내 값으로 제한 |
| `--fzf-overrides ARG` | 임의의 fzf 옵션 전달 |

마지막 네 가지(`--expand`, `--map`, `--prevent-extra`, `--fzf-overrides`)는 공식 문서에서 실험적으로 분류한다.

```sh
% docker

# Inspect image
docker image inspect <image_id>

$ image_id: docker images --- --column 3 --header-lines 1 --delimiter '\s\s+'

% filesystem

# Read selected files
cat <files>

$ files: fd -t f --- --multi --expand --preview 'bat --color=always -- {}'
```

`<files>`는 navi의 변수이며 `{}`는 fzf의 현재 후보 자리표시자다. `--multi --expand`는 복수 선택을 개별 명령 인자로 전달한다. 위 파일 예제에는 fd와 bat이 필요하다. 복잡한 이벤트·reload·커스텀 키 동작은 [fzf 치트시트](2026-12-18-fzf-reference.md)를 참고한다.

## 4. Invocation — 호출과 결과 소비

| 호출 | 역할 |
|---|---|
| `navi` | 작업 선택과 실행 |
| `navi --print` | 완성된 명령 출력 |
| `navi --query git` | 초기 검색어 |
| `navi --query "description" --best-match` | 최적 일치 작업 선택 |
| `navi widget fish\|bash\|zsh` | 셸별 위젯 코드 생성 (셸 이름 하나 지정) |

```fish
navi widget fish | source
```

Fish 위젯의 기본 호출 키는 Ctrl-G다. 명령줄에 삽입한 뒤 실행 여부를 결정한다. Bash·Zsh 초기화와 tmux 위젯은 공식 위젯 문서를 참고한다. 로컬 tmux 위젯에서 SSH pane에 명령을 삽입하더라도 후보 조회는 위젯이 실행되는 환경에서 이루어진다는 점에 유의한다.

## 5. Sources · Configuration — 자료와 선택 환경

| 명령 | 역할 |
|---|---|
| `navi repo browse` | 추천 치트시트 저장소 탐색 |
| `navi repo add URL` | 저장소 추가 |
| `navi --tldr tar` / `navi --cheatsh tar` | 외부 예제 조회 |
| `navi info default-cheats-path` / `navi info config-path` | 자료 / 설정 경로 확인 |

### 자료 공급 방식 — 저장소와 외부 조회

```text
Community / Custom .cheat ───────────────┐
                                         ├─ 로컬 자료 ──> navi / Ctrl-G
tldr Markdown ── 외부 변환 ──> .cheat ────┘

tldr / cheat.sh ── 명령별 조회 ──> navi --tldr / --cheatsh
```

| 방식 | 범위 | 동적 인자 | 오프라인 |
|---|---|---|---|
| 공식 Community Cheats | 커뮤니티가 작성한 작업 | 정의된 경우 지원 | 로컬 저장 후 가능 |
| tldr 직접 조회 | 지정한 명령의 예제 | 후보 생성 정의 없음 | 보장하지 않음 |
| tldr 변환 저장소 | 설치한 변환 템플릿 전체 | 별도 보강 필요 | 로컬 저장 후 가능 |
| Custom | 직접 정의한 작업 | 필요에 따라 정의 | 로컬 저장 후 가능 |

```sh
navi repo add denisidoro/cheats           # 공식 커뮤니티 자료
navi --tldr git --print                  # git 예제 선택 후 명령 출력
navi repo add denisidoro/navi-tldr-pages  # 변환된 tldr 자료 가져오기
```

`--tldr`는 명령별 외부 조회이며 tldr 전체를 기본 위젯 검색 목록에 등록하는 기능은 아니다. 전체 통합 검색이 필요하면 변환된 .cheat 자료를 로컬 검색 경로에 배치한다.

### tldr 변환과 동적 인자 보강

tldr는 정형화된 Markdown 예제를 제공한다. [navi-tldr-pages](https://github.com/denisidoro/navi-tldr-pages)는 이를 navi 형식으로 변환한 자료와 변환 스크립트를 제공한다.

```text
tldr Markdown
  # git switch             → % git-switch (태그 예시)
  - Switch branch:         → # Switch branch
  git switch {{branch}}    → git switch <branch>
                                   │
                                   └─ 선택적 보강: $ branch: git branch ...
```

형식 변환과 동적 후보 생성은 별개의 작업이다. tldr 원본에는 실행 환경에서 브랜치·PID·서비스 등을 조회하는 후보 생성 명령이 정의되어 있지 않다.

공식 변환 저장소의 README에 따르면 갱신은 프로젝트 루트에 tldr 원본을 clone한 뒤 `./scripts/translate`를 실행하는 방식이다. 생성된 파일은 직접 수정하지 않는다. 최신 tldr 문법과의 호환성은 별도 검증이 필요하며, 변환 저장소의 갱신 시점도 확인해야 한다.

자료 선택 기준: 넓은 명령어 범위와 최신성은 tldr 원본, 동적 인자 활용은 커뮤니티·개인 템플릿이 유리하다. 변환본과 커뮤니티 자료를 함께 사용하면 중복 예제가 나타날 수 있다. 개인 환경에 맞춘 수집·배포 정책은 dotfiles에서 관리한다.

근거: [외부 치트시트 사용](https://github.com/denisidoro/navi/blob/master/docs/cheatsheet/README.md) · [변환 프로젝트](https://github.com/denisidoro/navi-tldr-pages).

### 설정과 경로

자료 경로 우선순위는 `NAVI_PATH` → 설정의 `cheats.paths` → 플랫폼 기본값이다.

```yaml
cheats:
  paths:
    - /path/to/community
    - /path/to/custom
finder:
  command: fzf
  overrides: --height 80%
  overrides_var: --height 50%
shell:
  command: bash
  finder_command: bash
```

`overrides`는 작업 선택, `overrides_var`는 변수 선택에 적용한다. `style`은 navi의 태그·설명·스니펫 열 색상과 너비를 조절한다. 후보 생성 셸과 fzf 내부 셸은 각각 설정할 수 있으며, 삽입된 최종 명령은 대상 셸 문법에 맞아야 한다. 외부 치트시트는 후보 생성 단계에서도 명령을 실행하므로 신뢰할 수 있는 내용을 검토한 뒤 사용한다.

### fzf 목록의 필드·너비·resize

`finder.overrides`는 작업 목록을 고를 때 fzf로 전달하는 옵션이다. 예를 들어
`--with-nth=1,3,2`는 화면의 태그·명령어·설명 순서만 바꾸며 선택된
원래 명령은 그대로 반환한다. `style.tag/comment/snippet`의
`width_percentage`와 `min_width`는 navi가 **미리 줄여 만드는 표시용
필드**의 너비다. 이 필드는 시작할 때의 터미널 폭으로 한 번 만들어져,
열린 상태에서 pane을 넓혀도 복구되지 않는다.

navi 2.24.0은 잘린 표시용 필드 1–3 뒤에 원문 태그(4)·설명(5)·명령어(6)를
fzf에 전달한다. 아래 설정은 원문을 `태그 → 명령어 → 설명` 순서로 표시해
fzf가 긴 행을 가로로 이동하거나 pane resize 뒤 넓어진 영역을 활용할 수
있게 한다.

```yaml
finder:
  overrides: "--with-nth=4,6,5"
```

이때 `style`의 열 너비는 표시 중인 4–6번 원문 필드에는 적용되지 않는다.
`--with-nth`는 fzf의 공개 옵션이지만 **4–6번의 의미는 navi의 내부
출력 형식**이므로 버전 업그레이드 때 확인해야 한다. hscroll도 navi가
미리 잘라 전달한 1–3번 필드의 원문을 복원하지는 못한다.
관련 표시·검색 규칙은 [fzf 치트시트](2026-12-18-fzf-reference.md#필드-표시와-가로-스크롤)를 참고한다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 커뮤니티 템플릿 | [denisidoro/cheats](https://github.com/denisidoro/cheats) | 공유 치트시트 |
| 변환 | [navi-tldr-pages](https://github.com/denisidoro/navi-tldr-pages) | tldr 예제를 로컬 navi 템플릿으로 변환 |
| 작성 지원 | [VS Code 확장](https://github.com/yanivmo/navi-cheatsheet-language) | 치트시트 문법 강조 |
| 문서 연동 | [TiddlyWiki Plugin](https://github.com/bimlas/tw5-navi-cheatsheet) | 노트에서 치트시트 생성 |
| 탐색 | [Featured repositories](https://github.com/denisidoro/navi/blob/master/docs/usage/commands/repo/README.md) | 추천 저장소 탐색 |
| 연동 | [tldr](https://github.com/tldr-pages/tldr), [cheat.sh](https://github.com/chubin/cheat.sh) | 외부 예제 자료 |
| 선택 엔진 | [fzf](https://github.com/junegunn/fzf), [skim](https://github.com/lotabout/skim) | 대화형 선택 |

navi는 공식 README 기준 유지보수 모드다. 새로운 기능 개발은 계획되어 있지 않다.

공식 문서: [저장소](https://github.com/denisidoro/navi) · [문법](https://github.com/denisidoro/navi/blob/master/docs/cheatsheet/syntax/README.md) · [설정](https://github.com/denisidoro/navi/blob/master/docs/configuration/README.md) · [위젯](https://github.com/denisidoro/navi/blob/master/docs/widgets/README.md) · [공식 데모](https://asciinema.org/a/406461) · `navi --help`
