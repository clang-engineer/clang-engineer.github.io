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

```text
chezmoi externals (로컬 다운로드, 체크섬)
     ↓
build.sh (로컬 패키징)
     ↓
xxh (SSH 전송)
     ↓
entrypoint.sh (원격 HOME/XDG 설정)
     ↓
prerun.sh (source, PATH/VIMINIT 등)
     ↓
선택한 셸 → 셸별 플러그인과 초기화
```

Fish·Zsh는 패키지에 실행 파일을 포함하지만 Bash는 서버에 설치된 Bash를 사용한다. 실제 실행 방법은 각 shell package의 entrypoint가 결정한다.

## 2. 실제 dotfiles의 공통 Prerun

```text
~/.xxh/.xxh/config/
├── xxh-plugin-prerun-tools/
│   ├── build.sh
│   ├── prerun.sh
│   ├── bin/
│   └── vim/
└── xxh-plugin-fish-userconfig/
    └── fish/
        ├── config.fish
        ├── functions/
        └── greeting/
```

chezmoi가 Linux x86_64 바이너리와 설정을 준비한다. build.sh는 준비된 파일을 build 디렉터리로 복사하고, prerun.sh는 원격 패키지의 bin을 PATH에 등록한다. Vim 실행 파일은 원격 설치본을 사용한다. Vim 설정은 패키지 재배포와 분리된 `$XXH_HOME/.local/share/xxh-tools/vim/`에 복사하여 플러그인 설치 데이터가 유지되게 한다. 예전 Fish 프로파일의 데이터는 자동 이관하지 않는다.

```sh
chezmoi apply --exclude=scripts ~/.config/xxh ~/.xxh
xxh +RI "xxh-plugin-prerun-tools+path+$HOME/.xxh/.xxh/config/xxh-plugin-prerun-tools"
xxh +RI xxh-plugin-fish-userconfig
xxh myhost +s fish +if
```

갱신 후 Fish 설정 로딩을 위해 종료하고 다시 접속한다. 새 Vim 프로파일에서 필요하면 `:PlugInstall`을 실행한다. +iff로 HOME을 삭제하지 않는다. 현재 코드의 실제 원격 통합 검증은 별도로 필요하다.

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
