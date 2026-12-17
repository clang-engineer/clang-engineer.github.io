---
title: "Nushell — 구조화 데이터 파이프라인 치트시트"
description: "구조화 데이터 파이프라인, 표 필터링·정렬, 외부 명령과 설정 문법."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["nushell"]
permalink: "/reference/tools/nushell/"
render_with_liquid: false
---

> Nu는 `ls`, `open` 같은 내장 명령이 **텍스트 대신 테이블·레코드·리스트**를 내보내는 셸이다. Bash·Zsh·Fish 문법과 호환되지 않는다. 정확한 옵션은 `help <명령>`에서 확인한다.

## 한눈에 보는 작동 모델

```text
파일 / 입력값 ──> 내장 명령 (ls, open, from json)
                         │ 구조화된 값: 테이블의 행·열 / 레코드 / 리스트
                         ▼
                where · sort-by · select · get
                         │
                         ├──> 화면에 표로 표시
                         ├──> save로 파일에 저장
                         └──> 외부 명령에 전달할 때는 문자열·바이트로 변환

외부 명령 (git, rg 등) ──> 대개 텍스트·바이트 스트림
                           └──> from json / lines / parse 등으로 해석한 뒤 열 처리
```

`|` 모양은 익숙해도 **내장 명령 사이에는 값**, 외부 명령과의 경계에는 **텍스트/바이트**가 흐른다는 점이 다르다. 외부 프로그램의 출력을 Nu가 자동으로 표로 파싱하지는 않는다.

## 30초 실습 — 목록에서 찾고 정렬하기

```nu
ls -al                                      # 숨김 파일 + 상세 열
ls | where name =~ 'log'                    # name 열에 log가 포함된 행
ls | where type == file | sort-by size -r   # 파일만, 큰 순서대로
ls | select name size modified              # 볼 열만 선택
```

`where`는 행, `select`는 열을 좁힌다. `get name`은 열을 **값 목록으로 추출**한다. `first 5`로 행 수를 제한할 수 있다. `ls`는 기본적으로 현재 디렉터리 항목을 나열한다. 재귀 이름 패턴이 필요하면 `ls **/*.nu`처럼 glob을 지정한다. 파일 내용 검색은 `rg '패턴'`, 대화형 후보 선택은 `fzf`가 더 알맞다.

## 파일·데이터를 읽고 변환하기

| 입력/목적 | 대표 명령 | 결과 |
|---|---|---|
| JSON 파일 읽기 | `open data.json` | 레코드 또는 테이블 등 구조화된 값 |
| CSV 파일 읽기 | `open data.csv` | 헤더를 열로 가진 테이블 |
| JSON 문자열 파싱 | `'[{"name":"a"}]' | from json` | 테이블 |
| 필드 추출 | `open data.json | get users` | `users` 필드 값 |
| 행/열 가공 | `where size > 1mb` / `select name size` | 필터된 테이블 |
| 결과 저장 | `... | to json | save result.json` | JSON 텍스트 파일 |

`open`은 확장자를 보고 형식을 해석한다. 원문이 필요하면 `open --raw file.txt`를 쓴다. 읽기와 쓰기를 한 번에 실험할 때 기존 파일을 덮어쓰지 않도록 `save` 대상 경로를 확인한다.

## 셸 문법 — Bash·Fish에서 옮겨올 때

| 할 일 | Nushell | 기억할 점 |
|---|---|---|
| 지역 변수 | `let name = 'nu'` | `$name`으로 읽음 |
| 환경 변수 | `$env.EDITOR = 'nvim'` | 자식 프로세스에 전달 |
| PATH 확인 | `$env.PATH` | Nu에서는 경로 목록으로 취급 |
| 명령 결과 저장 | `let files = (ls | get name)` | 괄호로 파이프라인 결과 사용 |
| 조건 | `if $name == 'nu' { 'yes' } else { 'no' }` | 명시적 블록 문법 |
| 반복 | `1..3 | each { |n| $n * 2 }` | 각 입력값을 변환 |
| 파일로 출력 | `'hi' | save hello.txt` | 기존 파일 덮어쓰기는 `save -f` |
| 이전 셸로 복귀 | `exit` | `nu`로 들어온 경우 부모 셸로 돌아감 |

Bash의 `export FOO=bar`, Fish의 `set -gx FOO bar`, Nu의 `$env.FOO = 'bar'`는 문법이 서로 다르다. 다른 셸의 설정을 `source`해서 재사용할 수 없다. 기존 스크립트는 해당 실행기(`bash script.sh`, `fish script.fish`)로 실행한다.

## 외부 명령과의 경계

```nu
rg 'TODO' .                          # 외부 CLI는 그대로 실행
^ls -al                              # ^로 같은 이름의 Nu 내장 명령 대신 외부 명령 선택
'[{"name":"a"}]' | from json | get name  # 문자열 → 테이블 → 값 목록
```

`git`, `rg`, `nvim`처럼 PATH에 있는 프로그램은 실행할 수 있지만, `git status`의 텍스트가 자동으로 열을 가진 표가 되지는 않는다. JSON을 출력하는 CLI라면 `... | from json`으로 해석한다. `^ls`는 외부 `ls`가 실제 PATH에 있을 때만 동작한다.

## 설정·별칭·명령 발견

```nu
$nu.config-path                       # 현재 config.nu 경로
config nu                             # 설정 파일을 편집기로 열기
alias ll = ls -al                     # 현재 세션에서만 사용
scope aliases                         # 로드된 별칭 확인
help ls                               # 내장 명령·옵션 확인
help --find 'json'                    # 도움말 검색
```

별칭을 계속 쓰려면 `alias ll = ls -al`을 `config.nu`에 넣고 새 Nu 세션을 시작한다. 파이프라인처럼 한 명령을 넘는 동작은 `alias`가 아니라 `def`로 정의한다. Nu는 보통 `config.nu`에서 설정·별칭을 읽고, `env.nu`와 autoload 디렉터리도 지원한다. macOS의 기본 설정 위치는 `~/Library/Application Support/nushell`, Linux는 `~/.config/nushell`이며 **실제 경로는 `$nu.config-path`로 확인**한다. 편집기가 없다면 `$env.EDITOR`를 먼저 설정한다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 내장 확장 | [Nu 표준 라이브러리](https://www.nushell.sh/book/standard_library.html) · [모듈](https://www.nushell.sh/book/modules.html) | Nu 코드·명령 재사용 |
| 플러그인 | [Nu plugins](https://www.nushell.sh/book/plugins.html) | 구조화 데이터 명령 확장 |
| 실험적 패키지 관리자 | [nupm](https://github.com/nushell/nupm) | 아직 실험 단계인 Nu 패키지 관리 프로젝트 |
| 공유 자료 | [nu_scripts](https://github.com/nushell/nu_scripts) · [awesome-nu](https://github.com/nushell/awesome-nu) | 스크립트 예제·큐레이션 |
| 연동 | [Starship](https://starship.rs/guide/#step-2-set-up-your-shell-to-use-starship) · [mise](https://mise.jdx.dev/shell-setup.html#nushell) · [Atuin](https://docs.atuin.sh/latest/guide/installation/#installing-the-shell-plugin) | 각 도구의 Nu 전용 초기화 필요 |

## 더 알아보기

- [Nushell Book](https://www.nushell.sh/book/) · [Bash에서 옮겨오기](https://www.nushell.sh/book/coming_from_bash.html) · [Aliases](https://www.nushell.sh/book/aliases.html)
- [Shell](2026-12-18-shell-reference.md) · [Fish](2026-12-18-fish-reference.md) · [Zsh](2026-12-18-zsh-reference.md) — 텍스트 기반 셸 문법과 비교할 때
- [fd](2026-12-18-fd-reference.md) · [rg](2026-12-18-rg-reference.md) · [fzf](2026-12-18-fzf-reference.md) — 경로 탐색·내용 검색·대화형 선택
