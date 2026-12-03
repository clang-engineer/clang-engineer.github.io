---
title       : "Linux 디렉터리 구조 — FHS와 XDG Base Directory Specification"
description : "시스템과 사용자 파일의 배치 규칙을 FHS와 XDG로 구분하고, bin·lib·share의 의미와 설정·데이터·상태·캐시·런타임의 경계, dotfiles 적용 사례를 이해한다."
date        : 2026-12-03 17:40:00 +0900
updated     : 2026-12-03 17:40:00 +0900
categories  : [linux, "시스템 관리"]
tags        : [linux, filesystem, fhs, xdg, dotfiles]
pin         : false
hidden      : false
---

`~/.config/nvim`에 설정을 두는 이유는 무엇인가? 설치한 플러그인은 왜 `~/.local/share/nvim`에 있는가? 여러 셸에서 사용하는 ASCII 아트를 배포할 때도 `~/.local/share`가 적절한가?

이 질문에 답하려면 파일의 소유 범위와 역할을 구분해야 한다. [리눅스 로드맵](./2026-07-11-00-linux-roadmap.md)의 파일시스템 영역에서 디스크와 마운트가 저장 공간의 구성을 설명한다면, 이 글은 그 위에 놓이는 파일의 **배치 관례와 탐색 기준**을 설명한다.

## 1. 전체 구조 — 누가 관리하고 무엇을 저장하는가

```text
파일 배치 규약
├─ FHS: 시스템 파일시스템 계층
│  ├─ /usr          배포판이 제공하는 프로그램과 리소스
│  ├─ /usr/local    관리자가 별도로 설치한 프로그램과 리소스
│  ├─ /etc          시스템 설정
│  └─ /var          운영 중 변하는 데이터
│
└─ XDG Base Directory: 사용자별 파일과 탐색 기준
   ├─ ~/.config       설정
   ├─ ~/.local/share  데이터
   ├─ ~/.local/state  상태
   ├─ ~/.cache        캐시
   └─ $XDG_RUNTIME_DIR  세션 중 통신 파일 등
```

위의 분기는 대표적인 적용 범위를 나타낸다. FHS도 `/home`을 다루고, XDG도 시스템 공통 설정과 데이터의 탐색 경로를 정의하므로 두 규약의 범위가 완전히 배타적인 것은 아니다. 둘 다 커널이 파일의 용도에 따라 강제로 배치하는 기능은 아니다.

## 2. FHS — 시스템 파일 배치 규칙

FHS(Filesystem Hierarchy Standard, 파일시스템 계층 구조 표준)는 Unix 계열의 디렉터리 관례를 바탕으로 시스템 파일을 어디에 둘지 일관된 기준을 제공한다. 배포판과 프로그램마다 실행 파일, 설정, 로그를 서로 다른 장소에 두면 설치와 운영이 어려워지기 때문이다.

| 경로 | 대표 역할 | 예시 |
|---|---|---|
| `/usr/bin` | 일반 명령 | `ls`, `grep` |
| `/usr/lib` | 라이브러리와 프로그램 지원 파일 | 공유 라이브러리 |
| `/usr/share` | 아키텍처에 독립적인 배포 데이터 | 매뉴얼, 번역, 아이콘 |
| `/usr/local` | 관리자가 별도로 설치한 소프트웨어 계층 | `/usr/local/bin` |
| `/etc` | 호스트의 시스템 설정 | `/etc/ssh/` |
| `/var` | 운영 중 변경되는 데이터 | `/var/log`, `/var/lib` |
| `/opt` | 추가 애플리케이션 패키지 | `/opt/myapp` |
| `/run` | 부팅 이후의 런타임 데이터 | PID 파일, 소켓 |
| `/home` | 일반 사용자의 홈 디렉터리 | `/home/alice` |

현대 Linux 배포판에서는 `/bin`, `/sbin`, `/lib` 등이 `/usr` 아래로 연결된 경우도 있다(usr merge). 실제 배치와 링크 여부는 배포판에 따라 확인해야 한다.

### bin, lib, share는 무엇을 뜻하는가

```text
/usr/                 /usr/local/           ~/.local/
├─ bin/               ├─ bin/               ├─ bin/
├─ lib/               ├─ lib/               │
└─ share/             └─ share/             └─ share/
   배포판 설치           관리자 설치           사용자 설치·데이터
```

이 그림은 설치 범위에 따른 대응 관계이지 모든 경로를 동일하게 규정하는 표준은 아니다. `bin`은 binary에서 유래한 실행 명령의 위치이며 스크립트도 포함할 수 있다. `lib`는 library 및 프로그램 지원 파일의 위치다. `share`는 서로 다른 CPU 아키텍처에서도 사용할 수 있는 데이터를 공유한다는 의미로 이해하면 된다. FHS의 `/usr/share`는 시스템에 설치된 읽기 전용의 아키텍처 독립 데이터를 대상으로 한다.

`~/.local/share`는 이름이 비슷하지만 사용자 데이터 영역이므로 읽기 전용이거나 반드시 아키텍처 독립적이어야 하는 것은 아니다. `/usr/local`도 사용자 개인의 경로가 아니라 시스템 관리자가 별도로 설치하는 계층이다.

## 3. XDG — 사용자 파일의 역할을 나누는 규약

freedesktop.org는 GNOME, KDE 등 서로 다른 데스크톱 환경에서 프로그램이 상호운용될 수 있도록 공통 명세를 개발하는 프로젝트다. 과거 X Desktop Group이라는 이름에서 XDG라는 약칭이 사용되었으며, 현재 [공식 사이트](https://www.freedesktop.org/)는 Cross-Desktop Group으로 설명한다.

XDG Base Directory Specification에서 Base Directory는 파일 경로를 결정할 때 사용하는 기준 디렉터리, Specification은 그 동작을 정의한 명세를 뜻한다. 즉 **프로그램이 사용자 설정과 데이터를 어디에 쓰고 어디에서 찾을지 정하는 기준**이다. 데스크톱에서 출발했지만 GUI에 한정되지 않는다. 이 글은 [명세 0.8](https://specifications.freedesktop.org/basedir/)(2021-05-08 공개)을 기준으로 한다.

과거의 홈 디렉터리에는 `.vimrc`, `.bashrc`, `.vim/`처럼 프로그램별 숨김 파일이 직접 놓이는 경우가 많았다. XDG를 따르는 프로그램은 먼저 파일의 역할에 맞는 기준 경로를 선택하고 그 아래에서 프로그램별 하위 경로를 사용한다.

| 역할 | 환경변수 | 기본 경로 | 판단 기준 |
|---|---|---|---|
| Config | `XDG_CONFIG_HOME` | `~/.config` | 프로그램의 동작을 어떻게 지정하는가 |
| Data | `XDG_DATA_HOME` | `~/.local/share` | 지속적으로 사용하는 데이터·리소스인가 |
| State | `XDG_STATE_HOME` | `~/.local/state` | 재시작 후에도 유지할 이력·작업 상태인가 |
| Cache | `XDG_CACHE_HOME` | `~/.cache` | 없어져도 다시 만들 수 있는 비필수 데이터인가 |
| Runtime | `XDG_RUNTIME_DIR` | 명세상 고정 기본값 없음 | 로그인 세션 동안 필요한 소켓 등인가 |

`~/.local/bin`은 사용자 실행 파일을 둘 수 있는 경로로 명세에 포함되지만, 이를 지정하는 별도 XDG 환경변수는 없다. 명령 검색은 `PATH`가 담당한다.

State와 Data의 차이는 단순히 파일이 변경되는지 여부가 아니다. 둘 다 지속될 수 있지만 State는 로그, 최근 파일, 창 배치, 실행 이력처럼 프로그램의 이전 상태를 복원하는 정보이며 Data는 사용자에게 필요한 지속적인 데이터다. Cache는 삭제 후 다시 생성할 수 있는 비필수 데이터라는 점에서 구분한다.

Runtime은 재부팅 이후까지 남기는 영역이 아니다. 명세는 사용자 소유, 접근 권한 `0700`, 최초 로그인부터 마지막 로그아웃까지의 수명을 요구한다. systemd 기반 Linux에서는 보통 `/run/user/<UID>`를 사용하지만 이는 구현 관례이며 모든 환경에 고정된 기본값은 아니다.

## 4. 환경변수는 경로 선택과 검색을 분리한다

애플리케이션은 환경변수가 설정된 경우 해당 절대 경로를 사용하고, 비어 있거나 설정되지 않은 경우 명세의 기본 경로를 사용한다. 상대 경로는 유효하지 않은 것으로 취급한다.

사용자 설정 및 데이터의 쓰기 기준과 시스템 공통 파일의 검색 목록은 서로 다른 변수다.

```text
데이터 검색 예시 (기본값, 높은 우선순위부터)
$XDG_DATA_HOME   → ~/.local/share/myapp/theme.txt
$XDG_DATA_DIRS   → /usr/local/share/myapp/theme.txt
                 → /usr/share/myapp/theme.txt

설정 검색 예시
$XDG_CONFIG_HOME → ~/.config/myapp/config.toml
$XDG_CONFIG_DIRS → /etc/xdg/myapp/config.toml
```

화살표는 각 기준 경로에 동일한 상대 경로를 붙인 검색 후보를 나타낸다. 동일한 정보가 여러 경로에 있으면 사용자 경로가 우선한다. 여러 파일의 병합이나 첫 파일 선택 등 구체적인 동작은 해당 프로그램이나 개별 명세에서 결정한다.

예를 들어 POSIX 계열 셸에서 데이터 경로를 구하는 최소 표현은 다음과 같다.

```sh
data_home=${XDG_DATA_HOME:-$HOME/.local/share}
printf '%s\n' "$data_home"
```

이 예는 미설정·빈 값의 기본값 처리만 보여준다. 완전한 명세 구현이라면 상대 경로를 거부하는 검증도 필요하다. `XDG_DATA_DIRS`와 `XDG_CONFIG_DIRS`는 Unix에서 콜론으로 구분하는 검색 목록이다. 사용자 파일을 시스템 디렉터리에 쓰라는 의미는 아니다.

## 5. 실제 도구에서 확인하기

Neovim은 `stdpath()`로 실행 환경에서 사용할 디렉터리를 조회할 수 있다.

```vim
:echo stdpath('config')
:echo stdpath('data')
:echo stdpath('state')
:echo stdpath('cache')
```

Unix 기본 환경의 예시는 다음과 같다.

```text
~/.config/nvim/            설정과 Lua 코드
~/.local/share/nvim/       설치된 플러그인 등
~/.local/state/nvim/       로그·이전 상태
~/.cache/nvim/             재생성 가능한 캐시
```

실제 플러그인 배치와 검색은 [Neovim 플러그인 관례](../neovim/2026-06-12-neovim-plugin-conventions.md)와 [Neovim 공식 문서](https://neovim.io/doc/user/options.html)를 참고한다. 모든 프로그램이 XDG를 따르는 것은 아니므로 Vim의 `~/.vimrc`, Bash의 `~/.bashrc`처럼 기존 경로를 사용하는 경우도 있다.

macOS에서도 Unix 계열 CLI 도구가 XDG 경로를 사용할 수 있지만, macOS의 네이티브 애플리케이션은 `~/Library/Application Support`, `~/Library/Preferences`, `~/Library/Caches` 등 플랫폼 관례를 사용하기도 한다. 실제 위치는 프로그램의 명세와 설정을 기준으로 확인해야 한다.

## 6. Dotfiles 설계에 적용하기

여러 편집기와 셸에서 사용하는 ASCII 아트를 예로 들어 보자. Git 저장소의 `assets/`는 버전 관리하는 원본이며, `~/.local/share/dotfiles/`는 배포한 리소스를 애플리케이션이 찾는 경로로 선택할 수 있다.

```text
Git 저장소                     사용자 환경
assets/                        ~/.local/share/dotfiles/
├─ dashboard/  ── 배포 ─────→  ├─ dashboard/
└─ greeting/   ── 배포 ─────→  └─ greeting/
                                       ↑ 파일 읽기
                                 Vim / Neovim / Shell
```

`dotfiles`는 XDG가 정한 이름이 아니라 관리자가 선택한 하위 경로다. ASCII 아트는 설정 로직이 아니라 여러 프로그램에서 읽는 리소스이므로 Data 영역에 둘 수 있다. 배포할 때 실제 복사본을 만들지 심볼릭 링크로 연결할지는 별도의 설계 선택이다. XDG는 Git 원본 위치나 배포 방법까지 규정하지 않는다.

버전 관리도 디렉터리 이름만으로 결정하지 않는다. 직접 작성한 설정, 스크립트, 재사용할 리소스는 원본으로 관리할 가치가 있지만, 내려받은 플러그인과 캐시, 로그, 세션 상태는 일반적으로 제외한다. 비밀값이나 개인 데이터는 별도의 보안·백업 정책으로 다룬다. 배포 방식은 [chezmoi의 Source와 Apply](../shell/2026-07-08-chezmoi-usage-source-apply.md), [xxh 플러그인 구조](../terminal/2026-12-02-xxh-shell-independent-plugin-architecture.md)와 연결된다.

## 정리

FHS는 시스템 계층의 파일 배치를, XDG는 사용자별 파일의 역할과 탐색 기준을 이해하는 데 도움을 준다. 프로그램 파일이 어디 있는지 찾을 때는 먼저 설치 범위와 데이터의 역할을 구분하고, 그 프로그램이 실제로 어떤 규약을 따르는지 확인하면 된다.

## 참고 자료

- [Filesystem Hierarchy Standard 3.0](https://refspecs.linuxfoundation.org/FHS_3.0/)
- [XDG Base Directory Specification 0.8](https://specifications.freedesktop.org/basedir/)
- [freedesktop.org Specifications](https://www.freedesktop.org/specifications/)
- [freedesktop.org의 역사](https://en.wikipedia.org/wiki/Freedesktop.org)
