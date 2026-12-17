---
title: "zoxide Cheatsheet"
description: "방문 이력을 학습해 디렉터리로 빠르게 점프한다."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["zoxide"]
permalink: "/reference/tools/zoxide/"
render_with_liquid: false
---

방문 빈도와 최근성을 결합한 **Frecency** 점수로 디렉터리 이동을 줄여주는 `cd` 보완 도구. 목적지를 대략 알고 있을 때 빠르다.

## 명령 구조와 선택 기준

```text
Shell에서 디렉터리 방문
          │ 셸 통합이 방문 경로 기록
          ▼
   zoxide 경로 DB (빈도·최근성)
          │
     z keyword ── 키워드 순서대로 경로 후보 매칭 ──> Frecency 최상위 경로로 이동
     zi keyword ── 매칭 후보 대화형 선택(fzf) ──> 디렉터리 이동

정확한 경로 이동은 cd, 파일 탐색은 Yazi의 역할
```

`z`는 방문 이력에 기반한 점프, `zi`는 interactive 선택이다. **셸 통합이 로드되어야 방문 기록 갱신과 디렉터리 이동 함수가 연결된다.** `fzf`의 `Alt-C`는 파일 시스템에서 후보를 찾는 반면 `zi`는 zoxide가 학습한 경로를 사용한다.

## 1. 경로 선택 — 기록 기반 점프

키워드는 경로 안에서 **입력 순서대로** 매칭되고, 마지막 키워드는 경로의 마지막 구성 요소에 매칭된다. 후보는 Frecency(방문 빈도 + 최근성)로 순위가 결정된다. `z`는 최상위 후보로 바로 이동하고 `zi`는 후보를 대화형으로 선택한다.

### 대표 명령

| 목적 | 명령 |
|---|---|
| 경로 일부로 이동 | `z repo` |
| 여러 단어로 좁히기 | `z work api` |
| 이전 디렉터리 | `z -` |
| 대화형 선택 | `zi` |
| 등록된 경로 조회 | `zoxide query keyword` |
| 전체 매칭 경로 조회 | `zoxide query -l keyword` |
| 점수 포함 조회 | `zoxide query -ls keyword` |
| 경로 추가 | `zoxide add /path/to/dir` |
| 경로 제거 | `zoxide remove /path/to/dir` |

## 2. 셸 통합·진단

### 설치와 Shell 통합

```sh
brew install zoxide fzf  # fzf는 zi의 대화형 선택에 사용
```

```sh
# ~/.zshrc
eval "$(zoxide init zsh)"
# ~/.bashrc
eval "$(zoxide init bash)"
```

```fish
# ~/.config/fish/config.fish
zoxide init fish | source
```

공식 설치 가이드는 초기화 코드를 셸 설정 끝에 두도록 권장한다. 사용 중인 셸에 해당하는 한 가지 초기화만 적용한다.

기본 alias/function으로 `z`와 `zi`가 제공된다.

**역할 구분:** `zoxide init zsh`는 방문 기록용 셸 훅과 `z`·`zi` 함수를 생성한다. `zoxide query`는 DB 검색만, `add`·`remove`는 경로 DB 변경을 수행한다. 기록되지 않은 경로는 직접 방문하거나 `zoxide add`로 등록한다.

**왜 별도 초기화가 필요한가?** 외부 실행 파일인 zoxide는 목적지를 계산할 수 있지만 부모 셸의 현재 디렉터리를 직접 바꿀 수 없다. `init`이 출력한 코드를 현재 셸에서 `eval`·`source`로 실행해야 이동 함수와 기록 훅이 등록된다. 셸 변경 시 알고리즘이나 DB를 다시 만드는 것이 아니라 초기화 연결부를 바꾸면 된다.

`z ..`, `z ~/work`처럼 실제 경로를 줄 수도 있다. `zoxide init zsh --cmd cd`로 초기화하면 명령 이름을 `cd`와 `cdi`로 바꿀 수 있다.

### 기록 관리와 이관

| 목적 | 명령 |
|---|---|
| 대화형 기록 편집 | `zoxide edit` |
| autojump 기록 가져오기 (macOS 예시) | `zoxide import --from=autojump ~/Library/autojump/autojump.txt` |
| 기존 rupa/z 기록 가져오기 | `zoxide import --from=z ~/.z` |

이관 후 기존 도구의 초기화는 제거해 중복 바인딩을 피한다. 원하는 경로가 먼저 나오지 않으면 `zoxide query -ls`로 점수를 확인하고 직접 방문·추가·제거하거나 대화형 편집을 사용한다.

## 관련

- 공식 저장소: <https://github.com/ajeetdsouza/zoxide>
- 비교: `cd`는 지정 경로 이동, `zoxide`는 방문 기록 기반 점프, [Yazi](2026-12-18-yazi-reference.md)는 탐색형 파일 관리 (`Z`로 zoxide 호출)
