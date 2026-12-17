---
title: "Tmux Cheatsheet"
description: "세션, 윈도우, 패널을 관리하는 terminal multiplexer."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["tmux"]
permalink: "/reference/tools/tmux/"
render_with_liquid: false
---

> **terminal multiplexer** — 하나의 터미널에서 여러 세션/윈도우/패널을 관리. 클라이언트를 분리해도 서버가 유지되는 동안 작업을 계속 실행할 수 있다.
>
> **Prefix**는 기본 `Ctrl+b`를 뜻한다. 키 바인딩과 Copy Mode 동작은 tmux 버전·설정에 따라 달라질 수 있다.

**tmux 3.7+ 주요 새 단축키:** [Floating Pane 열기·닫기](#floating-pane) — 타일 배치를 유지하면서 별도 셸을 띄운다.

## 전체 구조 — 접속·작업·화면

```text
Terminal의 tmux Client
         │ attach / detach
         ▼
     tmux Server
         └─ Session       : 작업 유지          [1]
             └─ Window    : 화면 전환          [2]
                 └─ Pane  : 화면 분할          [2]
                     └─ PTY ── 실행 프로그램

주요 기능 (포함 계층이 아니라 위 대상에 작용)
├─ Layout              : Pane 배치·크기        [2]
├─ Copy Mode / Buffer  : 출력 탐색·텍스트 보관 [3]
└─ Status / Format / Hook / Config            [4]
   └─ 상태 표시·값 표현·이벤트·설정
```

Session은 Window를 참조하며 하나의 Window가 여러 Session에 연결될 수 있다. Client는 Socket으로 Server와 통신한다.

**Client는 Server에 접속하는 주체**이며 Session의 하위 대상이 아니다. Pane은 PTY를 통해 Shell·프로그램을 실행한다. Client를 detach해도 Server가 유지되는 동안 작업은 계속될 수 있다. 대괄호 번호는 아래 본문 절을 가리키며, 위 그림은 **포함 관계와 기능 적용 관계를 구분**한다.

설치와 환경별 설정은 [공식 README](https://github.com/tmux/tmux)에서 확인한다. 기본 설정 파일은 `~/.tmux.conf`다.

## 명령을 읽는 법

```text
tmux <command> [options] [arguments]
                  │
       target: session:window.pane
```

`new-session` / `list-sessions` / `kill-session`처럼 **대상(Session) + 동작(생성·조회·종료)**을 조합한다. `-t`는 대체로 target, `-s`는 명령에 따라 session name 또는 source이므로 명령별로 확인한다. 키 입력은 `Prefix` 뒤에 누르고, 셸에서 실행하는 `tmux ...` 명령과 구분한다.

| 주소 | 대상 |
|---|---|
| `work` | `target-session`을 받는 명령의 세션 이름 |
| `work:2` | `work` 세션의 2번 윈도우 |
| `work:2.1` | 위 윈도우의 1번 Pane |
| `:2` / `:.1` | 현재 세션의 윈도우 2 / 현재 윈도우의 Pane 1 |
| `%12` | Pane 생존 동안 변하지 않는 고유 ID |

`-t 1` 같은 단일 숫자는 명령의 target 타입에 따라 해석이 달라진다. 자동화에서는 `:1`, `:.1` 또는 고유 ID로 명시한다. Window 이름도 쓸 수 있다. `work:editor`는 `editor` 창이며, `target-pane`을 받는 명령에서 pane을 생략하면 해당 창의 active Pane을 뜻한다.

플러그인은 tmux 기본 기능과 구분한다. 종류·역할·대안은 [devkit 리소스 카탈로그](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/data/tool-catalog.json)와 [플러그인 비교 글](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/tmux/2026-07-11-tmux-plugins-beyond-essentials.md)을 참고한다.

## 1. 작업 유지 — Client와 Session

tmux Server는 Session·Window·Pane의 상태를 관리하고, Client는 Terminal에서 Server에 접속해 화면을 표시한다. **Detach는 연결 해제이지 Session 종료가 아니다.**

### 대표 명령

| 명령어 | 설명 |
|--------|------|
| `tmux` | 새 세션 시작 |
| `tmux new -s <name>` | 이름 지정하여 세션 생성 |
| `tmux ls` | 세션 목록 |
| `tmux attach -t <name>` | 세션에 다시 연결 |
| `tmux attach` | 마지막 세션에 연결 |
| `tmux kill-session -t <name>` | 세션 종료 |
| `Prefix d` | 세션 detach (나가기) |
| `Prefix s` | 세션 목록 보기 (인터랙티브) |
| `Prefix $` | 현재 세션 이름 변경 |
| `Prefix : new-session -s <name>` | 세션 안에서 새 세션 생성 |
| `tmux new-session -d -s <name>` | detached로 새 세션 생성 |
| `tmux switch-client -t <name>` | 연결된 Client를 다른 세션으로 전환 |
| `Prefix (` / `Prefix )` | 이전 / 다음 세션으로 전환 |
| `tmux kill-server` | 서버 전체 종료 — 모든 세션의 작업이 종료될 수 있음 |

**작업 유지 예시:** `tmux new -s work` → 작업 실행 → `Prefix d` → `tmux attach -t work`. Detach는 프로세스를 종료하지 않지만 tmux Server나 호스트가 종료되면 작업 유지도 보장되지 않는다.



## 2. 화면 구성 — Window·Pane·Layout

Window는 화면 전환 단위, Pane은 화면 내부의 실행 영역, Layout은 Pane 배치 규칙이다.

### Window — 화면 전환

| 명령어 | 설명 |
|--------|------|
| `Prefix c` | 새 윈도우 생성 |
| `Prefix ,` | 윈도우 이름 변경 |
| `Prefix .` | 윈도우를 지정한 인덱스로 이동 (프롬프트 입력) |
| `Prefix n` | 다음 윈도우 |
| `Prefix p` | 이전 윈도우 |
| `Prefix 0-9` | 번호로 윈도우 이동 |
| `Prefix '` | 윈도우 인덱스 직접 입력 |
| `Prefix w` | 윈도우 목록 (인터랙티브) |
| `Prefix f` | 윈도우/패널 이름으로 검색 |
| `Prefix &` | 윈도우 종료 (확인 필요) |
| `Prefix l` | 마지막 윈도우로 이동 |
| `Prefix i` | 윈도우 정보 표시 |

### Pane — 생성·선택·이동

Pane은 PTY(의사 터미널)를 통해 Shell·프로그램을 실행하는 영역이다. Window 안에서 나눠 보거나 다른 Window로 옮길 수 있다.

| 목적 | 대표 키·명령 | 동작 |
|---|---|---|
| 생성 | `Prefix %` / `Prefix "` | 좌우 / 상하 분할 |
| 선택 | `Prefix o` / `Prefix ;` | 다음 / 직전 Pane |
| 방향 이동 | `Prefix ←↑→↓` | 방향별 Pane 선택 |
| 번호 선택 | `Prefix q` | Pane 번호 표시 후 선택 |
| 확대 | `Prefix z` | 현재 Pane Zoom 토글 |
| 종료 | `Prefix x` | Pane 종료 (확인) |
| 분리 | `Prefix !` | Pane을 새 Window로 분리 |
| 위치 교환 | `Prefix {` / `Prefix }` | 앞 / 뒤 Pane과 교환 |
| 표시·마크 | `Prefix m` / `Prefix M` | Pane 마크 / 마크 해제 |
| 다른 Pane과 교환·합치기 | `swap-pane` / `join-pane` | Source·Target을 지정해 조작 |

`swap-pane`·`join-pane`은 키 하나로 외우기보다 **Source(`-s`) → Target(`-t`)** 관계로 이해한다.

**Pane·Window 이동 패턴:** `join-pane -s <source> -t <target>`은 Pane을 다른 Window로 옮기고, `break-pane`은 Pane을 새 Window로 분리한다. `swap-pane` / `swap-window`는 위치를 교환하고 `move-window`는 Window를 이동한다.

| `join-pane` 옵션 | 의미 |
|---|---|
| `-s` / `-t` | 가져올 Pane / 붙일 기준 Pane (소스는 명시 권장) |
| `-h` / `-v` | 좌우 / 상하 배치 (경계선 방향이 아님) |
| `-b` | 기준 Pane 왼쪽 또는 위에 배치 |
| `-d` | 이동된 Pane을 선택하지 않음 |

```sh
tmux join-pane -s :3 -t :1 -h
tmux join-pane -s source:editor -t work:logs -h
tmux move-window -t work:
tmux move-window -s source:2 -t work:5
tmux list-panes -a -F '#{session_name}:#{window_index}.#{pane_index} #{pane_id} #{pane_tty} #{pane_pid} #{pane_current_command}'
```

`work:`는 빈 슬롯이 필요한 이동 명령에서 다음 빈 index를 가리킬 수 있다. Pane의 ID·PTY·실행 프로세스는 재배치해도 보존된다. `pane_pid`는 최초 프로세스 PID이고 `pane_current_command`는 현재 명령 이름이다. 마지막 Pane을 옮기면 빈 Window가, 마지막 Window를 옮기면 빈 Session이 사라질 수 있다.

**한 Pane만 잠시 분리:** Zoom은 하나만 크게 표시하는 기능이다. 반대로 특정 Pane을 빼 두려면 `break-pane -d -n _stash` 후 `join-pane -s :_stash`로 되돌릴 수 있다. 배치 좌표는 자동 복원되지 않는다. 이름 충돌을 피하고, 토글을 자동화할 때 tmux의 포맷 선행 확장과 셸 문자열을 구분한다. 설정에서 바인딩을 제거한 경우 실행 서버에 기존 바인딩이 남을 수 있다.


<span id="floating-pane"></span>

### Floating Pane — 떠 있는 셸 (tmux 3.7+)

기존 타일 배치 위에 떠 있는 Pane이다. `display-popup`과 달리 모달이 아니며 일반 Pane처럼 동작한다.

| 목적 | 키·명령 | 동작 |
|---|---|---|
| 열기 | `Prefix *` (`Shift+8`) | 기본 바인딩으로 Floating Pane 생성. tmux 안의 셸에서는 `tmux new-pane` |
| 닫기 | 셸에서 `exit` 또는 빈 프롬프트에서 `Ctrl+d` | 셸이 종료되면서 Floating Pane도 닫힘 |

`Ctrl+d`는 셸이 EOF로 종료하도록 설정된 경우에 동작한다. `remain-on-exit`이 활성화돼 있으면 프로세스 종료 후에도 Pane이 남을 수 있다. 닫기는 숨김이 아니라 셸 종료다.

`Prefix F`는 tmux-fzf 플러그인의 실행 키이며 Floating Pane 생성 키와 다르다. tmux 3.7의 초기 구현에서는 이동·크기 조절이 마우스로 제한된다. [공식 3.7 변경 내역](https://github.com/tmux/tmux/blob/3.7/CHANGES)을 참고한다.

### Layout — 배치·크기 조절

| 목적 | 대표 키 | 동작 |
|---|---|---|
| 레이아웃 순환 | `Prefix Space` | 사전 정의된 Layout 순환 |
| 균등 배치 | `Prefix E` | Pane을 고르게 분배 |
| 지정 레이아웃 | `Prefix Alt+1..5` | even-horizontal / even-vertical / main-horizontal / main-vertical / tiled (추가 레이아웃은 버전별 확인) |
| 크기 조절 | `Prefix Ctrl+←↑→↓` | Pane 크기 조절 |
| 5칸 단위 조절 | `Prefix Alt+←↑→↓` | 방향별 크기 조절 |
| Pane 회전 | `Prefix Ctrl+o` / `Prefix Alt+o` | 순방향 / 역방향 회전 |

Layout은 **Pane을 새로 만드는 기능이 아니라 기존 Pane들의 배치를 바꾸는 기능**이다. `Prefix Alt+1..5`는 대표 Layout의 기본 바인딩이다. 일부 최신 버전은 추가 Layout도 지원하므로 실제 키맵을 확인한다.

명령 프롬프트나 셸에서 `resize-pane -D 10` / `-U 10` / `-L 10` / `-R 10`으로 아래/위/왼쪽/오른쪽 방향으로 크기를 조절할 수 있다. 셸에서는 앞에 `tmux`를 붙인다.



## 3. 출력 탐색 — Copy Mode와 Buffer

Copy Mode는 지나간 출력을 탐색·선택하는 상태이고, Buffer는 복사한 텍스트를 보관한다. **Copy Mode는 Emacs·Vi 키 테이블이 다르다.** `mode-keys vi` 설정이나 환경에 따라 선택되므로 현재 설정을 확인한다. 시스템 클립보드 연동은 별도다.

### 대표 키

| 명령어 | 설명 |
|--------|------|
| `Prefix [` | 복사 모드 진입 (스크롤 가능) |
| `Prefix PgUp` | 복사 모드 진입 및 위로 스크롤 |
| `q` (Vi) / `Escape` (Emacs) | 복사 모드 종료 |
| `Space` (Vi) / `Ctrl+Space` (Emacs) | 선택 시작 |
| `Enter` (Vi) / `Ctrl+w` (Emacs) | 선택 복사 후 종료 |
| `Prefix ]` | 최근 버퍼 붙여넣기 |
| `Prefix #` | 모든 붙여넣기 버퍼 나열 |
| `Prefix =` | 버퍼 목록에서 선택하여 붙여넣기 |
| `Prefix -` | 가장 최근 버퍼 삭제 |
| `Ctrl+u` / `Ctrl+d` (Vi) | 반 페이지 위/아래 스크롤 |
| `g` / `G` (Vi) | 이력 맨 위/아래로 이동 |
| `h` / `j` / `k` / `l` (Vi) | 왼쪽 / 아래 / 위 / 오른쪽 이동 |
| `/` (Vi) | 출력 이력 검색 |
| `Escape` (Vi) | 선택 취소 |

**복사 흐름:** `Prefix [` → 이동·선택 → 복사 → `Prefix ]`로 붙여넣기. 복사한 내용은 tmux Buffer에 저장되며 OS 클립보드와는 별개다.



## 4. 관찰·설정·자동화

**Status Line**은 현재 상태를 표시하고 **Format**은 그 값을 표현한다. **Hook**은 이벤트에 tmux 명령으로 반응하고 **Config**는 옵션·키 바인딩을 정의한다. 세부 이벤트·표현식은 공식 문서를 참고한다.

| 기능 | 존재 이유 | 대표 진입점 |
|---|---|---|
| Status Line | Session·Window 상태 표시 | `status-left`, `status-right` |
| Format | 상태값 참조·표현 | `#{session_name}`, `#{pane_id}` |
| Hook | 이벤트 발생 시 명령 실행 | `set-hook`, `show-hooks` |
| Config | 동작·키맵 변경 | `set-option`, `bind-key` |

**설정 확인 예시:** `tmux list-keys`로 현재 바인딩을 확인하고, `tmux list-keys -T copy-mode-vi`로 Vi Copy Mode를 확인한다. `tmux display-message -p '#{session_name}:#{window_index}.#{pane_index}'`는 현재 대상을 Format으로 표시한다.

### 공통 조작

| 명령어 | 설명 |
|--------|------|
| `Prefix ?` | 키 바인딩 목록 |
| `Prefix :` | 명령어 프롬프트 |
| `tmux source-file ~/.tmux.conf` | 설정 파일 리로드 |

### 자주 조정하는 옵션

옵션은 TPM 유무와 관계없이 적용된다. 아래는 **선택 예제**이며 모두 기본값이라는 뜻이 아니다.

```tmux
set -g mouse on
setw -g mode-keys vi
set -sg escape-time 0
bind '"' split-window -v -c "#{pane_current_path}"
bind % split-window -h -c "#{pane_current_path}"
set -g pane-border-status bottom
set -g pane-border-format " #P #{pane_current_command} "
bind s choose-tree -Zs -O name
```

- `mouse`: Pane 선택·크기 조절·스크롤에 마우스를 사용한다.
- `mode-keys`: Copy Mode의 Vi 키 테이블을 사용한다. Prefix 키맵과는 별개다.
- `escape-time`: ESC와 Alt/Meta 조합을 판별하는 대기를 줄인다. `0`에서 키 해석 문제가 있으면 작은 값으로 조정한다.
- `split-window -c`: 새 Pane을 현재 Pane의 작업 디렉터리에서 시작한다.
- `pane-border-format`: Pane 번호와 현재 명령을 테두리에 표시한다.
- `choose-tree -O name`: 트리를 이름순으로 정렬한다. 버전별 지원 옵션은 `tmux list-commands`와 공식 매뉴얼로 확인한다.

설정·자동화의 대표 명령은 `set-option`, `bind-key`, `set-hook`, `display-message -p`다. 터미널 색상·TERM 호환성은 [tmux FAQ](https://github.com/tmux/tmux/wiki/FAQ#how-do-i-use-rgb-colour)와 [설정 상속 글](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/tmux/2026-07-12-oh-my-tmux.md)을 참고한다. 플러그인 설치는 [TPM](https://github.com/tmux-plugins/tpm)에서 다룬다.

### Oh My Tmux 로컬 설정 비교

OMT의 최신 `.tmux.conf.local` 기본값과 현재 적용된 파일을 비교한다. 차이가 있으면 `git diff --no-index`가 종료 코드 `1`을 반환하는 것은 정상이다.

```zsh
git diff --no-index --color=always \
  <(curl -fsSL 'https://raw.githubusercontent.com/gpakosz/.tmux/master/.tmux.conf.local') \
  ~/.tmux.conf.local
```

Chezmoi로 관리하는 적용 전 source를 비교하려면 마지막 인수를 `"$(chezmoi source-path ~/.tmux.conf.local)"`로 바꾼다.

## 필요한 경우 확장하기

- **기본 키와 옵션의 정확한 동작:** [tmux 공식 매뉴얼](https://man7.org/linux/man-pages/man1/tmux.1.html)
- **OSC52 클립보드:** [터미널과 tmux의 클립보드 경계](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/terminal/2026-06-10-terminal-clipboard.md)
- **플러그인 비교·선택:** [추출·관리·기록 플러그인 비교](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/tmux/2026-07-11-tmux-plugins-beyond-essentials.md)
- **Hook의 이벤트와 대상:** [Hook의 함정](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/reference/troubleshooting/2026-07-11-hook-window-id-kill-pane.md)
- **작업공간 구조와 자동화:** [세션 부트스트랩](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/tmux/2026-02-21-tmux-bootstrap.md)
