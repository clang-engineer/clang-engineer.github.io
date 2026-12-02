---
title       : "xxh — 공통 Prerun과 셸별 사용자 설정의 책임 분리"
description : "Fish 중심 원격 환경에서 공통 CLI 도구와 Vim을 분리하고, Bash·Zsh에서도 재사용할 수 있는 xxh 플러그인 구조를 설계한다."
date        : 2026-12-02 19:40:00 +0900
categories  : [terminal, ssh]
tags        : [xxh, ssh, shell, fish, zsh, bash, fzf, chezmoi]
pin         : false
hidden      : false
---

[xxh의 기본 구조](2026-12-01-xxh-portable-remote-shell.md)와 [로컬 Prerun 플러그인 개발](2026-12-01-xxh-local-plugin-development.md)에 이어, 실제 dotfiles에서 공통 도구의 배포 책임을 셸별 설정으로부터 분리한다.

## 왜 분리하는가

기존 Fish userconfig는 Fish 설정뿐 아니라 fzf, rg, fd, bat, jq, Lazygit, zoxide, Starship 및 Vim 설정까지 함께 전송했다. 작동하는 구성이지만 공통 도구의 배포와 PATH 등록이 Fish에 의존한다.

```text
Before                         After
fish-userconfig                prerun-tools
├── Fish 설정                  ├── CLI 실행 파일 / rg.fzf
├── CLI 도구                   ├── Vim 설정
└── Vim 설정                   └── PATH / 환경변수
                               fish-userconfig
                               └── Fish 설정 / 키 바인딩
```

이것은 공식 규약이 강제하는 구조가 아니라 여러 셸을 조합할 때 적합한 책임 분리다.

## 1. 패키지의 역할과 실행 순서

| 종류 | 역할 | 예 |
| --- | --- | --- |
| Shell package | 셸 실행 환경, entrypoint | Fish portable, Zsh portable, 시스템 Bash |
| Prerun plugin | 셸 시작 전 공통 환경 | 자체 prerun-tools |
| Shell plugin | 해당 셸의 초기화 | fish-userconfig, Oh My Bash, Oh My Zsh |

### 로컬 준비 및 빌드

```text
chezmoi apply
  ├── 공통 Prerun 소스 준비 (bin, vim-plug, 훅)
  └── Fish 사용자 설정 준비 (config.fish, functions, greeting)

xxh myhost → config.xxhc → +I 패키지 설치 (누락 시)
  ├── shell-fish       build.sh → Fish Portable
  ├── prerun-tools     build.sh → build/bin, build/vim, prerun.sh
  └── fish-userconfig  build.sh → build/fish, pluginrc.fish
                             │
                             ▼
                      각 패키지를 원격 전송
```

### 원격 실행 순서

```text
entrypoint.sh (HOME/XDG, 실행 환경)
    ↓
prerun.sh (source: PATH, EDITOR, VISUAL, VIMINIT)
    ↓
Fish 실행 → 이미 배치된 config.fish 등 시작 설정 로딩
    ↓
xxh-config.fish → pluginrc.fish (공식 userconfig)
    ↓
build/fish/ → $XDG_CONFIG_HOME/fish/ 복사
    ↓
대화형 Fish 세션
```

Fish userconfig는 시작 설정 로딩 이후에 복사하므로 최초 설치 또는 설정 갱신 후에는 재접속해야 한다. Prerun의 공통 도구는 셸 시작 전에 PATH에 연결된다. 두 플러그인은 서로의 build 디렉터리에 파일을 넘기지 않는다.

| 실행 시점 | 로컬 build.sh | 원격 전송 | 원격 prerun/pluginrc |
| --- | --- | --- | --- |
| chezmoi apply | — | — | — |
| 최초 설치·접속 | 누락 패키지 빌드 | O | O |
| 일반 재접속 (이미 배포된 환경) | — | — | O |
| xxh +RI PACKAGE | O | — | — |
| xxh myhost +if | 기존 빌드 사용 (누락 시 설치) | O | O |

Fish·Zsh는 패키지에 실행 파일을 포함하지만 Bash는 서버에 설치된 Bash를 사용한다. 실제 실행 방법은 각 shell package의 entrypoint가 결정한다.

## 2. 실제 dotfiles의 공통 Prerun

실제 패키지 등록은 다음과 같다.

```yaml
hosts:
  ".*":
    +s: fish
    +I:
      - xxh-shell-fish
      - xxh-plugin-fish-userconfig
      - "xxh-plugin-prerun-tools+path+~/.xxh/.xxh/config/xxh-plugin-prerun-tools"
```

```text
dotfiles/
├── vim/                             설정 원본
├── assets/dashboard/remote/         원격 Vim 아트
└── chezmoi/
    └── dot_xxh/dot_xxh/config/
        ├── xxh-plugin-prerun-tools/
        │   ├── .chezmoiexternal.toml
        │   ├── exact_bin/
        │   ├── autoload/
        │   ├── executable_build.sh.tmpl
        │   └── prerun.sh
        └── xxh-plugin-fish-userconfig/fish/
            ├── config.fish.tmpl
            ├── functions/
            └── greeting/
```

chezmoi는 Linux x86_64 바이너리와 vim-plug를 준비한다. 로컬 build.sh는 bin과 저장소 루트의 vim/을 직접 복사한 뒤 vim-plug, 원격 대시보드 아트 및 현재 Tinty 테마(있는 경우)를 포함한다. 별도의 Vim staging 트리는 없다.

### 설정과 영속 데이터의 분리

```text
원격 xxh HOME (~/.xxh)
├── .xxh/plugins/xxh-plugin-prerun-tools/build/
│   ├── bin/          실행 파일
│   ├── vim/          배포된 설정 (vimrc, config, autoload, dashboard)
│   └── prerun.sh
├── .vim/
│   ├── plugged/      설치된 플러그인
│   └── undo/         영속 undo 데이터
└── .config/fish/     공식 userconfig가 배치한 Fish 설정
```

Prerun은 환경변수만 설정한다. 기본 격리 HOME에서는 `XXH_VIMRC`와 `VIMINIT`으로 배포된 vimrc를 직접 참조한다. HOME 재정의나 ~/.vim 심볼릭 링크가 있는 경우 Vim 설정을 강제하지 않는다.

Vim은 플러그인을 ~/.vim/plugged에 설치하고 이전 배포의 ~/.vim 및 ~/.vim/after를 runtimepath에서 제외한다. 이는 이전 설정·대시보드·테마가 혼합되지 않도록 하기 위한 것으로 기존 파일을 삭제하지 않는다. Vim 실행 파일은 서버 설치본을 사용한다.

```sh
chezmoi apply --exclude=scripts ~/.config/xxh ~/.xxh
xxh +RI "xxh-plugin-prerun-tools+path+$HOME/.xxh/.xxh/config/xxh-plugin-prerun-tools"
xxh +RI xxh-plugin-fish-userconfig
xxh myhost +if
```

위는 두 플러그인을 모두 갱신하는 예시다. 최초 설치 또는 Fish 설정 갱신 후 종료하고 다시 접속한다. 새 영속 플러그인 경로가 비어 있으면 Vim에서 `:PlugInstall`을 실행한다. 기존 원격 데이터는 자동 이관하지 않는다. 이전 Fish 전용 bin 경로가 universal fish_user_paths에 남은 서버는 [설치 문서](https://github.com/clang-engineer/dotfiles/blob/main/docs/setup.md#vim-in-xxh)의 일회성 정리 방법을 참고한다. 실제 원격 통합 검증은 별도로 필요하다.

## 3. 왜 Fish에만 userconfig가 있는가

공식 fish-userconfig는 사용자가 선별한 Fish 파일을 XDG_CONFIG_HOME/fish에 복사하는 편의 플러그인이다. Bash·Zsh에도 동일한 기능을 구현할 수 있지만 공식 생태계에 같은 이름의 범용 플러그인이 제공된다고 가정하지 않는다.

| 셸 | xxh 초기화 규약 |
| --- | --- |
| Fish | Fish 플러그인 초기화; userconfig가 네이티브 설정 경로에 복사 |
| Bash | xxh 전용 bashrc가 *pluginrc.sh를 source |
| Zsh | xxh 전용 zshrc가 *pluginrc.zsh를 source |

Bash는 --rcfile을 사용하고 Zsh는 ZDOTDIR을 패키지 경로로 지정한다. 따라서 일반 HOME에 .bashrc나 .zshrc를 복사하는 것만으로 자동 로딩된다고 가정하면 안 된다. Seamless Mode는 지원 플러그인의 세션 설정을 전달하는 별도 기능이지 설정 파일 전체 복제 기능은 아니다. Fish에만 userconfig가 만들어진 구체적인 역사적 이유는 확인하지 못했다.

## 4. 향후 Bash·Zsh 확장 — 설계 예시

```text
xxh-plugin-prerun-tools     공통 (이미 분리)
xxh-plugin-fish-userconfig  공식
xxh-plugin-bash-userconfig  필요 시 직접 구현
├── build.sh
└── pluginrc.sh
xxh-plugin-zsh-userconfig   필요 시 직접 구현
├── build.sh
└── pluginrc.zsh
```

Bash·Zsh용 개인 플러그인은 현재 구현 범위에 포함하지 않는다. Oh My Bash / Oh My Zsh만 실험할 때는 개인 userconfig가 필요하지 않을 수도 있다. 공식 프레임워크 플러그인과 개인 설정을 조합할 때는 초기화 순서 및 fzf·프롬프트 중복을 확인한다.

## 5. fzf — 공통 구현과 셸 어댑터

| 구성 | 책임 |
| --- | --- |
| fzf, fd, rg, bat, rg.fzf 실행 파일 | 공통 Prerun |
| 파일 검색 명령, 숨김/무시 토글, 미리보기 옵션의 원본 | chezmoi fzf.yaml |
| FZF_CTRL_T_COMMAND / OPTS의 셸별 렌더링 | 각 셸 설정 |
| Ctrl+F 입력 버퍼 연동 | 각 셸 설정 |
| zoxide·Starship·Atuin 초기화 | 각 셸 설정 |

공통 검색 도구가 선택 경로를 NUL 구분으로 출력해도 입력 버퍼에 삽입하는 방법은 다르다.

```text
rg.fzf --print0
    ├── Fish: string split0 → commandline --insert → bind
    ├── Zsh : ZLE / LBUFFER → zle -N → bindkey
    └── Bash: Readline / READLINE_LINE → bind -x
```

Fish의 Ctrl+T는 파싱한 디렉터리와 FZF_FILE_ROOT 전달에 의존하므로 모든 fzf 옵션을 무조건 Prerun으로 옮기는 것은 적절하지 않다. 공통 데이터와 셸별 실행 코드를 분리한다.

## 참고

- [실제 dotfiles 설치 문서](https://github.com/clang-engineer/dotfiles/blob/main/docs/setup.md#optional-portable-remote-shells-xxh)
- [Fish userconfig](https://github.com/xxh/xxh-plugin-fish-userconfig)
- [Bash 초기화 코드](https://github.com/xxh/xxh-shell-bash/blob/master/bashrc)
- [Zsh 실행 코드](https://github.com/xxh/xxh-shell-zsh/blob/master/zsh.sh)
- [공식 Prerun 제작 템플릿](https://github.com/xxh/cookiecutter-xxh-plugin-prerun)
- [xxh 치트시트](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/xxh.md)
