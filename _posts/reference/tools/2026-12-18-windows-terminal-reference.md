---
title: "Windows Terminal Cheatsheet"
description: "Windows의 탭·Pane·Profile과 wt.exe 명령을 관리하는 터미널 에뮬레이터."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["windows-terminal"]
permalink: "/reference/tools/windows-terminal/"
render_with_liquid: false
---

> Windows Terminal은 PowerShell, Command Prompt, Git Bash, WSL 같은 **셸을 실행하는 터미널 에뮬레이터**다.
> 탭·pane·단축키·profile은 Windows Terminal 기능이고, 명령 문법과 파이프라인은 각 셸 기능이다.
>
> 기본 키맵은 Windows Terminal 1.24와 Microsoft Learn의 2025-11 문서 기준이다. 사용자 설정에서 바꾼 키는 다를 수 있다.

## 30초만 본다면

| 상황 | 기본 키 |
|---|---|
| 새 탭 | `Ctrl + Shift + T` |
| 다음 / 이전 탭 | `Ctrl + Tab` / `Ctrl + Shift + Tab` |
| 오른쪽으로 분할 | `Alt + Shift + +` |
| 아래로 분할 | `Alt + Shift + -` |
| 현재 profile을 자동 방향으로 복제 | `Alt + Shift + D` |
| pane 포커스 이동 | `Alt + 방향키` |
| pane 크기 조절 | `Alt + Shift + 방향키` |
| 현재 pane 닫기 | `Ctrl + Shift + W` |
| 명령 팔레트 | `Ctrl + Shift + P` |
| scrollback 검색 | `Ctrl + Shift + F` |
| 설정 UI / JSON | `Ctrl + ,` / `Ctrl + Shift + ,` |

## 개념 흐름

```text
Windows Terminal (창)
└─ Tab
   ├─ Pane → PowerShell
   ├─ Pane → Git Bash
   └─ Pane → WSL
```

- **Terminal**: 창, 탭, pane, 렌더링, 키바인딩을 관리한다.
- **Profile**: 어떤 셸을 어떤 시작 디렉터리·글꼴·색상으로 실행할지 정의한다.
- **Shell**: 명령 해석과 프로세스 실행을 담당한다. 예: [PowerShell](2026-12-18-powershell-reference.md), Bash.
- **Multiplexer**: 원격 세션 유지가 필요하면 [tmux](2026-12-18-tmux-reference.md)를 Terminal 안에서 사용한다.

## 탭과 창

| 동작 | 기본 키 |
|---|---|
| 새 탭 | `Ctrl + Shift + T` |
| profile 1~9로 새 탭 | `Ctrl + Shift + 1` … `9` |
| 다음 / 이전 탭 | `Ctrl + Tab` / `Ctrl + Shift + Tab` |
| 현재 pane 또는 탭 닫기 | `Ctrl + Shift + W` |
| 창 닫기 | `Alt + F4` |
| 새 탭 메뉴에서 profile 선택 | `+` 옆 드롭다운 |

`Ctrl + Shift + W`는 현재 탭에 pane이 여러 개면 focused pane을 닫고, 하나뿐이면 탭을 닫는다. 마지막 탭을 닫으면 창도 닫힌다.

## Pane 분할

| 동작 | 기본 키 |
|---|---|
| 오른쪽에 새 pane | `Alt + Shift + +` |
| 아래에 새 pane | `Alt + Shift + -` |
| focused profile을 자동 방향으로 복제 | `Alt + Shift + D` |
| 방향으로 포커스 이동 | `Alt + 방향키` |
| 방향으로 크기 조절 | `Alt + Shift + 방향키` |
| pane 닫기 | `Ctrl + Shift + W` |
| pane 확대 토글 | 기본 키 없음 → `Ctrl + Shift + P`에서 `Toggle pane zoom` |

마우스로 다른 profile을 분할하려면 `Alt`를 누른 채 새 탭 버튼이나 드롭다운의 profile을 선택한다. `auto` 분할은 가장 정사각형에 가까운 pane이 되도록 방향을 고른다.

## 명령 팔레트와 자주 쓰는 동작

| 동작 | 기본 키 |
|---|---|
| 명령 팔레트 | `Ctrl + Shift + P` |
| scrollback 검색 | `Ctrl + Shift + F` |
| 복사 | `Ctrl + Shift + C` |
| 붙여넣기 | `Ctrl + Shift + V` |
| 설정 UI | `Ctrl + ,` |
| 사용자 `settings.json` | `Ctrl + Shift + ,` |
| 읽기 전용 기본 설정 | `Ctrl + Alt + ,` |

명령 팔레트에서 선행 `>`를 지우면 현재 창을 대상으로 `wt` 명령을 입력할 수 있다. 기본 키를 잊었거나 커스텀 키 충돌을 찾을 때는 팔레트에서 action 이름을 먼저 검색한다.

## `settings.json`

설정 UI에서 **Open JSON file**을 선택하거나 `Ctrl + Shift + ,`로 연다.

| 설치 형태 | 경로 |
|---|---|
| Microsoft Store / stable | `%LOCALAPPDATA%\Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json` |
| Preview | `%LOCALAPPDATA%\Packages\Microsoft.WindowsTerminalPreview_8wekyb3d8bbwe\LocalState\settings.json` |
| Scoop·Chocolatey 등 unpackaged | `%LOCALAPPDATA%\Microsoft\Windows Terminal\settings.json` |

### Action과 keybinding 추가

Action에 안정적인 ID를 주고 keybinding이 그 ID를 참조하게 한다.

```json
{
  "actions": [
    {
      "command": "togglePaneZoom",
      "id": "User.TogglePaneZoom"
    },
    {
      "command": {
        "action": "splitPane",
        "profile": "PowerShell",
        "split": "right"
      },
      "id": "User.SplitPowerShellRight"
    }
  ],
  "keybindings": [
    { "keys": "alt+shift+enter", "id": "User.TogglePaneZoom" },
    { "keys": "ctrl+alt+p", "id": "User.SplitPowerShellRight" }
  ]
}
```

기존 키를 해제할 때는 `unbound`를 사용한다.

```json
{
  "keybindings": [
    { "keys": "alt+shift+-", "id": "unbound" }
  ]
}
```

`plus`와 `=`은 keybinding에서 같은 키로 취급한다. 숫자 키패드의 `+`는 `numpad_plus`다.

## `wt.exe` CLI

```powershell
wt -h                                      # 전체 옵션
wt                                         # 기본 profile로 새 Terminal 열기
wt -w 0 nt                                 # 가장 최근 창에 새 탭
wt -w -1 nt                                # 항상 새 창
wt -d C:\work                              # 시작 디렉터리 지정
wt -p "PowerShell"                         # profile 지정
wt -w 0 sp -V -p "Command Prompt"          # 최근 창을 오른쪽으로 분할
wt -w 0 sp -H -p "PowerShell" -d C:\work  # 최근 창을 아래로 분할
wt -w _quake                               # 상단 드롭다운 형태의 quake 창
```

주요 하위 명령:

| 명령 | 축약 | 용도 |
|---|---|---|
| `new-tab` | `nt` | 새 탭 |
| `split-pane` | `sp` | pane 분할 |
| `focus-tab` | `ft` | 탭 인덱스로 이동 |
| `move-focus` | `mf` | pane 포커스 이동 |
| `move-pane` | `mp` | pane을 다른 탭으로 이동 |

### 여러 동작 조합

`wt`는 세미콜론으로 동작을 연결한다. PowerShell도 세미콜론을 먼저 해석하므로 `` `; ``처럼 escape한다.

```powershell
wt new-tab -p "PowerShell" `; split-pane -V -p "Command Prompt" `; split-pane -H wsl.exe
```

또는 stop-parsing 연산자를 사용한다.

```powershell
wt --% new-tab -p "PowerShell" ; split-pane -V -p "Command Prompt" ; split-pane -H wsl.exe
```

WSL 안에서는 `wt` execution alias를 직접 찾지 못하므로 Windows 쪽 `cmd.exe`를 경유한다.

```bash
cmd.exe /c "wt.exe" -w 0 nt
```

## 자주 쓰는 레시피

### 로그와 작업 셸을 나란히 열기

```powershell
wt -d C:\work `; split-pane -V -d C:\work pwsh.exe -NoExit -Command "Get-Content .\app.log -Wait"
```

### 현재 pane만 잠시 크게 보기

1. `Ctrl + Shift + P`
2. `Toggle pane zoom` 실행
3. 같은 action을 다시 실행해 원래 분할로 복귀

자주 쓴다면 `togglePaneZoom`에 직접 keybinding을 지정한다.

## 문제 해결

### `wt`를 찾지 못함

1. Windows 설정의 **Manage app execution aliases**에서 Windows Terminal을 활성화한다.
2. `PATH`에 `%LOCALAPPDATA%\Microsoft\WindowsApps`가 있는지 확인한다.
3. `C:\Program Files\WindowsApps`를 직접 수정하거나 실행 파일을 복사하지 않는다.

### 분할할 때 원하는 셸이 열리지 않음

분할 기본값은 Windows Terminal의 **Default profile**을 따른다. 특정 셸이 필요하면 action의 `profile` 또는 `wt split-pane -p`를 명시한다.

### 단축키가 동작하지 않음

1. `Ctrl + Shift + P`에서 action 자체가 실행되는지 확인한다.
2. `Ctrl + Alt + ,`로 기본 설정을 열어 기본 ID와 키를 확인한다.
3. 사용자 `keybindings`에서 같은 키를 중복 지정했는지 확인한다.
4. 키보드 레이아웃이나 다른 앱의 전역 단축키가 먼저 가로채는지 확인한다.

### Terminal과 PowerShell 기능이 헷갈림

- 탭·pane·글꼴·색상·복사/붙여넣기: Windows Terminal
- alias·함수·pipeline·profile script: PowerShell
- SSH 연결 후 세션 유지·detach/attach: tmux

## 관련 문서

- [PowerShell Cheatsheet](2026-12-18-powershell-reference.md)
- [tmux Cheatsheet](2026-12-18-tmux-reference.md)
- [Ghostty Cheatsheet](2026-12-18-ghostty-reference.md)
- [Microsoft Learn — Windows Terminal Actions](https://learn.microsoft.com/windows/terminal/customize-settings/actions)
- [Microsoft Learn — Windows Terminal Panes](https://learn.microsoft.com/windows/terminal/panes)
- [Microsoft Learn — `wt.exe` command line](https://learn.microsoft.com/windows/terminal/command-line-arguments)
