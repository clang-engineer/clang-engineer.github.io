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
xxh myhost +s fish +RI "xxh-plugin-prerun-mytools+path+$HOME/mytools" +if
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

> 아래는 초기 Fish 중심 배포 구조의 기록이다. 현재 dotfiles는 [공통 Prerun과 셸별 사용자 설정의 책임 분리](2026-12-02-xxh-shell-independent-plugin-architecture.md)를 적용했다. 다운로드는 여전히 chezmoi가 담당한다.

현재 [dotfiles](https://github.com/clang-engineer/dotfiles)는 별도 다운로드 스크립트나 자체 Prerun 패키지 대신 chezmoi의 공식 externals 기능과 기존 Fish userconfig를 조합한다.

```text
직접 만든 Prerun 방식
  build.sh → xxh 패키지 → 원격 prerun → 셸

현재 chezmoi 방식
  xxh.yaml → chezmoi externals → Fish userconfig staging
           → xxh 패키지 → 원격 Fish 설정 → PATH
```

| 파일 | 역할 |
| --- | --- |
| .chezmoidata/xxh.yaml | 다운로드 URL, 아카이브 내부 경로, SHA256 |
| .chezmoiexternal.toml.tmpl | chezmoi의 다운로드 명세 |
| config.xxhc.tmpl | xxh 패키지 설치 명세 |

chezmoi는 다운로드, 체크섬 검증, 압축 해제 및 실행 권한 설정을 담당한다. xxh는 준비된 바이너리와 설정을 패키징하고 전송한다. 현재 Fish 설정이 동봉된 bin 경로를 PATH에 추가한다.

따라서 Fish 환경만 사용하고 현재 구성으로 충분하다면 새 Prerun 패키지를 만들 필요는 없다. 여러 셸에서 공통 환경을 재사용하거나 xxh 자체의 빌드 생명주기에 다운로드 작업을 통합하려는 경우에 로컬 Prerun 패키지를 고려한다.

이 글의 명령은 공식 로컬 소스 등록 문법을 기반으로 한 예시이며, 실제 사용자 정의 플러그인의 원격 실행 검증은 별도로 필요하다.
