---
title: "xxh Cheatsheet"
description: "SSH 위의 셸·플러그인 배포, HOME 격리와 로컬·원격 상태 관리."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["xxh"]
permalink: "/reference/tools/xxh/"
render_with_liquid: false
---

> SSH 접속 위에 셸·플러그인 환경을 준비해 원격에서 실행한다. SSH 인증은 그대로 쓰고, 로그인 셸이나 시스템 설정은 바꾸지 않는다.

**설계 원칙**: Portable(대상 OS용 환경을 패키징), Hermetic(별도 HOME·XDG 사용), Careful(전송할 설정을 명시적으로 선택). 시스템 설치나 root 권한 없이 사용할 수 있지만, 원격 계정의 권한과 서버 정책은 그대로 적용된다.

## 빠른 참조

| 목적 | 명령 |
|---|---|
| 접속 (설정의 기본 셸 사용) | `xxh myhost` |
| Fish 선택 | `xxh myhost +s fish` |
| 원격 설치 승인 | `xxh myhost +i` |
| 로컬 패키지 설치 / 목록 | `xxh +I PACKAGE` / `xxh +L` |
| 로컬 패키지 재설치 / 제거 | `xxh +RI PACKAGE` / `xxh +R PACKAGE` |
| 로컬 원본에서 설치 | `xxh +I "xxh-plugin-prerun-mytools+path+$HOME/mytools"` |
| 원격 패키지 재배포 | `xxh myhost +if` |
| 상세 진단 | `xxh myhost +vv` |

> 로컬 패키지 설치(`+I`), 원격 설치 승인(`+i`), 원격 재배포(`+if`)는 서로 다른 작업이다. `+iff`는 원격 HOME 전체를 삭제하므로 일상적인 갱신에 사용하지 않는다.

## 작동 모델 — 로컬 패키지 → 원격 환경 → 셸

```text
로컬                                           원격 Linux
~/.config/xxh/config.xxhc → xxh 옵션 선택
                              │
~/.xxh/.xxh/{shells,plugins} ─┤
  소스 설치·빌드               └─ SSH로 전송 ──→ 계정 HOME 아래 .xxh
                                                       │
~/.ssh/config ── 접속·인증 ─────────────────────→ entrypoint 실행
                                                       │
                                                  prerun 플러그인
                                                       ↓
                                                  선택한 셸 시작
                                                       ↓
                                                  셸 전용 플러그인
                                                       ↓
                                                  격리된 HOME의 세션
```

**패키지 설치는 로컬 상태**, **배포는 원격 상태**를 바꾼다. 첫 접속에는 다운로드·빌드·전송이 필요하고, 다음 접속은 배포한 환경을 재사용한다. 로컬 dotfiles 전체가 자동 복사되는 것은 아니다.

공식 README의 기본 원격 대상은 **Linux x86_64**다. ARM은 셸별 지원·릴리스 산출물을 확인한다. macOS 클라이언트에서 사용한다고 macOS 바이너리를 Linux로 복사할 수 있는 것은 아니다. 특히 `xxh-shell-bash`는 Bash를 번들하지 않고 **원격에 설치된 Bash**를 사용한다.

Fish는 로컬 버전이 그대로 전송되는 것이 아니다. 확인한 upstream [Fish 빌드 스크립트](https://github.com/xxh/xxh-shell-fish/blob/master/build.sh)는 **Fish 3.4.1 / Linux x86_64** 산출물을 고정해서 내려받는다. 로컬 Fish 4.x의 문법·키 이름·플러그인을 그대로 쓸 수 있다고 가정하지 말고, 사용할 패키지의 빌드 스크립트와 실제 원격 버전을 확인한다.

## 1. 설치·접속 — SSH 옵션은 `-`, xxh 옵션은 `+`

로컬에 다음 중 하나로 설치한다.

```sh
brew install xxh          # Homebrew
# 또는: pipx install xxh-xxh
# 또는: x install xxh-xxh   # x-cmd가 설치된 클라이언트
```

```text
xxh [SSH 옵션] [user@]host[:port] [xxh 옵션]
xxh [패키지 관리 옵션]
```

`myhost`는 자신의 `~/.ssh/config` 별칭으로 바꾼다. 키·계정·ProxyJump는 SSH 설정에 두고, 같은 별칭을 xxh에 넘긴다.

```sh
xxh myhost +s bash +i                             # Bash 환경 배포·진입; 설치 질문 생략
xxh myhost +s fish                                # 이번 연결은 Fish
xxh -p 2222 -i ~/.ssh/id_ed25519 user@host +s zsh   # SSH 포트·개인키 + xxh 셸 선택
xxh myhost +e EDITOR=vim +v                        # 환경변수 전달·진행 로그
```

| 문법 | 대상·의미 |
|---|---|
| `-p`, `-l`, `-i`, `-J`, `-o` | SSH 포트·사용자·개인키·점프 호스트·접속 옵션 |
| `+s bash/fish/zsh/xonsh/osquery` | 사용할 셸 entrypoint 선택 |
| `+e NAME=VALUE` | 환경변수 전달; 여러 번 지정 가능, entrypoint 지원 필요 |
| `+v` / `+vv` | 일반 / 상세 진단 로그 |
| `+q` | 조용한 출력 |

`-i`는 **SSH 개인키**, `+i`는 **원격 설치 승인**, `+I`는 **로컬 패키지 설치**다. xxh가 지원하는 SSH 인자는 `xxh --help`에서 확인한다. 모든 `ssh` 옵션을 그대로 받는다고 가정하거나 `ssh`를 alias로 일괄 치환하지 않는다.

### 비밀번호 인증에서 `sshpass`를 요구할 때

일반 `ssh`는 접속되는데 xxh가 `Install sshpass to using password`로 종료한다면, xxh의 비밀번호 자동 전달에 필요한 **로컬** 의존성을 설치한다. 아래는 Homebrew를 쓰는 클라이언트의 설치 명령이며, 서버에 실행하지 않는다.

```sh
brew install sshpass
```

[Homebrew sshpass](https://formulae.brew.sh/formula/sshpass)는 비밀번호 인증용 보조 도구다. 장기적으로는 SSH 키 인증을 권장하며, 키 인증에는 `sshpass`가 필요 없다. 비밀번호를 공개 설정이나 명령 예제에 넣지 않는다.

### 지원 셸

공식 README의 지원 상태 기준이며, 최신 셸 버전이나 모든 CPU 지원을 보장하는 것은 아니다.

| 셸 | 상태 | 대표 확장 | Seamless |
|---|---|---|---|
| Bash | stable | Oh My Bash | `xxh.bash` |
| Zsh | stable | Oh My Zsh, p10k | `xxh.zsh` |
| Fish | stable | Fisher, userconfig | 미구현 |
| Xonsh | stable | Python 기반 셸 | `xxh.xsh` |
| osquery | beta | SQL 기반 시스템 조회 | — |
| Fish AppImage, Elvish | alpha | 실험적 지원 | — |

## 2. 패키지 — 셸과 플러그인을 로컬에서 준비

```sh
xxh +I xxh-shell-bash +I xxh-plugin-bash-ohmybash   # 없으면 로컬 설치
xxh +L                                            # 로컬 패키지 목록
xxh +RI xxh-plugin-bash-ohmybash                   # 로컬 패키지 재설치
xxh +R xxh-plugin-bash-ohmybash                    # 로컬 패키지 제거
```

| 이름 패턴 | 실행 역할 |
|---|---|
| `xxh-shell-<shell>` | 원격 실행 entrypoint와 셸 환경 |
| `xxh-plugin-<shell>-<name>` | 해당 셸에서 로드할 설정·확장 |
| `xxh-plugin-prerun-<name>` | 셸 시작 전에 실행할 공통 Bash 스크립트 |

설정 파일과 실행 파일은 별도 배포 대상이다. 모든 셸 패키지가 바이너리를 동봉하는 것은 아니다. Bash 패키지는 원격 Bash에 의존하고, Fish 패키지는 로컬 Fish 버전을 그대로 복제하는 방식이 아니다. 대상 OS·CPU·라이브러리 호환성을 확인한다.

플러그인 로드는 선택한 셸의 entrypoint·초기화 스크립트가 담당한다. Bash 플러그인을 설치했다고 Fish에서도 실행되는 것은 아니다.

공식 조직 패키지는 이름만, fork는 GitHub URL로 지정한다. 아래는 **소스 지정 형식**이며 실제 저장소 주소로 바꾼다.

```text
xxh +I https://github.com/OWNER/xxh-shell-NAME
xxh +I xxh-shell-NAME+path+/absolute/path/to/xxh-shell-NAME
```

`+RI`는 **로컬 소스 갱신**이지 기존 원격 배포 갱신이 아니다. 원격에도 반영하려면 다음 연결에서 `+if`로 재배포한다.

GitHub 브랜치나 일반 Git 저장소도 소스로 지정할 수 있다. 예시는 실제 저장소와 브랜치로 바꾼다.

```text
xxh +I https://github.com/OWNER/xxh-shell-NAME/tree/BRANCH
xxh +I xxh-shell-NAME+git+https://github.com/OWNER/REPO.git
```

### 로컬 플러그인 등록 — 직접 작성한 스크립트 연결

일반 다운로드 스크립트를 xxh에 직접 등록하는 것이 아니라, xxh의 빌드·초기화 규약에 맞춘 패키지를 설치한다. 원본 경로는 사용자가 자유롭게 정할 수 있다.

```text
~/mytools/                    사용자 관리 원본
├── build.sh                  로컬 다운로드·빌드
└── prerun.sh                 원격 초기화
          │
          │ +I 이름+path+절대경로
          ▼
~/.xxh/                       xxh 관리 영역
          │
          │ SSH 전송
          ▼
원격 prerun → 선택한 셸 실행
```

```sh
xxh +I "xxh-plugin-prerun-mytools+path+$HOME/mytools"
xxh +L
xxh myhost +s fish +if
# 원본 변경 후 재설치·재배포
xxh +RI "xxh-plugin-prerun-mytools+path+$HOME/mytools"
xxh myhost +s fish +if
```

위 예시는 실제 플러그인 원본이 준비되어 있다는 전제다. 빌드 스크립트는 배포할 build 디렉터리와 필요한 파일을 구성해야 한다. 디렉터리에 파일을 놓기만 하면 임의의 스크립트가 자동 실행되는 것은 아니다. [공식 개발 예제](https://github.com/xxh/cookiecutter-xxh-plugin-prerun)와 [로컬 Prerun 개발 가이드](https://clang-engineer.github.io/posts/terminal/2026-12-01-xxh-local-plugin-development/)를 참고한다.

## 3. 설정 — 반복할 옵션을 호스트별로 저장

기본 파일은 `~/.config/xxh/config.xxhc`다. XDG 설정을 사용하면 `$XDG_CONFIG_HOME/xxh/config.xxhc`, 다른 파일은 `+xc FILE`로 지정한다.

```yaml
hosts:
  ".*":                          # 호스트 이름 정규식
    +s: bash

  myhost:
    +I:                          # 접속 시 누락된 로컬 패키지 설치
      - xxh-shell-bash
      - xxh-plugin-bash-ohmybash
    +e:
      - EDITOR=vim

  "lab-.*":
    +s: fish
    +I:
      - xxh-shell-fish
      - xxh-plugin-fish-userconfig
```

`hosts`는 SSH 서버를 등록하는 목록이 아니라 **xxh 인자를 추가할 매칭 규칙**이다. SSH 주소·인증은 `~/.ssh/config`, 셸·플러그인·격리 경로는 `config.xxhc`로 나눈다. 비밀번호·토큰은 설정이나 `+e`에 저장하지 않는다. 공개 플러그인으로 개인 설정을 옮기기 전에도 비밀정보를 제거한다.

명령줄의 `+s fish`는 설정의 Bash 기본값을 이번 접속에서 덮어쓴다. `+I`를 설정에 선언했다면 매번 수동 설치할 필요는 없지만, 이미 설치한 패키지를 다시 빌드하는 옵션은 아니다.

### 호스트별 분기와 환경변수 전달

모든 호스트의 기본 셸을 Fish로 통일해도, 서버 그룹별 환경변수·패키지·경로를 추가할 수 있다.

```yaml
hosts:
  ".*":
    +s: fish
    +I:
      - xxh-shell-fish
      - xxh-plugin-fish-userconfig

  "^dev-":
    +e:
      - SERVER_ROLE=development

  "^prod-":
    +e:
      - SERVER_ROLE=production

  '^192\.168\.10\.':
    +e:
      - SERVER_ROLE=internal
```

| 접속 예 | 적용되는 규칙 |
|---|---|
| `xxh dev-01` | 공통 Fish + 개발 환경변수 |
| `xxh prod-01` | 공통 Fish + 운영 환경변수 |
| `xxh 192.168.10.25` | 공통 Fish + 내부망 환경변수 |
| `xxh other-01` | 공통 Fish만 |

- 매칭 대상은 명령에 입력한 호스트 문자열이다. SSH 별칭으로 접속하면 실제 `HostName` IP가 아니라 별칭으로 매칭한다. 사용자명·포트는 대상 호스트에서 분리된다.
- Python `re.match()`를 사용하므로 문자열 시작에서 매칭한다. 정확히 일치시키려면 `^prod-01$`처럼 끝을 고정한다. IP 접두사도 정규식이며 CIDR 판정이나 DNS 조회가 아니다. YAML 작은따옴표 안에서는 IP의 점을 `\.`로 이스케이프한다.
- 매칭되는 모든 규칙을 파일 순서대로 읽고 CLI 인자를 마지막에 추가한다. `+s` 같은 단일 값은 뒤의 값이 우선하며, `+I`·`+e`처럼 반복 가능한 옵션은 누적된다. 특정 호스트에서 셸을 바꾸더라도 공통 `+I` 목록이 자동 제거되지는 않는다. 중복 환경변수 이름은 피한다.
- `+e NAME=VALUE`는 지원하는 셸 entrypoint에 환경변수를 전달한다. 원격 설정이나 프로그램이 값을 덮어쓸 수도 있다. 비밀번호·토큰은 전달 예제에 넣지 않는다.

```sh
xxh dev-01 +e SERVER_ROLE=development
# 원격 셸에서
printenv SERVER_ROLE
```

| 변수 | 활용 |
|---|---|
| `EDITOR=vim` | 기본 편집기 (셸 설정에서 덮어쓰지 않을 때) |
| `APP_ENV=development` | 해당 변수를 읽는 애플리케이션 환경 선택 |
| `SERVER_ROLE=production` | 사용자 정의 변수; Starship custom module 등에서 읽어 운영 서버 표시 |

`SERVER_ROLE`을 전달한다고 Starship에 자동 표시되는 것은 아니다. 프롬프트에서 별도로 읽도록 구성해야 한다. 현재 dotfiles는 공통 Fish 프로파일만 활성화하고 호스트별 분기는 주석 예시로 유지한다.

구현 근거: [xxh 설정 인자 파싱 코드](https://github.com/xxh/xxh/blob/master/xxh/xxh_xxh/xxh.py), [Fish entrypoint](https://github.com/xxh/xxh-shell-fish/blob/master/entrypoint.sh).

### 공통 Prerun과 Fish userconfig — 독립 패키지

#### 바이너리를 준비하는 세 가지 방법

| 방법 | 다운로드 담당 | xxh 연동 |
|---|---|---|
| 수동 또는 별도 셸 스크립트 | 사용자·curl 등 | userconfig staging에 배치 |
| 기존/직접 만든 xxh 플러그인 | 플러그인의 build.sh | +I로 패키지 설치 |
| chezmoi externals | chezmoi 내장 기능 | userconfig staging에 배치 |

Shell plugin에도 바이너리를 동봉할 수 있다. Prerun은 여러 셸이 공통으로 사용하는 도구 및 환경을 준비하기 좋은 확장 지점이지만, 자동 OS·CPU 탐지를 보장하지는 않는다.

#### 실제 chezmoi 연동 예시

[dotfiles](https://github.com/clang-engineer/dotfiles)는 Fish 셸과 공식 fish-userconfig, 로컬 공통 Prerun을 선언한다. 바이너리 다운로드·체크섬 검증은 chezmoi externals가 담당한다.

```text
chezmoi/
├── dot_config/xxh/config.xxhc       셸·플러그인 선언
└── dot_xxh/dot_xxh/config/
    ├── xxh-plugin-prerun-tools/
    │   ├── .chezmoiexternal.toml    바이너리 URL·SHA256
    │   ├── executable_build.sh.tmpl  공통 bin/vim 패키징
    │   ├── prerun.sh                 원격 PATH·VIMINIT
    │   ├── exact_bin/
    │   └── autoload/                 공통 vim-plug 명세 재사용
    └── xxh-plugin-fish-userconfig/fish/
        ├── config.fish.tmpl
        ├── functions/
        └── greeting/
```

```yaml
hosts:
  ".*":
    +s: fish
    +I:
      - xxh-shell-fish
      - xxh-plugin-fish-userconfig
      - "xxh-plugin-prerun-tools+path+~/.xxh/.xxh/config/xxh-plugin-prerun-tools"
```

현재 설정은 정적 YAML이며 xxh가 로컬 소스의 `~`를 확장한다. upstream xxh의 로컬 소스 복사 구현은 경로의 공백을 안전하게 처리하지 못하므로 공백 없는 경로를 사용한다.

공통 Prerun은 Linux x86_64용 fzf, rg, fd, bat, jq, zoxide, Starship, Lazygit와 rg.fzf 스크립트, Vim 설정을 제공한다. Vim 실행 파일은 원격 설치본을 사용한다. build.sh는 저장소 루트의 vim/을 직접 복사하고 vim-plug, 원격 대시보드 및 현재 Tinty 테마(있는 경우)를 포함한다. 별도 Vim staging은 없다.

```text
chezmoi apply → 공통 도구와 Fish 설정 준비
xxh +I 또는 +RI
  ├── shell-fish/build.sh → Fish Portable
  ├── prerun-tools/build.sh → build/bin, build/vim, prerun.sh
  └── fish-userconfig/build.sh → build/fish, pluginrc.fish
                           ↓
                    xxh 원격 전송
                           ↓
entrypoint.sh → HOME/XDG → prerun.sh → Fish 시작
                           ↓
             xxh-config.fish → pluginrc.fish
                           ↓
               XDG_CONFIG_HOME/fish에 복사
```

두 플러그인은 독립적으로 빌드·전송된다. Prerun은 원격에서 파일을 복사하지 않고 PATH, EDITOR, VISUAL 및 격리 HOME의 VIMINIT을 설정한다. Vim 설정은 배포된 build/vim에서 직접 읽고, 설치된 플러그인과 undo는 각각 ~/.vim/plugged 및 ~/.vim/undo에 보존한다. 이전 ~/.vim 런타임은 패키지 설정과 섞이지 않도록 제외한다. HOME을 재정의하거나 ~/.vim이 심볼릭 링크인 경우 패키지 Vim 설정을 강제하지 않는다. 과거 설정이나 데이터를 삭제·자동 이관하지 않는다.

| external type | 용도 |
|---|---|
| `file` | 단일 파일 (jq 등) |
| `archive-file` | 아카이브 내부 특정 파일 (fzf, rg 등) |
| `archive` | 전체 런타임 트리 |

```sh
chezmoi apply --exclude=scripts ~/.config/xxh ~/.xxh
xxh myhost +i
```

Bash·Zsh용 개인 플러그인은 아직 구현하지 않았다. 공식 프레임워크 플러그인을 실험하거나 별도 pluginrc를 작성할 수 있다. 자세한 구조는 [공통 Prerun과 셸별 사용자 설정의 책임 분리](https://clang-engineer.github.io/posts/terminal/2026-12-02-xxh-shell-independent-plugin-architecture/)와 [dotfiles 설치 문서](https://github.com/clang-engineer/dotfiles/blob/main/docs/setup.md#optional-portable-remote-shells-xxh)를 참고한다.

#### 설정 선별 및 갱신

[Fish userconfig 플러그인](https://github.com/xxh/xxh-plugin-fish-userconfig)은 로컬의 `~/.xxh/.xxh/config/xxh-plugin-fish-userconfig/fish/`를 빌드에 묶고, 원격 xxh 세션의 `$XDG_CONFIG_HOME/fish/`에 복사한다. 가져갈 `config.fish`, `functions/`, `completions/`, `conf.d/` 등을 이 준비 디렉터리에 선별해서 둔다. 플러그인이 비밀정보를 걸러 주지는 않으므로 secrets·`fish_variables`·히스토리는 넣지 않는다.

| 가져갈 기능 | 설정 외에 준비할 것 |
|---|---|
| fzf 파일 검색·미리보기 | 원격 fzf와 설정에서 호출하는 fd·bat 등 |
| Atuin 이력 검색 | 원격 Atuin과 `atuin init fish \| source` 초기화 |
| 사용자 Ctrl+F 같은 바인딩 | 대상 Fish 함수·스크립트와 그 실행 의존성; Fish 기본 키와 구분 |

플러그인은 fzf·Atuin 같은 외부 도구를 자동으로 내려받지 않는다. 현재 구성에서는 공통 Prerun이 실행 파일과 PATH를 제공하고 Fish userconfig는 셸 통합만 담당한다. Bash 스크립트에는 원격 Bash도 필요하다. 로컬에서 Linux용 파일을 렌더링한다면 클라이언트 OS가 아니라 **대상 Linux** 기준으로 분기해 macOS 경로·클립보드 명령을 섞지 않는다.

로컬의 [lazygit](2026-12-18-lazygit-reference.md)이나 [LazyVim](2026-12-18-lazyvim-reference.md)도 자동으로 따라오지 않는다. lazygit 실행 파일과 Neovim 런타임은 서버 PATH에 있거나 명시적으로 동봉해야 한다. LazyVim은 **Neovim 설정·플러그인 구성**이므로 Neovim 실행 파일만 준비해도 복제되지 않는다. 기본 HOME·XDG 격리에서는 서버 계정의 기존 Neovim·lazygit 설정도 자동으로 읽지 않으므로, **실행 파일의 부재와 설정의 부재**를 구분한다.

이미 준비·배포한 설정을 갱신할 때는 **로컬 준비 파일 → 로컬 빌드 → 원격 패키지**를 각각 반영한다.

```sh
chezmoi apply --exclude=scripts ~/.config/xxh ~/.xxh  # 현재 dotfiles 기준
xxh +RI "xxh-plugin-prerun-tools+path+$HOME/.xxh/.xxh/config/xxh-plugin-prerun-tools"
xxh +RI xxh-plugin-fish-userconfig        # 로컬 준비 파일로 플러그인 재빌드
xxh myhost +s fish +if                    # 원격 패키지 재배포·접속
```

`chezmoi apply` 자체는 xxh 빌드 캐시나 원격 호스트를 갱신하지 않는다. Fish userconfig 플러그인은 **Fish가 시작 설정을 읽은 뒤** 파일을 복사하므로, 최초 배포·갱신 후에는 접속한 셸에서 `exit`하고 로컬에서 `xxh myhost +s fish`로 다시 접속해 시작 설정을 읽게 한다. `+if`는 HOME 전체를 지우는 `+iff`와 구분한다.

## 4. 원격 상태 — 배포 경로·HOME·삭제 범위

기본 배포 경로는 원격 계정의 `~/.xxh`이고, 세션의 `$HOME`과 XDG 경로도 그 아래를 가리킨다. **설정·캐시를 분리하는 방식이지 보안 샌드박스가 아니다.** 원격 계정이 접근할 수 있는 자원에 접근할 수 있고 파일이 원격에 남을 수 있다. 회사·고객 서버의 배포 허용 여부와 외부 바이너리 반입 정책을 확인한다.

| 연결에 추가할 인자 | 세션 `$HOME` | `XDG_CONFIG_HOME` |
|---|---|---|
| 없음 | `/home/user/.xxh` | `/home/user/.xxh/.config` |
| `+hhh '~'` | `/home/user` | `/home/user/.xxh/.config` |
| `+hhh '~' +hhx '~'` | `/home/user` | `/home/user/.config` |

`/home/user`는 원격 계정 HOME의 예시다. `'~'`는 로컬 셸이 확장하지 않도록 인용한다. 실제 HOME을 쓰면 실행한 도구가 기존 설정·캐시를 변경할 수 있다.

`~`와 `cd ~`는 **현재 세션의 `$HOME`**을 따른다. 기본 xxh 세션에서는 `/home/user/.xxh`로 이동하며, Fish 프롬프트도 이 경로를 `~`로 표시한다. 계정 자체의 홈 디렉터리가 바뀐 것은 아니다. `cd /home/user`로 원래 홈에서 작업해도 세션의 HOME·XDG 격리는 유지된다.

| 옵션 | 바꾸는 원격 상태 |
|---|---|
| `+i` | 필요한 설치를 질문 없이 승인 |
| `+if` | 원격 xxh 패키지를 제거하고 재배포; 로컬 갱신 반영에 사용 |
| `+iff` | **원격 xxh HOME 전체 삭제** 후 재설치; 그 안의 파일·설정·패키지 유실 |
| `+hh PATH` | xxh 배포 경로 변경; 세션 HOME 선택인 `+hhh`와 별개 |
| `+hhr` | 연결 종료 후 원격 xxh HOME 삭제; 보존할 데이터가 없는 별도 임시 경로에만 사용 |

`+if`도 패키지 내부 수정은 보존하지 않는다. `+iff`를 일반 업데이트 옵션처럼 쓰지 않는다. `+R`로 로컬 패키지를 지워도 이미 배포된 원격 상태가 자동으로 없어지지는 않는다.

## 5. 실행 변형·진단

| 목적 | 명령·조건 |
|---|---|
| 원격 명령 실행 후 종료 | `xxh myhost +s bash +hc 'uname -s'` — entrypoint가 지원할 때 |
| 현재 셸의 지원 설정 전달 | Zsh에서 `source xxh.zsh myhost` — sourcing 스크립트와 대응 플러그인이 필요 |
| SSH 없이 현재 호스트에서 환경 구성 | `xxh local +s fish` — **실험 기능**, 빌드에 필요한 도구가 현재 호스트에 있어야 함 |
| SSH 대신 다른 연결 명령 | `xxh myhost +c et` — Eternal Terminal 등 해당 전송 방식의 전제 조건 필요 |

### Seamless Mode

지원 셸의 sourcing 스크립트를 사용해 현재 셸의 지원 설정을 원격 환경에 전달하는 방식이다. 일반 SSH 명령 전체를 자동으로 대체하는 기능은 아니다. 전송되는 설정 범위를 먼저 검토한다.

```sh
# 로컬 Zsh에서 실행 (xxh.zsh 스크립트 준비 필요)
source xxh.zsh myhost +I xxh-plugin-zsh-ohmyzsh
```

Fish는 공식 지원표에서 아직 미구현이므로 일반 xxh 접속과 userconfig를 사용한다.

문제는 단계별로 나눈다.

- **접속·인증 실패**: 먼저 `ssh myhost`로 SSH 경로를 분리해 확인한다. 키·agent·ProxyJump는 [SSH 치트시트](2026-12-18-ssh-reference.md)를 참고한다.
- **다운로드·빌드·배포 실패**: `+vv`로 실패 단계를 확인한다. 선택한 셸의 CPU 지원, 필요한 로컬 빌드 도구, 원격 쓰기·실행 권한을 확인한다.
- **설정을 바꿔도 이전 환경**: 로컬 패키지·빌드와 원격 배포를 구분한다. 소스를 고쳤다면 로컬 재설치 후 원격 재배포가 필요하다.
- **설정·기록이 평소와 다름**: xxh 세션 안에서 `printenv HOME XDG_CONFIG_HOME`으로 실제 경로를 확인한다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 패키지 관리 | [xxh](https://github.com/xxh/xxh#installing-xxh-packages) | `+I`·`+L`·`+RI`·`+R` 내장 관리; 별도 관리자 불필요 |
| 셸 entrypoint | [Bash](https://github.com/xxh/xxh-shell-bash), [Fish](https://github.com/xxh/xxh-shell-fish), [Zsh](https://github.com/xxh/xxh-shell-zsh) | 원격 셸 실행·플러그인 로드 |
| 셸 프레임워크 연동 | [Oh My Bash](https://github.com/xxh/xxh-plugin-bash-ohmybash), [Oh My Zsh](https://github.com/xxh/xxh-plugin-zsh-ohmyzsh), [Fisher](https://github.com/xxh/xxh-plugin-fish-fisher) | 기존 프레임워크·플러그인 관리자를 xxh 셸에 연결 |
| Fish 설정 전송 | [userconfig](https://github.com/xxh/xxh-plugin-fish-userconfig) | 승인한 Fish 설정 트리를 빌드·전송; 실행 파일 자동 설치와는 별개 |
| 공통 prerun | [core](https://github.com/xxh/xxh-plugin-prerun-core), [dotfiles](https://github.com/xxh/xxh-plugin-prerun-dotfiles) | 셸 시작 전 도구·설정 준비; core는 xxh-sudo·xxh-tmux 등 제공 |
| 공통 도구 | [Starship](https://github.com/izissise/xxh-plugin-prerun-starship), [zoxide](https://github.com/xxh/xxh-plugin-prerun-zoxide), [Python](https://github.com/xxh/xxh-plugin-prerun-python) | 프롬프트·디렉터리 탐색·Python 런타임 준비; 실제 지원 버전과 빌드 요구사항 확인 |
| 제작 템플릿 | [shell-example](https://github.com/xxh/xxh-shell-example), [prerun cookiecutter](https://github.com/xxh/cookiecutter-xxh-plugin-prerun) | 개인 셸 entrypoint·공통 플러그인을 만드는 출발점 |

### 공통 prerun 사용 예시

```sh
xxh +I https://github.com/izissise/xxh-plugin-prerun-starship +I xxh-plugin-prerun-zoxide
xxh myhost +s fish +if
```

기존 배포를 갱신하는 예시다. 도구가 제공되더라도 셸별 초기화와 PATH를 확인한다. 직접 동봉한 바이너리나 기존 프롬프트와 중복되지 않도록 선택한다. 플러그인은 원격에서 계정 권한으로 실행되는 코드이므로 소스·다운로드 산출물·서버 정책을 검토한 뒤 사용한다.

## 참고

- [xxh 구조와 배포 흐름](https://clang-engineer.github.io/posts/terminal/2026-12-01-xxh-portable-remote-shell/)
- [공통 Prerun과 셸별 사용자 설정의 책임 분리](https://clang-engineer.github.io/posts/terminal/2026-12-02-xxh-shell-independent-plugin-architecture/)
- [로컬 Prerun 플러그인 개발과 등록](https://clang-engineer.github.io/posts/terminal/2026-12-01-xxh-local-plugin-development/)
- [x-cmd 한국어 소개 — 설치·설계·활용 사례](https://www.x-cmd.com/ko/install/xxh-xxh/)
- [공식 README — 설치·지원 셸·사용법](https://github.com/xxh/xxh)
- [공식 Wiki — 설정 파일](https://github.com/xxh/xxh/wiki#config-file)
- [공식 Wiki — HOME·XDG 격리](https://github.com/xxh/xxh/wiki#how-to-set-homeuser-as-home-on-host)
- [공식 Wiki — 플러그인](https://github.com/xxh/xxh/wiki#plugins)
- 관련 셸 문법: [Bash](2026-12-18-shell-reference.md), [Fish](2026-12-18-fish-reference.md), [Zsh](2026-12-18-zsh-reference.md)

명령 옵션은 xxh **0.8.16**의 로컬 `xxh --help`와 공식 문서로 대조했다. 실제 원격 접속·셸 빌드는 별도 호스트에서 확인해야 한다.
