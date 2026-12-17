---
title: "Yazi Cheatsheet"
description: "Rust 기반 터미널 파일 매니저의 검색, 키맵, 플러그인."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["yazi"]
permalink: "/reference/tools/yazi/"
render_with_liquid: false
---

> **터미널 파일 매니저** — Rust로 만든 빠르고 모던한 파일 관리자.
> 3패널 탐색, preview, 비동기 파일 작업, multi-tab을 지원한다.

## 작동 모델 — Manager · 선택 · 작업

```text
Yazi Manager
├─ Tab (각 탭의 현재 디렉터리)
│  └─ 3패널: Parent │ Current │ Preview
│                    ├─ Hover: 커서가 가리키는 항목
│                    └─ Selection: 다중 선택 집합
├─ 탐색·발견: 이동 / Find / Filter / Search / Sort
├─ 파일 작업: Yank / Cut → Paste, Rename / Delete / Link
├─ Tasks: 비동기 파일 작업의 진행·실패 확인
└─ Config / Plugin / Flavor: 동작·확장·외형
```

**Hover는 현재 커서 위치, Selection은 명시적으로 선택한 항목 집합**이다. 파일 작업은 선택 집합이 있으면 이를 대상으로 하고, 없으면 현재 항목을 대상으로 한다. `y`·`x`는 복사·이동 대상을 준비하고 `p`가 목적지 디렉터리에 적용한다.

## 경계

왼쪽은 부모 디렉터리, 가운데는 현재 디렉터리의 항목, 오른쪽은 미리보기다. Yazi를 종료한 뒤 **부모 셸의 작업 디렉터리까지 바꾸려면** 공식 `y` shell wrapper가 필요하다.

부모 패널로 주변 구조를 유지하면서 가운데 목록과 오른쪽 미리보기를 함께 보는 것이 Yazi의 강점이다. 정확한 경로를 알고 있다면 `cd`·`zoxide`, 목록에서 항목을 고르는 일은 `fzf`, 편집할 파일을 고르는 일은 에디터 picker가 적합하다. Yazi는 둘러보면서 판단하고 여러 파일을 관리하는 구간을 맡는다.

```text
부모 셸에서 y 실행
 → wrapper가 임시 cwd-file 생성
 → yazi --cwd-file=... 실행
 → q 종료 시 Yazi가 마지막 위치 기록
 → 부모 셸 wrapper가 읽어 cd 실행
```

자식 프로세스인 Yazi는 부모 셸의 현재 디렉터리를 직접 바꿀 수 없다. `Q`는 위치를 전달하지 않고 종료한다. [공식 셸 래퍼](https://yazi-rs.github.io/docs/quick-start/#shell-wrapper)를 참고한다.

## 1. 탐색·선택 — 패널 · 탭 · 정렬

키는 **현재 항목 또는 선택 집합**에 작용한다. 탐색으로 대상을 고른 뒤 선택·파일 작업으로 이어지고, 작업 결과는 디렉터리 목록과 미리보기에 반영된다. 다중 선택 상태에서는 현재 항목 하나가 아니라 선택 집합이 작업 대상이 될 수 있다.

### 기본 키

| 키 | 기능 |
|----|------|
| `j` / `k` | 아래 / 위 이동 |
| `h` / `l` | 상위 폴더 / 폴더 진입 |
| `Enter` 또는 `o` | 파일 열기 |
| `Space` | 파일 선택·해제 |
| `v` | 비주얼 선택 모드 |
| `V` | 비주얼 선택 해제 모드 (선택된 항목의 범위 해제) |
| `a` | 파일·폴더 생성 (`폴더명/`이면 폴더) |
| `r` | 이름 변경 |
| `.` | 숨김 파일 표시·숨김 |
| `q` | 종료 (`y` shell wrapper로 실행한 경우 현재 폴더를 셸에 반영) |
| `Q` | cwd-file을 출력하지 않고 종료 |

### 탭·정렬

| 키 | 기능 |
|---|---|
| `tt` / `Ctrl+C` | 현재 디렉터리에서 탭 생성 / 현재 탭 닫기 |
| `1..9` / `[`·`]` | 탭 번호로 전환 / 이전·다음 탭 |
| `{` / `}` | 이전·다음 탭과 순서 교환 |
| `,m` / `,a` / `,s` | 수정 시각 / 이름 / 크기 기준 정렬 |
| `,M` / `,A` / `,S` | 해당 기준 역순 정렬 |

`t`·`g`·`c`·`,`처럼 **연속 키의 첫 키만 누르면** 다음 키와 설명이 팝업으로 나온다.
Yazi 내장 키 힌트는 LazyVim의 which-key와 비슷하지만 별도 `<leader>` 설정 없이 다음 키를 기다린다.
`Esc`로 취소한다. 전체 키 목록은 `~` 또는 `F1`로 연다. 각 탭은 별도의 탐색 위치를 갖는다.

## 2. 파일 작업 — 복사·이동·삭제

| 키 | 기능 |
|----|------|
| `y` | 복사 대상으로 지정 (yank) |
| `x` | 잘라내기 대상으로 지정 |
| `p` | 붙여넣기 |
| `P` | 대상이 있으면 덮어쓰며 붙여넣기 |
| `Y` / `X` | 복사·잘라내기 상태 취소 |
| `d` | 휴지통으로 이동 |
| `D` | 영구 삭제 |
| `-` / `_` | Yank한 항목의 절대 / 상대 경로 심볼릭 링크 생성 |

> **기억 패턴:** `y → p`는 복사, `x → p`는 이동이다. `y`·`x`는 작업 대상을 보관하는 단계이고 `p`가 대상 디렉터리에 적용한다.

**조합 예시:** 파일에 커서 → `Space`로 여러 항목 선택 → `y` → `h`로 부모 디렉터리 이동 → `p`로 복사. 선택 집합과 현재 디렉터리가 서로 다른 역할을 한다.

## 3. 발견·이동 — 검색과 경로

| 키 | 기능 |
|----|------|
| `/` | 현재 폴더의 파일명을 찾고 일치 항목으로 커서 이동 (목록은 유지) |
| `n` / `N` | `/`로 찾은 다음 / 이전 항목으로 이동 |
| `f` | 현재 폴더의 파일명으로 목록을 필터링 (불일치 항목은 숨김) |
| `s` | `fd`로 하위 폴더까지 파일명을 검색해 결과 목록 표시 |
| `S` | `ripgrep`으로 하위 폴더까지 파일 내용을 검색해 결과 목록 표시 |
| `z` | `fzf`로 파일·폴더 검색 후 이동 |
| `Z` | `zoxide`로 방문 이력 기반 폴더 이동 |
| `gg` / `G` | 맨 위 / 맨 아래 |
| `gt` | 휴지통 열기 |

기본 키와 명령 옵션은 [Yazi 키맵 문서](https://yazi-rs.github.io/docs/configuration/keymap#mgr.find) 참고.

### 경로 복사

| 키 | 기능 |
|----|------|
| `cc` | 전체 파일 경로 복사 |
| `cd` | 현재 디렉터리 경로 복사 |
| `cf` | 파일명 복사 |
| `cn` | 확장자를 제외한 파일명 복사 |

## 4. 작업 상태·설정·확장

`w`는 비동기 작업의 진행·실패를 확인하는 **Task Manager**를 연다. 설정은 파일 관리 동작을 바꾸고 Plugin·Flavor는 기능과 외형을 확장한다.

### 설정과 확장

기본 설정 전체를 복사하지 않아도 된다. 아래 파일에 바꿀 항목만 작성하면 Yazi 기본값 위에 병합된다.

| 파일 | 역할 |
|---|---|
| `~/.config/yazi/yazi.toml` | 파일 관리, 정렬, opener, previewer 등 일반 동작 |
| `~/.config/yazi/keymap.toml` | 키맵 추가·변경 |
| `~/.config/yazi/theme.toml` | 색상과 Flavor 선택 |
| `~/.config/yazi/init.lua` | Lua 플러그인 초기화 |
| `~/.config/yazi/package.toml` | `ya pkg`가 관리하는 패키지 버전 잠금 |

```toml
# ~/.config/yazi/yazi.toml
[mgr]
show_hidden = true
```

기본 키맵을 유지하면서 사용자 키를 추가하려면 `prepend_keymap` 또는 `append_keymap`을 사용한다.

### 플러그인과 Flavor

`ya pkg add <owner/repo:name>`으로 패키지를 추가하고, `ya pkg list` / `ya pkg upgrade` / `ya pkg install`로 조회·업데이트·복원한다. Plugin은 기능, Flavor는 외형을 확장한다. 상세 설치·의존성·버전은 [Yazi 공식 문서](https://yazi-rs.github.io/docs/plugins/overview)를 참고한다.

### 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| Plugin | [Yazi Plugins](https://yazi-rs.github.io/docs/plugins/overview) | Lua 기반 기능 확장 |
| Plugin Manager | [`ya pkg`](https://yazi-rs.github.io/docs/cli#pm) | 확장 패키지 설치·업데이트 |
| Theme | [Flavors](https://yazi-rs.github.io/docs/flavors/overview) | 색상·외형 구성 |
| Awesome | [awesome-yazi](https://github.com/AnirudhG07/awesome-yazi) | 커뮤니티 프로젝트 큐레이션 |
| Integration | [yazi.nvim](https://github.com/mikavilpas/yazi.nvim) | Neovim 연동 |

대표적인 발견 경로만 기록한다. 전체 플러그인 목록이나 개인 설치 설정은 복제하지 않는다. [확장 생태계 탐색 지도](../reference/tools/2026-12-18-tool-ecosystem-reference.md) 참고.

### 기타

| 키 | 기능 |
|----|------|
| `Tab` | 파일 상세 정보 |
| `O` | 연결 프로그램을 선택해서 열기 |
| `;` | 터미널 화면을 넘기지 않고 셸 명령 실행 (비대화형 작업용) |
| `:` (`Shift+;`) | Yazi를 잠시 숨기고 같은 터미널에서 대화형 명령 실행 (`--block`), 종료 시 복귀 |
| `F1` 또는 `~` | 전체 키 도움말 |

### 현재 폴더에서 OMP 실행 후 탐색으로 복귀

1. Yazi에서 원하는 폴더 **안으로 들어간다**. 폴더에 커서만 올려놓는 것은 다르다.
2. **`:` → `omp` 입력 → `Enter`**.
3. 현재 폴더를 작업 경로로 OMP가 실행된다. 새 창이 아니라 **같은 터미널의 화면과 키보드**를 사용한다.
4. OMP를 종료하면 원래 Yazi 탐색 화면으로 돌아온다.

`omp`, `nvim` 같은 대화형 프로그램은 `;`가 아니라 `:`로 실행한다. 이 기능은 Yazi를 종료하거나 부모 셸의 경로를 바꾸는 기능이 아니다. [공식 shell 명령 문서](https://yazi-rs.github.io/docs/configuration/keymap/#mgr.shell).

## 5. 미리보기 · 외부 도구

| 대상 | 방식 | 확인할 도구 |
|---|---|---|
| 텍스트·코드 | 기본 텍스트 미리보기·구문 강조 | 기본 기능 |
| PNG·JPEG 등 이미지 | 터미널 이미지 프로토콜 | 터미널 지원 확인 |
| SVG | 래스터화 후 이미지 표시 | `resvg` |
| PDF | 페이지 이미지 생성 | `pdftoppm` (Poppler) |
| 동영상 | 썸네일 추출 | `ffmpeg` |
| 압축 파일 | 내부 목록 | `7z` 등 |

`J` / `K`: 미리보기 스크롤. `Tab`: 파일 정보. Ghostty + tmux에서는 이미지 프로토콜 전달이 제대로 되는지 확인한다.

```fish
for cmd in fd rg fzf zoxide resvg pdftoppm ffmpeg 7z
    command -v $cmd
end
ya env
```

## 6. 활용 패턴

| 목적 | 순서 |
|---|---|
| 다중 파일 복사 | `Space` 또는 `v` 선택 → `y` → 목적지 이동 → `p` |
| 다중 파일 이동 | 선택 → `x` → 목적지 이동 → `p` |
| 일괄 이름 변경 | 여러 파일 선택 → `r` → `$EDITOR`에서 수정·저장 |
| 이름으로 파일 찾기 | `s` → 검색어 (`fd`) |
| 내용으로 파일 찾기 | `S` → 검색어 (`rg`) |
| 퍼지 검색 후 이동 | `z` → fzf 결과 선택 |
| 익숙한 폴더로 이동 | `Z` → zoxide 기록 선택 |
| 작업 확인 | `w` → 작업 관리자 |
| 탭 간 이동 | `tt` → 새 탭, `1..9` → 전환 |

**탭으로 복사:** 1번 탭에서 원본 폴더를 열고 `tt`로 2번 탭 생성 → 목적지 폴더로 이동. 이후 `1` → 파일 선택 → `y` → `2` → `p`로 경로 탐색 없이 복사한다.

검색 결과는 일반 폴더와 구별되는 가상 목록일 수 있다. 복사·이동 전 원본 경로와 대상 경로를 확인한다.

## 7. 확장 아키텍처 · 실전 설정

```text
Yazi
├─ Manager: 탐색·선택·탭
├─ Tasks: 비동기 파일 작업
├─ Previewer / Opener: 보기 / 외부 프로그램 실행
├─ VFS: 로컬·원격 저장소 접근
├─ DDS: 인스턴스·플러그인 간 이벤트
└─ Lua Plugins / Flavors: 동작 / 외형 확장
```

VFS는 SFTP 같은 원격 저장소를 탐색하는 추상화이며 제공자별로 작업 지원 범위가 다르다. DDS는 인스턴스 및 플러그인 간 이벤트 전달 기반이다. `yazi --chooser-file=...`로 선택 경로를 외부 도구에 전달할 수 있다.

| 확장 단계 | 책임 |
|---|---|
| Fetcher | 여러 파일의 메타데이터 수집 |
| Spotter | 선택한 파일의 상세 메타데이터 표시 |
| Preloader | 파일 내용 사전 준비 |
| Previewer | 미리보기 렌더링 |
| Opener | 외부 프로그램에서 파일 열기 |

Mount Manager 등은 OS·터미널 지원에 따라 다르다. macOS의 마운트 외장 볼륨은 보통 `/Volumes`에서 탐색한다. 작업이 취소되어도 부분 복사 파일이 남을 수 있으므로 목적지를 확인한다.

```toml
# ~/.config/yazi/yazi.toml
[mgr]
ratio = [1, 3, 5] # Preview 영역을 넓힌 예시
```

```fish
ya pkg add yazi-rs/plugins:git
ya pkg add yazi-rs/plugins:toggle-pane
ya pkg list
```

플러그인 설치 후 초기화 코드·키맵은 **각 플러그인의 README를 확인**한다. Git 변경 상태는 `git.yazi`, 실제 stage/commit/rebase는 Lazygit에 맡기는 식으로 역할을 분리하면 된다.

### 플러그인 사용 예시 — 탐색·작업·미리보기

아래 키는 **Yazi 기본값이 아닌 사용자 설정 예시**다. `c m`처럼 띄어 쓴 키는 순서대로 누른다. 설치만으로 키맵·미리보기 연결이 생기지는 않는다. 실제 설치 목록·버전·초기화·키맵은 [dotfiles의 Yazi 설정](https://github.com/clang-engineer/dotfiles/tree/main/chezmoi/dot_config/yazi)을 원본으로 관리한다.

| 플러그인 | 키 / 실행 시점 | 대상과 결과 |
|---|---|---|
| [git](https://github.com/yazi-rs/plugins/tree/main/git.yazi) | 자동 — 디렉터리 목록 갱신 | Git 변경 상태 표시. stage·commit을 수행하는 도구는 아님 |
| [chmod](https://github.com/yazi-rs/plugins/tree/main/chmod.yazi) | `c m` | 선택 파일의 권한 변경. Unix 전용 |
| [bookmarks](https://github.com/dedukun/bookmarks.yazi) | `m` 저장 · `` ` `` 이동 · `b d` 삭제 · `b D` 전체 삭제 | 현재 항목을 문자 키에 등록하고 다시 찾아감. `persist = "all"` 설정이면 종료 후에도 모든 북마크 유지 |
| [ouch](https://github.com/ndtoan96/ouch.yazi) | `C` 압축 / 압축 파일 hover 시 자동 미리보기 | 선택 항목을 압축하거나 압축 내부 목록 표시. 출력 파일 확장자로 압축 형식 결정 |
| [duckdb](https://github.com/wylie102/duckdb.yazi) | 데이터 파일 hover / `g H` 왼쪽 · `g L` 오른쪽 열 이동 | 이 설정에서는 CSV·TSV·JSON·Parquet·XLSX와 `.duckdb` 미리보기 |
| [piper](https://github.com/yazi-rs/plugins/tree/main/piper.yazi) | `.md` hover 시 자동 | `glow` 출력으로 Markdown 렌더링. Piper는 외부 명령 출력을 미리보기로 연결 |
| [toggle-pane](https://github.com/yazi-rs/plugins/tree/main/toggle-pane.yazi) | `T` | `max-preview`: 미리보기 최대화 ↔ 원래 패널 비율 복원 |
| [full-border](https://github.com/yazi-rs/plugins/tree/main/full-border.yazi) | 자동 — 시작 시 적용 | 패널에 둥근 테두리를 추가. `init.lua`의 `setup()`으로 활성화 |
| [smart-enter](https://github.com/yazi-rs/plugins/tree/main/smart-enter.yazi) | `l` | 현재 항목이 폴더면 진입, 파일이면 열기. 기본 설정에서는 다중 선택이 있어도 hover 항목만 열기 |
| [smart-paste](https://github.com/yazi-rs/plugins/tree/main/smart-paste.yazi) | `p` — 기본 붙여넣기 키 대체 | 커서가 폴더 위면 그 안에, 파일 위거나 목록이 비었으면 현재 디렉터리에 붙여넣기. `P`는 기본 덮어쓰기 붙여넣기 유지 |
| [mime-ext](https://github.com/yazi-rs/plugins/tree/main/mime-ext.yazi) | 자동 — MIME 판별 | 이름·확장자 기반으로 판별. 이 설정은 알 수 없는 로컬 이름·확장자만 `file(1)`로 재판별하며, 알려진 확장자가 실제 내용과 다르면 오판 가능 |

**북마크 사용:** 등록할 항목에 커서를 두고 `m` → 문자 키(예: `a`)로 저장한다. 다른 폴더에서 `` ` `` → `a`로 이동한 뒤 `H`로 이전 폴더에 돌아가고, `L`로 다시 앞으로 간다. `H`/`L`은 **디렉터리 방문 기록**이라 같은 폴더의 파일 위치만 바뀐 경우 커서 위치까지 복원하지 않는다. `Esc`는 선택·검색 해제용으로 유지하며, 복귀 키로 덮어쓰지 않는다. 기본 `file_pick_mode = "hover"`는 현재 디렉터리 자체가 아니라 커서가 가리키는 항목을 저장한다.

**넓은 데이터 확인:** 데이터 파일에 커서 → 미리보기 최대화 → 열 이동. DuckDB의 세로 이동은 `J` / `K`이고, 파일 맨 위에서 `K`를 누르면 표준/요약 보기 전환도 가능하다. `.xlsx`는 잠근 플러그인 버전에서 DuckDB `spatial` 확장을 사용하므로 확장 설치·로드가 가능한 환경이 필요하다.

**압축과 해제의 경계:** 압축 시 출력 이름을 `bundle.zip` 또는 `bundle.tar.gz`처럼 지정한다. Ouch 플러그인은 압축·미리보기를 제공하며, 압축 해제는 Yazi 기본 기능 또는 별도로 설정한 opener가 담당한다.

#### 의존성·호환성 확인

```fish
for cmd in git chmod ouch duckdb glow
    command -v $cmd
end
ya pkg list
```

`git`·`bookmarks`·`duckdb`·`mime-ext`는 이 설정의 `init.lua`에서 초기화한다. `mime-ext.local`의 `fallback_file1 = true`로 알 수 없는 로컬 파일의 기존 판별을 유지한다. 자동 미리보기는 `yazi.toml`의 previewer 연결이 필요하고, Git 상태는 fetcher 연결도 필요하다. 데이터 preloader는 CSV·TSV·JSON·Parquet·XLSX에 연결되어 있다. Markdown 미리보기가 비면 `glow`, 압축 목록이 비면 `ouch`, 데이터 미리보기가 실패하면 DuckDB CLI와 확장을 먼저 확인한다.

안정 버전 Yazi 26.9.1에서는 `mime-ext`의 자동 등록 helper 대신 `yazi.toml`의 fetcher 규칙으로 디렉터리·로컬·원격 MIME 공급자를 연결한다. 디렉터리는 기본 `mime.dir` 처리를 유지한다.

**잠금 버전 호환성:** 이 dotfiles는 북마크 이동의 이벤트 API와 DuckDB 가로 스크롤 재렌더링에 로컬 패치를 적용한다. [설치 스크립트](https://github.com/clang-engineer/dotfiles/blob/main/chezmoi/run_onchange_after_06-install-yazi-plugins.sh.tmpl)가 잠금 패키지를 설치하고 두 패치를 적용하므로, 이 구성을 재현할 때 `ya pkg install`만 실행하는 것과는 다르다. 상세 패치는 [bookmarks](https://github.com/clang-engineer/dotfiles/blob/main/packages/yazi-bookmarks-emit.patch) / [duckdb](https://github.com/clang-engineer/dotfiles/blob/main/packages/yazi-duckdb-scroll.patch)를 참고한다.

> 주의: 키맵은 버전·사용자 설정에 따라 다를 수 있다. Yazi 안에서 `F1`로 실제 할당을 확인한다. `d`는 휴지통 이동, `D`는 영구 삭제이므로 혼동하지 않는다.

## 더 보기

- `yazi --help`, `man yazi`
- 공식: https://yazi-rs.github.io
- Quick Start: https://yazi-rs.github.io/docs/quick-start
- 설정: https://yazi-rs.github.io/docs/configuration/overview
- 플러그인: https://yazi-rs.github.io/docs/plugins/overview
- `ya pkg`: https://yazi-rs.github.io/docs/cli#pm
- Flavor: https://yazi-rs.github.io/docs/flavors/overview
