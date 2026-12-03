---
title       : "xxh — SSH로 나만의 셸 환경을 가져가는 방법"
description : "SSH와 원격 셸 환경의 역할을 구분하고, xxh의 패키지 배포·HOME 격리·플러그인 구조와 chezmoi를 함께 사용하는 이유를 정리한다."
date        : 2026-12-01 18:56:00 +0900
categories  : [terminal, ssh]
tags        : [xxh, ssh, fish, shell, dotfiles, chezmoi]
pin         : false
hidden      : false
---

로컬에서는 Fish, fzf, ripgrep, bat처럼 익숙한 도구를 사용하지만, SSH로 다른 서버에 접속하면 그 서버에 설치된 셸과 도구를 사용해야 한다. 관리하는 서버가 늘어날수록 개인 설정을 서버마다 설치하고 관리하는 일도 늘어난다.

[xxh](https://github.com/xxh/xxh)는 이 문제를 원격 로그인 설정의 변경이 아니라 **개인 셸 환경의 패키징과 배포**로 해결하려는 프로젝트다.

## SSH가 연결을 제공한다면 xxh는 작업 환경을 준비한다

일반 SSH 접속과 xxh 접속의 차이는 네트워크 전송 방식보다 원격에서 어떤 환경을 실행하느냐에 있다.

```text
일반 SSH
로컬 터미널 ── SSH 접속 ──→ 원격 계정의 로그인 셸
                              └─ 서버에 설치된 도구와 설정

xxh
로컬 패키지 ── SSH 전송 ──→ 원격 계정의 ~/.xxh
                              ├─ 셸 실행 환경
                              ├─ 선택한 플러그인
                              └─ 개인 설정·동봉한 도구
```

xxh는 새로운 원격 접속 프로토콜이 아니다. SSH 인증과 원격 계정의 권한을 그대로 사용하면서, 접속할 때 별도의 셸 실행 환경을 준비한다.

터미널 에뮬레이터와 tmux, SSH가 각각 담당하는 역할은 [터미널 전체 스택](2026-09-05-tmux-ssh-terminal-stack.md)에서 확인할 수 있다. xxh는 그중 SSH를 통해 들어가는 원격 작업 환경을 구성하는 도구다.

## 왜 dotfiles만 복사하지 않는가

Fish 설정을 서버에 복사한다고 해서 Fish 실행 파일이나 fzf가 함께 설치되는 것은 아니다.

```text
개인 작업 환경
├─ 실행 파일       fish, fzf, rg, fd, bat
├─ 설정 파일       config.fish, vimrc
├─ 확장 기능       셸 플러그인, 함수, completion
└─ 실행 조건       PATH, OS·CPU, 라이브러리
```

설정과 실행 파일은 서로 다른 배포 대상이다. xxh의 셸 패키지는 원격 실행에 필요한 entrypoint를 제공하며, 플러그인은 추가 설정이나 도구를 준비한다. 대상 환경에 맞게 패키징된 경우 서버에 해당 셸을 시스템 패키지로 설치하지 않고도 사용할 수 있다.

다만 모든 셸 패키지가 실행 파일을 번들하는 것은 아니다. 예를 들어 Bash 패키지는 원격 Bash에 의존한다. Fish 패키지 역시 로컬 Fish의 버전을 그대로 복제하는 방식이 아니다.

## 셸과 플러그인의 역할

xxh의 확장 구조는 셸 종류와 셸 시작 전후의 역할을 기준으로 이해하면 된다.

```text
xxh
├─ Shell package
│  ├─ xxh-shell-fish
│  ├─ xxh-shell-zsh
│  └─ xxh-shell-bash
│
├─ Shell plugin
│  ├─ fish-userconfig
│  ├─ fish-fisher
│  └─ zsh-ohmyzsh
│
└─ Prerun plugin
   ├─ core
   ├─ dotfiles
   ├─ starship
   └─ zoxide
```

Shell plugin은 특정 셸의 초기화와 확장을 담당한다. Prerun plugin은 셸을 실행하기 전에 공통 도구나 설정을 준비하는 확장이다. 예를 들어 Fish 설정을 가져오는 userconfig와 프롬프트 프로그램을 준비하는 Starship 패키지는 담당하는 역할이 다르다.

공식 패키지 외에 직접 만든 패키지나 fork도 활용할 수 있다. 다만 플러그인마다 지원하는 OS, CPU, 빌드 방식과 초기화 조건을 확인해야 한다.

## 로컬 패키지와 원격 배포 경로

`+I`는 개별 바이너리나 설정 파일이 아니라 **xxh 패키지 이름**을 지정하는 옵션이다. 매번 명령행에 입력하는 대신 `~/.config/xxh/config.xxhc`에 선언할 수 있다.

실제 [dotfiles의 config.xxhc](https://github.com/clang-engineer/dotfiles/blob/main/chezmoi/dot_config/xxh/config.xxhc)는 Fish 런타임, 공식 Fish 사용자 설정 플러그인, 자체 공통 Prerun 플러그인을 선언한다.

```yaml
hosts:
  ".*":
    +s: fish
    +I:
      - xxh-shell-fish
      - xxh-plugin-fish-userconfig
      - "xxh-plugin-prerun-tools+path+~/.xxh/.xxh/config/xxh-plugin-prerun-tools"
```

`xxh myhost`로 접속하면 설정을 읽고 누락된 로컬 패키지를 설치한다. 기존 패키지가 있으면 재사용한다. `+I`가 로컬의 모든 dotfiles나 CLI 도구를 자동 수집하는 것은 아니다.

```text
로컬 PC — chezmoi가 준비
~/.xxh/.xxh/config/
├── xxh-plugin-prerun-tools/       공통 bin, vim-plug, build/prerun 훅
└── xxh-plugin-fish-userconfig/
    └── fish/                      config.fish, functions, greeting
           │
           │ 각 패키지의 build.sh → build/ → xxh 전송
           ▼
원격 계정의 ~/.xxh/
├── .xxh/shells/                   Fish 실행 환경
├── .xxh/plugins/
│   ├── xxh-plugin-prerun-tools/build/
│   │   ├── bin/                   PATH로 직접 사용
│   │   └── vim/                   VIMINIT으로 직접 사용
│   └── xxh-plugin-fish-userconfig/build/fish/
├── .config/fish/                  userconfig가 복사한 Fish 설정
└── .vim/                          플러그인·undo 등 영속 데이터
```

공통 Prerun과 Fish userconfig는 독립적으로 빌드·전송된다. 한 플러그인의 빌드 결과를 다른 플러그인에 복사하지 않는다. Vim 실행 파일은 서버 설치본을 사용한다. 자세한 훅 실행 순서와 분리 이유는 [로컬 Prerun 개발과 셸별 설정 책임 분리](2026-12-02-xxh-prerun-shell-plugin-architecture.md)에서 설명한다.

### 외부 CLI 도구는 반드시 Prerun plugin으로 배포해야 하는가

아니다. Shell plugin에도 바이너리와 설정을 동봉할 수 있다. 초기 Fish 중심 구성에서는 그렇게 했지만, 지금은 Bash·Zsh에서도 공통 도구를 재사용할 수 있도록 별도 Prerun으로 분리했다. Fish userconfig는 공식 플러그인의 설정 배치 기능만 활용한다.

chezmoi externals는 Linux x86_64용 fzf, rg, fd, bat, jq, zoxide, Starship, Lazygit의 다운로드와 체크섬 검증을 담당한다. 클라이언트의 macOS 실행 파일을 그대로 보내는 것이 아니다.

### 설치와 설정 변경의 구분

```sh
chezmoi apply --exclude=scripts ~/.config/xxh ~/.xxh
xxh +RI "xxh-plugin-prerun-tools+path+$HOME/.xxh/.xxh/config/xxh-plugin-prerun-tools"
xxh +RI xxh-plugin-fish-userconfig
xxh myhost +if
```

위는 두 플러그인을 모두 갱신하는 경우다. 변경한 패키지만 재빌드해도 된다. `+RI`는 로컬 패키지를 다시 만들고 `+if`는 원격 패키지를 다시 전송한다. 일반 재접속에서는 기존 패키지를 사용한다. Fish userconfig는 Fish 시작 설정을 읽은 뒤 파일을 복사하므로, 최초 배포나 설정 갱신 후에는 종료하고 다시 접속한다.

원격 HOME에는 이력과 플러그인 데이터가 남는다. 일상적인 갱신에 HOME 전체를 삭제하는 `+iff`는 사용하지 않는다. 구체적인 적용 절차는 [dotfiles 설치 문서](https://github.com/clang-engineer/dotfiles/blob/main/docs/setup.md#optional-portable-remote-shells-xxh)를 참고한다.

## HOME 격리는 무엇을 보호하는가

기본 xxh 세션에서는 원격 계정의 기존 HOME과 별도의 설정 경로를 사용한다.

```text
/home/user/
├─ .bashrc
├─ .config/                 기존 설정
└─ .xxh/
   ├─ .config/              xxh 세션 설정
   └─ ...                   배포된 환경
```

일반 SSH와 xxh 세션에서 서로 다른 개인 설정을 읽을 수 있다는 의미다. 로그인 셸을 바꾸거나 서버 전체의 설정을 수정할 필요가 없다.

그러나 HOME 격리는 보안 샌드박스가 아니다. xxh에서 실행한 프로그램은 원격 계정이 접근할 수 있는 파일과 시스템 자원에 접근할 수 있다. 파일이 원격에 남을 수 있으며, 플러그인 코드 역시 원격 계정 권한으로 실행된다. 회사나 고객 서버에서는 배포 허용 여부와 외부 바이너리 반입 정책을 먼저 확인해야 한다.

## chezmoi와 xxh를 함께 사용하는 이유

chezmoi는 개인 설정의 원본과 배포 상태를 관리하고, xxh는 SSH 접속 시 사용할 원격 실행 환경을 준비한다. 둘은 같은 역할을 두고 경쟁하는 도구가 아니다.

```text
dotfiles 저장소
      │ chezmoi로 렌더링
      ▼
로컬 설정 + xxh용 선별된 설정
      │ xxh 패키지 빌드
      ▼
대상 Linux용 셸·플러그인·도구
      │ SSH로 배포
      ▼
원격 xxh 세션
```

[공개 dotfiles 구성](https://github.com/clang-engineer/dotfiles/blob/main/docs/setup.md#optional-portable-remote-shells-xxh)에서도 이 역할 분리를 활용한다. Fish 설정과 일부 CLI 도구를 원격용으로 선별하고, 로컬 전용 설정과 비밀정보는 제외하는 방식이다.

이 구조에서는 설정 원본을 변경한 것, 로컬 xxh 패키지를 다시 빌드한 것, 원격 서버에 재배포한 것을 서로 다른 상태로 관리해야 한다.

## 다른 접근 방식과 비교

| 접근 방식 | 적합한 상황 |
| --- | --- |
| 일반 SSH | 서버의 표준 환경을 그대로 사용 |
| chezmoi | 지속적으로 관리하는 여러 머신의 설정 동기화 |
| [kyrat](https://github.com/fsquillace/kyrat) | SSH 접속 시 개인 설정 전송 |
| [kitty SSH kitten](https://sw.kovidgoyal.net/kitty/kittens/ssh/) | kitty 환경에서 원격 터미널 통합과 설정 전송 |
| xxh | 대상에 맞춘 셸·확장·도구를 묶어 원격 세션에 배포 |

서버를 직접 관리할 수 있다면 시스템 패키지 관리자와 chezmoi를 이용해 지속적인 개발 환경을 만드는 편이 더 적합할 수 있다. xxh의 장점은 시스템 설정을 바꾸지 않고 개인 작업 환경을 별도로 준비하는 데 있다.

반대로 오래된 Linux나 다른 CPU 아키텍처에서는 번들 바이너리의 호환성을 확인해야 한다. 코어의 인기도만으로 개별 플러그인의 유지보수 상태나 최신 셸 지원을 판단해서도 안 된다.

## 시작점

로컬에 xxh와 필요한 셸 패키지를 준비한 뒤, 기존 SSH 별칭으로 접속하는 것이 기본 흐름이다.

```sh
xxh myhost +s fish
```

설치·패키지 관리·설정 파일·원격 재배포 옵션은 [Devkit의 xxh 치트시트](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/xxh.md)에 정리했다. 플러그인 탐색은 [Devkit 자료 카탈로그](https://github.com/clang-engineer/devkit/blob/main/reference/catalog.json)와 [Radar](https://clang-engineer.github.io/radar/)에서 이어갈 수 있다.

직접 작성한 다운로드 스크립트를 xxh 패키지로 등록하고 갱신하는 방법은 [로컬 Prerun 개발과 셸별 설정 책임 분리](2026-12-02-xxh-prerun-shell-plugin-architecture.md)에서 이어서 설명한다.

## 참고 자료

- [xxh 공식 저장소](https://github.com/xxh/xxh)
- [xxh Wiki](https://github.com/xxh/xxh/wiki)
- [xxh 패키지 목록](https://github.com/orgs/xxh/repositories)
- [x-cmd 한국어 소개](https://www.x-cmd.com/ko/install/xxh-xxh/)
