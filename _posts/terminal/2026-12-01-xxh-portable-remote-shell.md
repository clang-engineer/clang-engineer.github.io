---
title       : "xxh와 chezmoi — 원격 셸 환경 이식과 설정 재현의 역할 분담"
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

SSH·xxh의 원격 환경 배포 구조는 [xxh 치트시트](../cheatsheets/2026-12-18-xxh-reference.md)로 통합했다. 연결 계층의 관계는 [터미널 전체 스택](2026-09-05-tmux-ssh-terminal-stack.md), 작업 상태 유지와 환경 이식의 차이는 [원격 개발 환경](2026-12-12-remote-development.md)에서 설명한다.

## 왜 dotfiles만 복사하지 않는가

설정 파일을 복사하는 것과 실행 파일을 배포하는 것은 다르다. 따라서 지속적으로 관리하는 머신의 설정은 chezmoi로 재현하고, 접속할 때 필요한 별도 실행 환경은 xxh로 준비한다.

## 셸과 플러그인의 역할

Shell·Shell plugin·Prerun의 구조와 패키지 문법은 [xxh 치트시트](../cheatsheets/2026-12-18-xxh-reference.md)에 모았다. 공통 도구와 셸별 설정을 나누는 실제 구현은 아래와 후속 글에서 다룬다.

## 로컬 패키지와 원격 배포 경로

`+I`는 개별 바이너리나 설정 파일이 아니라 **xxh 패키지 이름**을 지정하는 옵션이다. 매번 명령행에 입력하는 대신 `~/.config/xxh/config.xxhc`에 선언할 수 있다.

실제 [dotfiles의 config.xxhc](https://github.com/clang-engineer/dotfiles/blob/main/chezmoi/dot_config/xxh/config.xxhc)는 Fish 런타임, 공식 Fish 사용자 설정 플러그인, 자체 공통 Prerun 플러그인을 선언한다.

패키지 선언과 실제 배포 경로, 공통 Prerun과 셸별 설정의 분리, 빌드·재배포 절차는 [로컬 Prerun 개발과 셸별 설정 책임 분리](2026-12-02-xxh-prerun-shell-plugin-architecture.md)에서 설명한다.

외부 CLI 도구는 반드시 Prerun으로 배포할 필요는 없다. Shell plugin에도 동봉할 수 있지만 여러 셸에서 재사용하려면 공통 Prerun으로 분리하는 편이 적합하다. chezmoi externals는 대상 Linux용 바이너리 다운로드와 체크섬 검증을 담당한다.

로컬 패키지 재빌드(`+RI`)와 원격 재배포(`+if`)는 별개다. 일반 재접속에서는 기존 패키지를 사용하며, 일상적인 갱신에 원격 HOME 전체를 삭제하는 `+iff`는 사용하지 않는다.

## HOME 격리는 무엇을 보호하는가

HOME·XDG 분리, 원격 파일 보존과 삭제 범위는 [xxh 치트시트](../cheatsheets/2026-12-18-xxh-reference.md)의 원격 상태 절을 기준으로 한다.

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

설치·패키지 관리·설정 파일·원격 재배포 옵션은 [Devkit의 xxh 치트시트](../cheatsheets/2026-12-18-xxh-reference.md)에 정리했다. 플러그인 탐색은 [Devkit 자료 카탈로그](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/data/tool-catalog.json)와 [Radar](https://clang-engineer.github.io/radar/)에서 이어갈 수 있다.

직접 작성한 다운로드 스크립트를 xxh 패키지로 등록하고 갱신하는 방법은 [로컬 Prerun 개발과 셸별 설정 책임 분리](2026-12-02-xxh-prerun-shell-plugin-architecture.md)에서 이어서 설명한다.

## 참고 자료

- [xxh 공식 저장소](https://github.com/xxh/xxh)
- [xxh Wiki](https://github.com/xxh/xxh/wiki)
- [xxh 패키지 목록](https://github.com/orgs/xxh/repositories)
- [x-cmd 한국어 소개](https://www.x-cmd.com/ko/install/xxh-xxh/)
