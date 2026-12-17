---
title       : "Yazi 플러그인 개발 — 확장 인터페이스와 Lua 실행 모델"
description : "Yazi의 플러그인 역할, 동기·비동기 컨텍스트, Lua API와 최소 구현 예제를 정리한다."
date        : 2026-12-06 11:00:00 +0900
categories  : [shell, "검색·파일 처리"]
tags        : [yazi, lua, plugin, architecture, extension-development]
pin         : false
hidden      : false
---

[Yazi의 파일 관리 구조](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/yazi.md)에서 이어지는 개발 관점의 문서다. Yazi의 확장은 파일 유형에 따른 처리 규칙과 사용자 명령을 Lua 코드에 연결하는 방식이다.

## 확장 구조

```text
Yazi Core (Rust)
  ├─ keymap.toml ── 사용자 명령 ── entry()
  ├─ yazi.toml
  │    ├─ fetcher   ── 여러 파일의 메타데이터
  │    ├─ spotter   ── 단일 파일의 메타데이터
  │    ├─ preloader ── 내용 사전 처리
  │    ├─ previewer ── peek() / seek()
  │    └─ opener    ── 외부 프로그램 실행 (Lua 불필요)
  └─ init.lua ── 플러그인 초기화
```

각 확장 지점은 독립적이며 반드시 순서대로 실행되는 것은 아니다. 예를 들어 Git 상태는 fetcher, 데이터 테이블 표시는 previewer, 썸네일 캐싱은 preloader에 적합하다.

## 플러그인 구성

```text
~/.config/yazi/
├── init.lua
├── keymap.toml
├── yazi.toml
├── package.toml
└── plugins/
    └── log-path.yazi/
        ├── main.lua
        ├── README.md
        └── LICENSE
```

package.toml은 외부 패키지 의존성을 관리한다. 직접 만든 로컬 플러그인은 plugins 아래에 배치하면 된다.

## 최소 기능 플러그인

현재 커서가 가리키는 파일 경로를 로그에 기록한다. main.lua:

```lua
--- @sync entry

local M = {}

function M:entry(job)
    local file = cx.active.current.hovered
    if not file then return end
    ya.dbg(tostring(file.url))
end

return M
```

keymap.toml:

```toml
[[mgr.prepend_keymap]]
on = ["g", "P"]
run = "plugin log-path"
desc = "Log hovered file path"
```

기존 키맵과 충돌하지 않는지 확인한 뒤 사용한다. YAZI_LOG=debug yazi로 실행하고 ~/.local/state/yazi/yazi.log를 확인한다(XDG 설정에 따라 경로가 달라질 수 있다).

## 동기·비동기 실행 모델

```text
Sync context (UI / 공유 상태)
     │
     │ ya.sync()로 필요한 데이터만 추출
     ▼
Async context (격리된 작업)
     └─ 파일 읽기 / 외부 명령 / 결과 처리
```

기본적으로 플러그인은 비동기로 실행된다. UI 상태를 읽는 짧은 작업은 동기 컨텍스트에서 처리하고, 무거운 작업은 비동기로 분리한다.

```lua
local get_path = ya.sync(function()
    local file = cx.active.current.hovered
    return file and tostring(file.url)
end)

return {
    entry = function()
        local path = get_path()
        if not path then return end
        ya.dbg(path)
        -- 비동기 작업을 이곳에 연결한다.
    end,
}
```

ya.sync 선언은 파일 최상위에 둔다. Url 같은 Rust userdata는 스레드 간 전달 시 소유권 이동에 주의한다.

## Previewer와 Preloader

Previewer의 peek(job)은 현재 파일과 표시 위치에 맞춰 내용을 그린다. seek(job)은 스크롤 위치를 조정해 다시 표시하도록 한다. Preloader의 preload(job)은 미리 처리할 작업을 담당하며 완료 여부와 선택적 오류를 반환한다.

```toml
[[plugin.prepend_previewers]]
url = "*.parquet"
run = "duckdb"

[[plugin.prepend_preloaders]]
url = "*.parquet"
run = "duckdb"
```

위 규칙은 설치된 DuckDB 플러그인에 연결하는 예시다. 직접 구현할 때는 캐시, 오류 처리, 출력 크기와 취소 가능성을 고려한다.

## Lua API 지도

| API | 책임 |
|---|---|
| cx | 동기 컨텍스트 상태 |
| rt | 실행 환경 |
| fs | 파일시스템 |
| ui | UI 구성 |
| ya | 유틸리티와 명령 전달 |
| ps | Pub/Sub 통신 |
| th | 테마 |
| Command | 외부 프로세스 실행 |

단순 외부 명령 실행은 opener나 shell 액션을 우선 검토한다. 외부 CLI의 출력을 미리보기로 연결하려면 piper 같은 기존 플러그인도 검토할 수 있다. 직접 Lua를 작성하는 것은 상태 접근, UI 렌더링, 이벤트 처리 등 Yazi 고유 기능이 필요한 경우에 적합하다.

## 참고 자료

- [Plugin overview](https://yazi-rs.github.io/docs/plugins/overview/)
- [Terminology](https://yazi-rs.github.io/docs/term/)
- [Lua utilities](https://yazi-rs.github.io/docs/plugins/utils/)
- [Preset plugins](https://github.com/sxyazi/yazi/tree/main/yazi-plugin/preset)
- [Official plugins](https://github.com/yazi-rs/plugins)

공식 문서 26.9.1 기준으로 작성했다. 플러그인 API는 베타이므로 설치 버전과의 호환성을 확인해야 한다. 예제는 문서 기반이며 실제 Yazi 실행 검증은 별도로 필요하다.
