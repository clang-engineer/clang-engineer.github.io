---
title       : "xxh — 로컬 Prerun 플러그인 개발과 등록"
description : "직접 작성한 다운로드 스크립트를 xxh 패키지로 연결하는 방법과 chezmoi externals의 역할을 정리한다."
date        : 2026-12-01 19:40:00 +0900
categories  : [terminal, ssh]
tags        : [xxh, ssh, shell, plugin, chezmoi]
pin         : false
hidden      : false
---

[xxh의 기본 구조](2026-12-01-xxh-portable-remote-shell.md)를 이해했다면 다음 질문은 공식 플러그인이 없는 도구를 어떻게 연결하는가이다. 다운로드 스크립트 자체를 등록하는 것이 아니라 xxh의 **패키지 규약에 맞춘 디렉터리**를 패키지 소스로 등록한다.

## 1. 원본 경로와 패키지 관리 영역

```text
~/mytools/                      사용자 관리 영역
├── build.sh                    로컬 빌드
└── prerun.sh                   원격 초기화
       │
       │ +I 이름+path+절대경로
       ▼
~/.xxh/                         xxh 패키지 관리 영역
       │
       │ 패키지 빌드 및 SSH 전송
       ▼
원격 xxh 환경
       └── prerun 실행 → 선택한 셸 실행
```

원본은 dotfiles 저장소나 별도 프로젝트 디렉터리 등 원하는 위치에 둘 수 있다. xxh 내부 관리 경로에 직접 파일을 넣을 필요도, GitHub에 공개 저장소를 만들 필요도 없다.

## 2. 등록과 갱신

```sh
xxh +I "xxh-plugin-prerun-mytools+path+$HOME/mytools"
xxh +L
xxh myhost +s fish +if
```

- `xxh-plugin-prerun-mytools`: 패키지 이름
- `+path+`: 로컬 디렉터리에서 설치
- `$HOME/mytools`: 원본의 절대 경로 (셸에서 확장)

원본을 변경한 뒤에는 로컬 재설치와 원격 재배포를 구분한다.

```sh
xxh +RI "xxh-plugin-prerun-mytools+path+$HOME/mytools"
xxh myhost +s fish +if
```

`+I`는 없는 패키지를 설치하고, `+RI`는 재설치하며, `+if`는 원격 환경을 다시 설치하도록 요청한다. 매 접속마다 다운로드 스크립트가 새로 실행되는 것은 아니다.

Git 저장소에서도 같은 패키지를 설치할 수 있다. 로컬 경로는 개발과 검증에 특히 유용하다.

## 3. 빌드와 초기화의 역할

| 단계 | 실행 위치 | 역할 |
| --- | --- | --- |
| build.sh | 로컬 | 대상 OS/CPU에 맞는 바이너리 준비, 검증, 배포 산출물 구성 |
| prerun.sh | 원격 | 셸 시작 전 환경변수, PATH, 설정 등 준비 |
| Shell plugin | 원격 초기화 | 셸별 함수, completion, 키 바인딩 등 |

빌드 스크립트는 xxh가 배포할 build 디렉터리에 필요한 파일과 초기화 스크립트를 준비해야 한다. 단순히 원본 디렉터리에 스크립트를 두는 것만으로 모든 파일이 자동 배포되는 것은 아니다. 실제 구현은 아래 공식 예제를 참고한다.

- [xxh 공식 패키지 설치 문서](https://github.com/xxh/xxh#installing-xxh-packages)
- [xxh Wiki: 개발 및 Prerun](https://github.com/xxh/xxh/wiki)
- [Zoxide Prerun 예제](https://github.com/xxh/xxh-plugin-prerun-zoxide)
- [dotfiles Prerun 예제](https://github.com/xxh/xxh-plugin-prerun-dotfiles)

Prerun은 공통 환경을 구성하기 좋은 확장 지점이다. 다만 셸 독립성, OS/CPU 자동 탐지 및 호환성은 개별 구현에 달려 있다. 원격에서 실행되는 스크립트는 원격 계정 권한을 가진다.

## 4. chezmoi를 사용하는 경우

현재 [dotfiles](https://github.com/clang-engineer/dotfiles)는 다운로드를 chezmoi externals에 맡기고, 로컬 Prerun 플러그인은 패키징과 환경변수 설정에 집중한다.

```text
chezmoi apply → bin/ 및 autoload/plug.vim 준비
      │
      ▼
xxh +I 또는 +RI → 로컬 패키지 소스 복사
      │
      └── build.sh → build/bin, build/vim, build/prerun.sh
                          │
                          ▼
                    xxh 원격 전송
                          │
                          ▼
                    prerun.sh → PATH, EDITOR, VIMINIT
```

| 파일 | 역할 |
| --- | --- |
| Prerun의 .chezmoiexternal.toml | Linux용 바이너리 URL·버전·SHA256 |
| autoload/.chezmoiexternal.toml.tmpl | 공통 vim-plug 명세 재사용 |
| executable_build.sh.tmpl | chezmoi가 실행 가능한 build.sh로 렌더링 |
| prerun.sh | 원격 셸 실행 전 환경변수 설정 |
| config.xxhc | xxh 패키지 등록 (정적 YAML) |

현재 build.sh의 두 경로는 서로 다르다. `root`는 실행 중인 build.sh의 부모 디렉터리로, xxh가 설치한 로컬 패키지 경로다. `source_dir`는 chezmoi가 `.chezmoi.sourceDir | dir`로 렌더링한 dotfiles 저장소 루트다. Vim 설정이 chezmoi 디렉터리 바깥의 `vim/`에 있으므로 이 경로를 참조한다.

핵심 복사 명령은 다음과 같다.

```bash
cp -R -- "$root/bin" "$source_dir/vim" "$root/build/"
```

이어 vim-plug, 원격 대시보드 아트, 존재하는 경우 로컬 Tinty 테마를 build/vim에 포함한다. 원본 vim 디렉터리를 그대로 복사하므로 생성된 플러그인·undo·임시 파일을 원본에 두지 않는다.

원격에서는 Prerun이 배포된 bin을 PATH에 등록하고, 기본 격리 HOME에서 VIMINIT으로 build/vim/vimrc를 직접 읽도록 설정한다. 매 접속 시 Vim 설정을 다시 복사하거나 삭제하지 않는다. 설치한 플러그인과 undo는 ~/.vim 아래에 보존한다.

Fish 설정은 공식 fish-userconfig가 독립적으로 패키징하고 배치한다. 자세한 책임 분리와 셸별 초기화 순서는 [공통 Prerun과 셸별 사용자 설정의 책임 분리](2026-12-02-xxh-shell-independent-plugin-architecture.md)를 참고한다.

이 글의 명령은 패키지 규약과 실제 저장소 구현을 기준으로 설명한다. 실제 대상 서버에서의 동작 검증은 별도로 필요하다.
