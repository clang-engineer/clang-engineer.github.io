---
title: "mise Cheatsheet"
description: "여러 언어 런타임 버전과 작업 환경을 통합 관리한다."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["mise"]
permalink: "/reference/tools/mise/"
render_with_liquid: false
---

여러 언어 런타임(node·ruby·java·python…)의 버전을 **하나의 도구**로 관리하는 Rust 단일 바이너리 (`mise` = 프랑스어 요리 용어 *mise en place*, "제자리에 놓기" → 작업 전 도구를 제자리에 세팅). `asdf`의 후속격이며 rbenv/jenv/pyenv/nvm을 한꺼번에 대체한다. 셸 활성화 방식에서는 PATH를 조정하고, 필요에 따라 shims 방식도 사용할 수 있다.

## 버전 선택과 실행의 관계

```text
프로젝트 / 사용자 설정 (mise.toml 등) [2]
                │ 버전·환경 선택
                ▼
       mise 버전 해석·신뢰 검사
                │
       mise install → 런타임 설치 [1]
                │
        ┌───────┴──────────┐
        ▼                  ▼
   Shell activate       mise exec / run
   (PATH 갱신)          (명령별 환경)
        └─────────┬────────┘
                  ▼
          선택된 런타임 실행

환경 차이·버전 불일치 → which / current / doctor [3]
```
**설정 선택 → 버전 해석 → 설치 → 실행 환경 적용**의 흐름이다. `activate`는 필수 선행 단계가 아니라 셸 통합 경로이며 `mise exec`는 별도로 실행할 수 있다.

`use`는 버전을 **선언하며 필요 시 설치도 수행**한다. `install`은 도구 설치, `activate`는 셸 통합을 담당한다. 버전 선언·설치·활성화는 서로 구분되는 역할이다.

```sh
mise use node@22
mise install
eval "$(mise activate zsh)"
mise current
```

## 1. 런타임 준비 — 선언·설치·활성화

**버전 선언·바이너리 설치·셸에서 선택**은 서로 다른 단계다. 프로젝트 설정과 실제 실행 버전이 다른 경우 이 경계를 확인한다.

### 설치 & 활성화

```sh
brew install mise                       # macOS
eval "$(mise activate zsh)"             # ~/.zshrc 에 추가 (bash면 activate bash)
```

- `activate`는 셸 훅(precmd/chpwd)을 심어, 프롬프트가 뜰 때·디렉토리를 옮길 때 PATH를 재계산한다.
- 대화형 셸에서 `node` 등을 직접 호출하려면 activation 또는 shims가 필요하다. `mise exec`·`mise run`은 activation 없이도 config의 도구와 환경변수를 적용한다.

기존 `nvm`·`rbenv`·`jenv`·`pyenv`에서 옮길 때는 **선언(`config.toml`) → 설치(`mise install`) → 활성화(`mise activate zsh`)** 세 단계를 구분한다. 선언만 추가하고 셸 초기화를 빠뜨리면 대화형 셸의 PATH가 바뀌지 않는다. 반대로 Homebrew가 다른 앱의 의존성으로 보유한 JDK는 셸용 JDK를 mise로 옮겼다는 이유만으로 제거하지 않는다. `brew uses --installed openjdk@21`로 의존 패키지를 먼저 확인한다.

이주 후 정리는 설치 단계와 별도로 진행한다. Brewfile에 모든 수동 설치 항목이 없으면 `brew bundle cleanup`이 mise와 관계없는 패키지까지 제거할 수 있다. 제거 전 `brew uses --installed <formula>`로 의존 관계를 보고 대상 패키지만 명시적으로 처리한다. 예전 버전 매니저 디렉터리 삭제에서 권한 오류가 나면 소유권을 확인하고, 홈 디렉터리 전체를 무조건 관리자 권한으로 지우지 않는다.



### 일상 명령어

| 명령 | 동작 |
|------|------|
| `mise use -g node@22` | 설치 + **글로벌** 기본값 지정 (`~/.config/mise/config.toml`에 기록) |
| `mise use node@22` | 설치 + **현재 디렉토리** 지정 (`./mise.toml` 생성) |
| `mise install` | config에 선언된 모든 런타임 설치 (버전 인자 없음 = 전부) |
| `mise install ruby@3.4.2` | 특정 버전만 설치 |
| `mise ls` | 설치된 버전 + 어느 config가 지정했는지 |
| `mise ls-remote node` | 설치 가능한 원격 버전 목록 |
| `mise current` | 현재 디렉토리에서 활성인 버전들 |
| `mise which node` | 실제로 잡히는 바이너리 경로 (`~/.local/share/mise/installs/...`) |
| `mise exec -- node -v` | activate 없이 mise 환경으로 일회성 실행 |
| `mise x node@20 -- node -v` | 특정 버전으로 임시 실행 (설치 안 돼 있으면 자동 설치) |
| `mise uninstall node@22` | 특정 버전 제거 |
| `mise prune` | 어떤 config도 안 쓰는 버전 정리 |
| `mise upgrade` | 지정 범위(`22`) 내 최신으로 올림 |
| `mise settings ruby.compile=false` | 설정 변경 (예: ruby 소스 컴파일 → 프리컴파일 바이너리) |
| `mise doctor` | 환경 진단 |
| `mise trust` | 현재 디렉토리 config 신뢰 (미신뢰 config는 자동 실행 안 됨) |

## 2. 설정 — 파일·우선순위

설정은 프로젝트와 사용자 범위에서 읽히므로 어떤 파일이 우선하는지 확인한다.

### config.toml — 선언 문법

`~/.config/mise/config.toml`(글로벌) 또는 프로젝트 루트 `mise.toml`.

```toml
[tools]
node = "22"                          # 22.x 범위 지정 (업데이트는 mise upgrade)
ruby = "3.4.2"                       # 정확히 고정
java = ["temurin-21", "temurin-17"]  # 배열이면 첫 항목이 PATH 기본, 나머지는 대기
python = "3.12"

[env]
MY_VAR = "value"                     # direnv처럼 디렉토리 진입 시 환경변수 주입

[tasks.build]                        # 간이 태스크 러너 (make 대체용)
run = "npm run build"
```

- **버전 지정자**: `"22"`(메이저 최신) · `"lts"` · `"latest"` · `"3.4.2"`(고정) · `"prefix:3.4"`.
- java 배포판: `temurin-21`(Eclipse Adoptium, 가장 대중적) · `corretto-21`(Amazon) · `openjdk-21` · `zulu-21`.

### config 우선순위 (가까운 것이 이김)

`mise.local.toml` > `mise.toml` / `.mise.toml` > `~/.config/mise/config.toml`(글로벌).
`.tool-versions`(asdf)는 기본적으로 읽는다. `.nvmrc`·`.ruby-version`·`.python-version` 같은 언어별 파일은 기본적으로 비활성화되어 있으므로 필요한 도구만 글로벌 설정에서 켠다.

```sh
mise settings add idiomatic_version_file_enable_tools node
mise settings add idiomatic_version_file_enable_tools ruby
mise settings add idiomatic_version_file_enable_tools python
```

→ 글로벌은 기본값이다. activation을 설정한 대화형 셸에서는 프로젝트 디렉토리로 이동할 때 해당 config가 적용된다 (`nvm use` 수동 호출 불필요).

## 3. 환경별 예외·진단

### Apple Silicon에서 레거시 x64 Node 설치

Node 14처럼 공식 ARM64 바이너리가 없는 버전은 native ARM64 mise가 소스 빌드를 시도한다. Rosetta에서 쓸 별도 x64 mise를 설치하면 기존 x64 바이너리를 바로 받을 수 있다.

```sh
curl -fsSL https://mise.run \
  | MISE_INSTALL_PATH="$HOME/.local/bin/mise-x64" MISE_INSTALL_ARCH=x64 sh

# 현재 mise.toml/.mise.toml의 Node 버전을 x64로 설치
"$HOME/.local/bin/mise-x64" install

# 셸 PATH 갱신을 기다리지 않고 프로젝트 버전으로 실행
mise exec -- node --version
mise exec -- npm ci
```

ARM64 `mise` 바이너리를 `arch -x86_64 mise ...`로 감싸는 방식은 실행 파일 자체의 아키텍처가 달라 실패한다. 공식 권장 방식은 x64 mise를 별도로 두는 것이다.

### 함정

- **activation은 대화형 셸 통합 수단이지 필수 실행 조건은 아니다.** 스크립트·CI에서는 `mise exec -- <명령>`이나 `mise run <태스크>`를 사용할 수 있다.
- **IDE·GUI 앱은 셸 rc를 안 거친다** → activate가 안 먹는다. 이 경우 shim 방식 필요: `~/.local/share/mise/shims`를 PATH에 넣거나 `mise activate --shims`.
- **ruby 등 일부는 소스 컴파일**이라 설치가 느리다 (수 분). `mise settings ruby.compile=false`로 프리컴파일 바이너리 사용.
- **프로젝트 config는 신뢰가 필요**하다 — 낯선 디렉토리의 `mise.toml`을 자동 실행하지 않는다(보안). `mise trust`로 허용.
- 새 버전 설치 직후 PATH 반영이 안 보이면 셸 재진입 또는 `hash -r`.

## 참고

- [mise 공식 문서](https://mise.jdx.dev/)
- [Activation·shims·exec 비교](https://mise.jdx.dev/dev-tools/shims.html)
- [언어별 버전 파일 활성화 설정](https://mise.jdx.dev/configuration/settings.html#idiomatic_version_file_enable_tools)
- 관련 치트시트: `chezmoi.md` (dotfiles로 config.toml 배치 + `mise install` 부트스트랩)
- Python은 mise보다 `uv`가 낫다는 평이 많다 — 통합할지 언어별 최적을 쓸지는 취사선택.
