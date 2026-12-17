---
title: "chezmoi — Dotfiles 상태·변환·배포 지도"
description: "dotfiles를 source/target 모델로 선언적으로 관리한다."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["chezmoi"]
permalink: "/reference/tools/chezmoi/"
render_with_liquid: false
---

> chezmoi는 여러 컴퓨터의 설정 파일을 **관리 원본(Source)에서 원하는 결과(Target)로 해석하고 실제 홈(Destination)에 적용**한다. 단순 복사 도구가 아니라 상태 변환·검증·재현 도구다.

## 전체 작동 모델 — Source → Target → Destination

```text
                 Git Repository (버전·공유)
                         │ init / update
                         ▼
Destination (~) ── add / re-add ──> Source State [1]
    실제 파일                         │
       ▲                       속성·Template·Data·External [2]
       │                              │
       │                              ▼
       │                         Target State
       │                         (원하는 파일 상태)
       │                              │
       │                     diff / status / verify
       │                              │
       └──────────── apply ───────────┘ [3]

별도 실행: run_ / run_once_ / run_onchange_ → 적용 과정의 Script [3]
경계: Git = Source 버전 관리 / Secret = 암호화·접근 권한 [4]
```

**Source는 관리 원본, Target은 해석·렌더링된 원하는 상태, Destination은 현재 실제 파일**이다. `apply`는 Target을 Destination에 반영하며 `add`·`re-add`는 반대 방향으로 실제 파일의 내용을 Source에 가져온다. 자동 양방향 동기화는 아니다.

## 1. Source 관리 — 등록·편집·재현

| 목적 | 명령 | 상태 변화 |
|---|---|---|
| 관리 시작 | `chezmoi init` | Source 디렉터리 초기화 |
| 기존 파일 등록 | `chezmoi add ~/.zshrc` | Destination → Source |
| Source 편집 | `chezmoi edit ~/.zshrc` | Source 변경 |
| 실제 파일 재수집 | `chezmoi re-add ~/.zshrc` | Destination → Source 갱신 |
| Source 경로 확인 | `chezmoi source-path ~/.zshrc` | 해당 파일의 관리 원본 위치 조회 |
| 새 컴퓨터 초기화 | `chezmoi init <repository-url>` | 원격 저장소를 Source로 가져옴 |
| 원격 변경 반영 | `chezmoi update` | Source 갱신 후 Destination 적용 |

기본 Source 경로는 `~/.local/share/chezmoi`이며 설정으로 달라질 수 있다.

**대표 흐름:** `chezmoi add ~/.zshrc` → `chezmoi edit ~/.zshrc` → `chezmoi diff` → `chezmoi apply`. 다른 컴퓨터에서는 Source 저장소를 `init`으로 가져와 적용한다. `update`는 로컬 파일을 Git에 자동 업로드하는 명령이 아니다.

### 파일 이름이 배포 속성을 결정한다

```text
Source                         Destination
dot_zshrc                  →   ~/.zshrc
private_dot_ssh/           →   ~/.ssh/ (그룹·기타 권한 제거)
executable_script          →   ~/script (실행 권한)
symlink_dot_vimrc          →   ~/.vimrc (심볼릭 링크)
dot_zshrc.tmpl             →   ~/.zshrc (템플릿 렌더링)
dot_config/exact_myapp/    →   ~/.config/myapp/ (미관리 항목 제거)
```

접두어와 접미사는 이름·권한·종류·관리 정책을 지정한다. 속성 변경은 `chezmoi chattr`로 한다.

### 일반 디렉터리 vs exact_

```text
관리 대상: a.vim, b.vim   /   기존 실제 파일: a.vim, b.vim, old.vim

config/        → apply → a.vim, b.vim, old.vim
exact_config/  → apply → a.vim, b.vim
```

일반 디렉터리는 선언된 항목만 관리하고, `exact_`는 미관리 **직속 항목**도 제거한다(무시 규칙 제외). 대상 이름에는 접두어가 붙지 않는다. 기존에 관리되는 하위 디렉터리까지 엄격하게 관리하려면 그 디렉터리에도 `exact_`가 필요하다. 단, 미관리 디렉터리 자체가 삭제 대상이 될 수 있으므로 홈 전체나 사용자 데이터가 섞인 경로에는 신중히 사용한다.

External로 선언한 파일도 관리 대상이다. 예를 들어 상위 `.chezmoiexternal.toml`에 `bin/fzf` 등을 선언하고 `exact_bin/.keep`을 두면, Git에서 빈 디렉터리 정책을 유지하면서 명세에서 제거된 바이너리를 로컬 배치 경로에서 정리할 수 있다. `.keep`은 Source의 숨김 파일이므로 배포되지 않는다. 적용 전 `chezmoi diff`와 `chezmoi apply --dry-run`으로 삭제 범위를 확인한다.

## 2. Target 생성 — Template·Data·External

```text
Source (.tmpl) ───────┐
Data (OS·사용자 설정) ├──> Template 렌더링 ──┐
Secret Store ────────┘                      ├──> Target
External (URL·archive·Git) ────────────────┘
```

같은 Source라도 OS나 컴퓨터별 Data에 따라 다른 Target을 만들 수 있다. `chezmoi data`로 입력값을, `chezmoi cat ~/.zshrc`로 렌더링된 결과를 확인한다.

```gotmpl
{{ if eq .chezmoi.os "darwin" }}
export EDITOR=nvim
{{ else }}
export EDITOR=vim
{{ end }}
```

환경별 입력은 `.chezmoidata.*`, 재사용 템플릿은 `.chezmoitemplates/`에 둔다. Secret을 주입하더라도 Destination의 평문과 권한은 별도로 보호해야 한다.

### 파일 배치 방식 — 복사·참조·외부 파일

| 방식 | 결과 |
|---|---|
| `{{ include "path" }}` | 파일 내용 그대로 삽입 (단일 파일) |
| `includeTemplate` | 다른 템플릿을 렌더링해 삽입 |
| `symlink_` | 원본을 참조하는 링크 생성 |
| `.chezmoiexternal.toml` | 파일·아카이브·Git 저장소를 관리 대상으로 추가 |

```toml
# .chezmoiexternal.toml
["bin/tool"]
    type = "file"
    url = "https://example.org/tool"
    executable = true
```

External 유형은 `file`, `archive`, `archive-file`, `git-repo`이며, 다운로드 파일은 버전 고정 URL과 `checksum.sha256`으로 검증할 수 있다. `refreshPeriod`는 캐시 갱신 주기다.

`file://`도 지원하며 로컬 파일은 매번 디스크에서 읽는다. `include`는 디렉터리를 통째로 복사하지 않으므로 여러 파일은 `glob`으로 external 목록을 생성할 수 있다.

```gotmpl
# .chezmoiexternal.toml.tmpl
# 예: .chezmoiroot가 chezmoi/인 저장소의 형제 vim/config/
{{ $root := joinPath (.chezmoi.sourceDir | dir) "vim/config" }}
{{ range glob (joinPath $root "*.vim") }}
[{{ printf "config/%s" (base .) | quote }}]
    type = "file"
    url = {{ urlJoin (dict "scheme" "file" "path" .) | quote }}
{{ end }}
```

실제 파일을 복사하므로 심링크를 따라가지 않는 원격 패키징 도구에도 유용하다. 위 예시는 직속 `.vim` 파일만 대상으로 하며, 재귀 복사에는 상대 경로 유지와 생성 데이터 제외가 필요하다. 삭제 관리가 필요하면 해당 배치 디렉터리에 `exact_`를 선언한다.

## 3. Destination 적용 — 비교·적용·스크립트

| 명령 | 역할 |
|---|---|
| `chezmoi status` | 마지막 기록·Destination·Target의 상태 차이 확인 |
| `chezmoi diff` | 실제 내용 차이 확인 |
| `chezmoi apply --dry-run` | 적용할 작업 미리보기 |
| `chezmoi apply` | Target을 Destination에 반영 |
| `chezmoi apply ~/.config/fish` | 지정한 대상만 적용; 디렉터리는 기본적으로 재귀 적용 |
| `chezmoi apply --exclude=scripts ~/.config/fish` | 지정한 대상에서 Script 실행을 제외 |
| `chezmoi verify` | Destination이 Target과 일치하는지 검사 |

```sh
chezmoi diff                 # 변경 내용 확인
chezmoi apply --dry-run      # 적용 동작 미리보기
chezmoi apply                # 실제 적용
chezmoi verify               # 적용 후 확인
```

부분 적용은 Source 이름이 아닌 **Destination 경로**를 지정한다. 여러 경로도 지정할 수 있으며 `chezmoi diff`로 같은 범위를 비교한다.

`--exclude=scripts`는 파일 배치만 하고 설치·빌드 등 `run_*` 작업은 생략한다.

| Source 접두어 | 실행 의미 |
|---|---|
| `run_` | 적용할 때 실행하는 Script |
| `run_once_` | 렌더링된 내용의 해시별로 성공 실행 1회 |
| `run_onchange_` | 같은 Script의 렌더링된 내용이 마지막 성공 실행과 달라지면 실행 |

`before_` / `after_`로 적용 전후 실행을 지정한다. 다른 파일의 변경을 감지하려면 `.tmpl` Script에 `# {{ include "packages.txt" | sha256sum }}`처럼 해시를 포함한다. Script는 반복 실행에도 안전하게 작성하고, 가능한 한 선언적 배치를 우선한다.

### 변경을 어떻게 구분하는가 — 마지막 적용 기록과 status

앞의 세 상태만으로는 지금 target과 destination이 다른 이유를 구분하기 어렵다. source가 변경된 것인지, 프로그램이 destination을 직접 수정한 것인지 판단하려면 비교 기준이 하나 더 필요하다.

chezmoi는 마지막으로 자신이 기록한 상태(Last Written State)를 로컬의 영속 상태에 보관한다. 별도의 설정 원본이나 Git 커밋을 의미하지 않으며, 외부에서 destination이 변경되었는지 판단할 때 사용하는 기준이다.

```text
Source State + 머신별 데이터
      │
      └─ 계산 ────────────────────────────────┐
                                               ↓
Last Written State     Destination State     Target State
마지막 기록             현재 홈 파일          원하는 상태
       │                       │                  │
       └──── 첫째 칸 비교 ──────┘                  │
                               └── 둘째 칸 비교 ──┘

                               ←── apply ─────────┘
```

`chezmoi status`의 두 칸은 서로 다른 질문에 답한다.

- 첫째 칸: 마지막 기록과 비교해 현재 홈 파일이 달라졌는가?
- 둘째 칸: 현재 홈 파일을 원하는 상태로 맞추려면 어떤 변경이 필요한가?

이미 관리하는 일반 파일의 수정 사례를 기준으로 비교하면 다음과 같다. `·`은 실제 출력에서의 공백을 표현한다.

| 상태 | 마지막 기록 / 현재 홈 / 목표 | 해석 |
|---|---|---|
| `··` | A / A / A | 변경 없음(보통 출력되지 않음) |
| `·M` | A / A / B | 홈은 그대로이고 적용할 변경이 있음 |
| `M·` | A / B / B | 홈은 변경됐지만 이미 목표와 일치 |
| `MM` | A / B / A 또는 C | 홈도 변경됐고 적용할 내용도 다름 |

`MM`이라고 해서 source가 변경되지 않았다고 단정할 수는 없다. target이 A일 수도 있고 C일 수도 있다. `status`는 두 비교의 결과를 압축해서 보여주는 것이지 변경 원인이나 사용자의 의도까지 판단하지 않는다. 파일의 추가·삭제 및 스크립트 실행 상태는 [공식 status 명세](https://www.chezmoi.io/reference/commands/status/)를 참고한다.

`re-add`는 이미 관리 중인 변경된 일반 파일을 Source로 가져온다. 파일에 템플릿 속성이 있다면 렌더 결과를 무작정 재수집하지 말고 Source의 분기 의도를 확인한다. 대상 없는 실행은 여러 변경 파일을 포함할 수 있으므로 필요한 경로를 지정한다.

## 4. Git·비밀값·안전한 재현

```text
Git          : Source의 버전·원격 동기화
chezmoi      : Source → Target → Destination
age / GPG    : Source 비밀값 암호화
Secret Store : 렌더링 시 필요한 비밀값 제공
```

**다른 컴퓨터에 재현하는 흐름**은 Source를 Git에 저장 → 새 컴퓨터에서 `chezmoi init <repository-url>` → `chezmoi diff` → `chezmoi apply`다. 환경별 Template·Data가 다르면 Target도 달라진다.

개인키·Secret Store 인증 정보는 저장소 밖에서 보호하고, 복호화된 Destination·실행 로그도 별도로 관리한다. `.chezmoiignore`(관리 제외)와 `.chezmoiremove`(명시적 삭제)는 목적이 다르다.

공식 명세: [chezmoi User Guide](https://www.chezmoi.io/user-guide/) · [Reference](https://www.chezmoi.io/reference/) · [apply](https://www.chezmoi.io/reference/commands/apply/) · [Source 속성](https://www.chezmoi.io/reference/source-state-attributes/) · [External](https://www.chezmoi.io/reference/special-files/chezmoiexternal-format/) · [Scripts](https://www.chezmoi.io/user-guide/use-scripts-to-perform-actions/)

관련 읽을거리: [블로그 — chezmoi 소스 표현과 apply 흐름](../shell/2026-07-08-chezmoi-usage-source-apply.md). 머신별 Git 설정과 Neovim lockfile의 실제 변경 사례를 다룬다.
