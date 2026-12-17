---
title: "Tinty — Scheme 선택·도구별 테마 적용 지도"
description: "Base16·Base24·Tinted8 Scheme 공급·탐색·생성·도구별 적용과 Hook 연동"
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["tinty"]
permalink: "/reference/tools/tinty/"
render_with_liquid: false
---

> **Tinty**는 Tinted Theming의 Base16·Base24·Tinted8 색상 Scheme을 기반으로 여러 도구의 테마를 동기화·선택·적용하는 CLI 관리자다. Scheme(색상 데이터), Template(도구별 매핑), Builder(생성), Tinty(관리·적용), Application(렌더링)은 역할이 다르다. CLI 전체 옵션은 [공식 문서](https://github.com/tinted-theming/tinty#cli)를 참고한다.

## 전체 작동 모델 — 공급 → 탐색 → 적용

```text
[Scheme 저장소]             [도구별 테마/Template 저장소]
 Base16·Base24·Tinted8         Ghostty·Vim·tmux 등
          │                              │
          └──────── tinty sync ──────────┘
                         │
                         ▼
                  로컬 테마 데이터
                   ├─ Schemes
                   └─ [[items]] 테마 파일
                         │
              list / info / gallery (탐색)
                         │
                 apply <scheme-id>
                         │
                  도구별 파일 선택
                         │
              파일 배치 / [[items]] hook
                         │
                    전역 hooks
                         ▼
             Application 설정 반영
                    · 화면 렌더링

[별도 생성 경로]
Scheme + Template ── tinty build ──> 도구별 테마 파일
이미지 ── generate-scheme ────────> 사용자 정의 Scheme

[상태/복원] current · init · cycle
[환경/연동] config · generate-completion
```

**화살표는 대표 데이터 흐름**이다. `sync`는 원격 공급처를 동기화하고, `build`는 Template에서 설정 파일을 생성하며, `apply`는 선택한 Scheme에 해당하는 테마 파일을 각 Item에 공급하고 Hook을 실행한다. **Tinty가 모든 프로그램의 설정을 자동으로 활성화하는 것은 아니다.** 실제 적용과 재로드는 해당 도구 또는 Hook의 책임이다. `apply` 중 필요한 저장소가 없으면 Tinty가 가져올 수도 있다.

## 1. 공급·구성 — Scheme / Item / Template

| 구성 요소 | 무엇을 정의하는가 | Tinty에서의 연결 |
|---|---|---|
| Scheme | `base00` 등 공통 색상값과 메타데이터 | `base16-nord` 같은 Scheme ID |
| Template | 공통 색상을 Ghostty·Vim 등의 설정 문법에 매핑 | Builder 입력 |
| Builder | Scheme + Template에서 배포용 테마 파일 생성 | `tinty build` |
| Item | 도구별 테마 파일 저장소·위치·적용 동작 | `config.toml`의 `[[items]]` |
| Hook | 선택된 테마를 앱 설정에 반영·재로드 | Item의 `hook` 또는 전역 `hooks` |

`config.toml`에서 Scheme 공급처는 `[schemes]`, 적용 대상은 `[[items]]`로 구성한다. 기본 Scheme 저장소를 유지하면서 도구별 Item을 추가할 수 있다.

```toml
default-scheme = "base16-nord"

[[items]]
name = "tinted-shell"
path = "https://github.com/tinted-theming/tinted-shell"
themes-dir = "scripts"
supported-systems = ["base16", "base24"]
hook = "cp \"$TINTY_THEME_FILE_PATH\" /tmp/tinty-selected-theme"
```

이 예시는 **테마 파일을 임시 경로에 복사하는 Hook의 구조**를 보여 준다. 실제 셸에서 색상을 활성화하려면 선택한 Item의 공식 예제에 맞춰 별도 적용 명령을 구성한다. `path`는 Git URL 또는 로컬 디렉터리, `themes-dir`은 배포된 테마 파일의 하위 경로다. `supported-systems`는 호환 색상 체계(기본 `base16`)를 명시한다.

| 조정 대상 | 키 | 의미 |
|---|---|---|
| Scheme 공급처 | `[schemes].path`, `revision` | 내장 Scheme 저장소 대신 다른 공급처 또는 개정판 사용 |
| Item 공급처 | `path`, `revision`, `themes-dir` | 도구별 테마 저장소·버전·파일 위치 |
| 출력 파일 | `theme-file-extension`, `write-to-file` | 파일명 패턴 또는 설정 파일 직접 쓰기 |
| 적용 실행 | `shell`, `hook`, `hooks` | Hook 실행 셸·Item별/전역 명령 |
| 갱신 보존 | `allow-dirty-update` | 수정된 로컬 Git 복제본의 갱신 정책 |

`write-to-file`을 마커 없이 사용하면 파일 전체를 덮어쓸 수 있으므로 실제 설정에는 구간 마커를 지정하거나 별도 파일을 쓰는 편이 안전하다. Hook은 실행 가능한 셸 명령이며 실패·재로드 정책을 앱별로 확인해야 한다.

## 2. 공급과 탐색 — sync / list / info / gallery

| 목적 | 명령 | 영향 |
|---|---|---|
| 초기 설치·공급처 동기화 | `tinty sync` | Scheme·설정된 Item의 원격 데이터 설치·갱신 |
| Scheme 목록 | `tinty list` | 사용 가능한 테마 조회 |
| 기계 판독 목록 | `tinty list --json` | 선택·필터링 가능한 JSON 출력 |
| 색상 상세 | `tinty info base16-nord` | 선택 Scheme 정보 조회 |
| 미리보기 | `tinty gallery` | 브라우저 갤러리 |
| 정적 갤러리 생성 | `tinty gallery --dump ./public --no-open` | 웹 배포용 파일 생성 |
| 사용자 정의 Scheme 탐색 | `tinty list --custom-schemes` | 저장된 커스텀 Scheme 목록 |

```sh
tinty sync                       # 설치 직후 또는 config.toml 공급처 수정 후
tinty list                       # Scheme ID 탐색
tinty info base16-nord           # 색상/메타데이터 확인
tinty gallery                    # 시각적으로 탐색
```

`sync`는 **생성기가 아니라 공급·동기화 명령**이다. `install`·`update`도 남아 있지만 공식 문서에서는 `sync`를 권장한다.

## 3. 적용과 상태 — apply / current / init / cycle

| 목적 | 명령 | 바뀌는 상태 |
|---|---|---|
| 직접 선택 | `tinty apply base16-nord` | 현재 Scheme 및 Item별 테마 적용 |
| 현재 ID 확인 | `tinty current` | 조회만 수행 |
| 특정 속성 확인 | `tinty current variant` | 현재 Scheme의 light/dark 속성 조회 |
| 시작 시 재적용 | `tinty init` | 마지막 테마 또는 `default-scheme` 재적용 |
| Ring 순환 | `tinty cycle --ring dark` | 지정한 순환 목록에서 다음 테마 적용 |

**`apply`는 Scheme ID를 입력으로 받는다.** `base16-...`, `base24-...`처럼 색상 체계와 Scheme 이름을 결합해 구분한다. `current`는 설정 파일 내용을 검사하는 명령이 아니라 Tinty가 관리하는 현재 선택 상태를 조회한다.

```toml
default-cycle-ring = "dark"

[[rings]]
name = "dark"
schemes = ["base16-gruvbox-dark", "base16-nord"]
```

Ring은 자동 시간대 전환 기능이 아니라 **명시적으로 정의한 Scheme 순환 목록**이다. `init`도 프로그램 시작을 자동 감지하는 데몬이 아니므로 필요한 셸 초기화 경로에서 호출한다.

## 4. 생성 — build / generate-scheme

```text
Scheme YAML ─────┐
                 ├─ tinted-builder-rust ──> 배포용 설정 파일
Tool Template ───┘           (tinty build)

Image ── 색상 추출 ──> 사용자 정의 Scheme YAML
                       (tinty generate-scheme)
```

| 목적 | 명령 |
|---|---|
| 등록된 Item 템플릿 빌드 | `tinty build` |
| 특정 템플릿만 빌드 | `tinty build path/to/template` |
| 이미지로 Base16 Scheme 생성·저장 | `tinty generate-scheme --system=base16 --save image.png` |

**Template은 도구 자체의 인터페이스가 아니라, 공통 Scheme과 도구별 색상 설정 문법 사이의 선언적 매핑 규칙**이다. Builder는 이를 치환해 파일을 만든다. 일반적인 `sync → apply` 흐름에서는 이미 생성된 결과물을 쓰므로 매번 `build`할 필요가 없다.

## 5. Hook·로컬 연동 — 파일과 실행의 경계

```text
Tinty가 선택한 Item 테마 파일
          │ TINTY_THEME_FILE_PATH
          ▼
       Item Hook ──> 설정 파일 복사·대체·재로드
          │
       전역 Hooks ──> 선택 후 공통 작업
          ▼
        Application ──> 실제 색상 표현
```

| Hook 환경변수 (Tinty 0.29+) | 의미 |
|---|---|
| `TINTY_THEME_FILE_PATH` | 현재 Item용 테마 파일 위치 |
| `TINTY_THEME_OPERATION` | `apply` 또는 `init` 같은 실행 작업 |
| `TINTY_SCHEME_ID` | 전체 Scheme ID |
| `TINTY_SCHEME_SYSTEM`, `TINTY_SCHEME_SLUG` | 색상 체계 / Scheme 이름 |
| `TINTY_SCHEME_VARIANT` | light / dark |
| `TINTY_SCHEME_PALETTE_BASE*_...` | 선택한 Scheme의 색상 채널 값 |

예를 들어 Item Hook에서 `"$TINTY_THEME_FILE_PATH"`를 앱이 읽는 경로로 복사하고 재로드 명령을 호출할 수 있다. 색상을 **ANSI 팔레트로 참조하는 앱**은 터미널 테마의 영향을 받을 수 있지만, **RGB 색상을 직접 지정하는 앱**은 별도 설정이 필요할 수 있다. 개인 설정과 도구별 재로드 방법은 dotfiles에서 관리한다.

## 6. 공통 CLI 문법·환경

```text
tinty [--config <FILE>] [--data-dir <DIR>] <subcommand> [arguments]
├─ sync                          공급
├─ list / info / gallery         탐색
├─ apply <scheme-id> / cycle     선택·적용
├─ init / current                복원·상태
├─ build / generate-scheme       생성
├─ config                        현재 설정/경로
└─ generate-completion <shell>   셸 연동
```

| 명령·옵션 | 목적 |
|---|---|
| `tinty config` | 현재 설정 표시 |
| `tinty config --config-path` | 실제 config.toml 위치 |
| `tinty config --data-dir-path` | 관리 데이터 디렉터리 |
| `tinty --config ./config.toml list` | 별도 설정을 선택해 실행 |
| `tinty generate-completion fish` | fish 셸 완성 스크립트 생성 |
| `tinty <subcommand> --help` | 해당 명령의 세부 옵션 |

기본 설정 경로는 `$XDG_CONFIG_HOME/tinted-theming/tinty/config.toml`(미설정 시 `~/.config/...`)이고, 데이터는 `$XDG_DATA_HOME/tinted-theming/tinty`(미설정 시 `~/.local/share/...`)에 저장된다.

fish에서 이미 fzf를 설치했다면 `tinty list | fzf`를 통해 Scheme을 고른 다음 `tinty apply`에 전달할 수 있다. 실제 키 바인딩·미리보기·순위 연동은 개인 dotfiles의 책임이다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 표준·Scheme | [Tinted Theming](https://github.com/tinted-theming/home) · [Schemes](https://github.com/tinted-theming/schemes) | Base16·Base24·Tinted8과 공통 색상 데이터 |
| 생성기 | [tinted-builder-rust](https://github.com/tinted-theming/tinted-builder-rust) | Scheme + Template 기반 배포 파일 생성 |
| Manager | [Tinty](https://github.com/tinted-theming/tinty) | 공급·선택·상태·적용·Hook 관리 |
| Integration | [tinted-shell](https://github.com/tinted-theming/tinted-shell) | 셸 색상 테마 배포·연동 |
| Discovery | [Tinted Gallery](https://tinted-theming.github.io/tinted-gallery/) | Scheme 시각적 비교 |

## 더 알아보기

- [Tinty 공식 README](https://github.com/tinted-theming/tinty) · [고급 사용법](https://github.com/tinted-theming/tinty/blob/main/USAGE.md) — 최신 옵션·Hook·설정 문법
- [Tinted Theming](https://github.com/tinted-theming/home) — Base16/24 모델과 Template 명세
- [테마 로드맵](https://clang-engineer.github.io/posts/theme/2026-11-28-00-theme-roadmap/) — 색상 체계·템플릿·적용 구조 심화
- [Ghostty 치트시트](2026-12-18-ghostty-reference.md) · [fzf 치트시트](2026-12-18-fzf-reference.md) · [chezmoi 치트시트](2026-12-18-chezmoi-reference.md) — 소비 앱과 설정 관리의 역할 구분
