---
title       : "LazyVim 의존성 계층 — lazy.nvim → core → extras → 사용자 plugin이 합쳐지는 방식"
description : "lazy.nvim의 spec/import 모델, LazyVim이 어떻게 자체 spec을 모아 lazyvim.json의 extras를 활성화하는지, 그리고 사용자 plugin이 그 위에 override되는 순서"
date        : 2026-06-07 12:00:00 +0900
updated     : 2026-07-24 15:00:00 +0900
categories  : [lazyvim, "구조·설정"]
tags        : [neovim, lazy-nvim]
pin         : false
hidden      : false
redirect_from:
  - /posts/neovim/2026-05-07-lazyvim-extra-override-merge-deps/
---

LazyVim 을 쓰다 보면 "이 플러그인은 어디서 들어온 거지?", "내가 override 한 게 왜 안 먹지?" 같은 질문이 자주 생긴다. 답을 알려면 LazyVim 이 **하나의 단일 플러그인 매니저가 아니라**, lazy.nvim 위에 spec 들을 층층이 쌓아 올린 구조라는 점을 봐야 한다.

이 글은 그 계층 — **lazy.nvim → LazyVim core → extras → 사용자 plugin** — 이 어떻게 머지되어 최종 플러그인 목록이 되는지 정리한다.

## 1. lazy.nvim 의 spec 모델

LazyVim 의 토대는 `folke/lazy.nvim`. lazy.nvim 은 **spec** 이라는 단위로 플러그인을 정의한다.

```lua
-- 가장 단순한 spec
{ "owner/repo" }

-- 옵션·의존성·로드 시점까지 포함한 spec
{
  "owner/repo",
  dependencies = { "other/dep" },
  event = "VeryLazy",        -- 언제 로드할지
  opts = { foo = 1 },        -- setup()에 넘길 옵션 (자동 호출)
  keys = { "<leader>x" },    -- 이 키 처음 누를 때 로드
  cmd = { "MyCmd" },         -- 이 명령 처음 쓸 때 로드
}
```

spec 은 단순 테이블이고, lazy.nvim 은 **spec 들의 트리** 를 받는다. 트리 구성은 두 가지 방식:

```lua
require("lazy").setup({
  spec = {
    -- (1) 직접 spec 나열
    { "tpope/vim-fugitive" },
    -- (2) import: 다른 lua 모듈을 spec 소스로
    { import = "plugins" },                       -- lua/plugins/*.lua
    { "LazyVim/LazyVim", import = "lazyvim.plugins" },  -- LazyVim 패키지의 spec들
  },
})
```

여기서 핵심은 **`import` 가 spec 의 또 다른 형태**라는 점이다. lazy.nvim 은 `import = "module"` 을 만나면 그 모듈을 require 해서 반환되는 spec 들을 트리에 흡수한다. **재귀적**으로 처리되니, import 가 또 다른 import 를 부르는 식으로 깊어질 수 있다.

### `opts` 가 조용히 안 먹는 함정 — `main` 모듈명 추론

`opts = { ... }` 는 lazy 가 대신 `require(main).setup(opts)` 를 호출해주는 설탕이다. 이때 `main` (호출할 모듈명)은 **repo 이름에서 자동 추론**된다. repo 이름과 실제 `require` 모듈명이 다르면 추론이 어긋나므로 `main`을 명시한다. 로드 시 발생한 오류는 `:messages`와 `:Lazy`에서 확인한다.

```lua
-- repo 는 nvim-nocut 인데 실제 모듈은 no-cut (하이픈 위치가 다름)
{ "maarutan/nvim-nocut", opts = {} }          -- main 추론이 실제 모듈명과 다를 수 있음

{ "maarutan/nvim-nocut", main = "no-cut", opts = {} }  -- main 명시로 안전
```

추론이 미덥지 않으면 `main` 을 박거나, 아예 `config = function() require("no-cut").setup() end` 로 모듈명을 직접 적는다. 특히 `plugin/` 자동 로드 디렉토리 없이 **모든 동작이 `setup()` 안에서만** 일어나는 플러그인은, setup 이 안 불리면 설치만 하고 효과가 0 이라 이 함정이 치명적이다.

## 2. 같은 spec 이 여러 번 등장하면? — Deep Merge

같은 플러그인이 여러 spec 에 등장하면 lazy.nvim 은 정규화한 플러그인 이름을 기준으로 spec을 합친다. 다만 "모든 테이블을 재귀 병합"하는 단일 규칙은 아니다.

- `opts` 테이블은 부모 spec의 값과 병합된다. `opts` 함수가 테이블을 반환하면 부모 opts를 대체하고, 받은 `opts`를 직접 수정하면 기존 값 위에 보강할 수 있다.
- `dependencies`, `cmd`, `event`, `ft`, `keys`는 합쳐지지만, 단순 Lua deep merge가 아니라 lazy.nvim의 필드별 병합·중복 제거 규칙을 따른다.
- `config` 같은 일반 값은 뒤 spec이 대체한다.

이게 LazyVim 의 override 메커니즘의 전부다. 사용자가 자신의 `lua/plugins/foo.lua` 에 같은 이름의 spec 을 다시 쓰면, 그 spec 이 LazyVim 의 spec 과 **합쳐진다**.

```lua
-- LazyVim core 어딘가에 이런 spec 이 있다고 치자
{ "nvim-mini/mini.pairs", event = "VeryLazy", opts = { ... } }

-- 사용자가 plugins/editing.lua 에 같은 이름으로 다시 쓰면
{ "nvim-mini/mini.pairs", opts = { skip_unbalanced = false } }
-- → 최종: event 유지 + opts 는 deep merge
```

> **이게 [아래 실제 장애 사례에서 다루는] "extra spec 에 dependencies 만 보강하기" 가 가능한 이유.** 같은 이름으로 빈껍데기처럼 다시 작성해도 dependencies 만 더해진다.

## 3. LazyVim 의 진입점 — `init.lua → config.lazy`

표준 LazyVim 진입 코드는 짧다.

```lua
-- init.lua
require("config.lazy")
```

`lua/config/lazy.lua`:
```lua
require("lazy").setup({
  spec = {
    { "LazyVim/LazyVim", import = "lazyvim.plugins" },  -- (A) LazyVim 자체
    { import = "plugins" },                              -- (B) 사용자
  },
  defaults = { lazy = false, version = false },
  ...
})
```

여기서 두 줄이 모든 걸 결정한다.

- **(A)** `import = "lazyvim.plugins"` — LazyVim 패키지의 spec 트리를 통째로 가져온다.
- **(B)** `import = "plugins"` — 사용자의 `lua/plugins/*.lua` 를 가져온다. (A) 다음에 처리되므로 같은 이름의 spec 은 사용자 쪽이 마지막 발언자가 된다.

순서가 이래야 사용자가 override 할 수 있다. **(B) 가 먼저면** LazyVim 이 사용자 설정을 덮어쓴다.

## 4. LazyVim 패키지 안에 뭐가 들어있나

`lazyvim.plugins` 가 가져오는 건 `~/.local/share/nvim/lazy/LazyVim/lua/lazyvim/plugins/` 디렉토리다. 안을 보면:

```
plugins/
├── init.lua          # 진입점 — LazyVim 자체 + snacks.nvim
├── coding.lua        # mini.pairs, mini.ai, ts-comments, lazydev, ...
├── editor.lua        # which-key, gitsigns, todo-comments, ...
├── ui.lua            # bufferline, lualine, noice, ...
├── colorscheme.lua   # tokyonight 등
├── formatting.lua    # conform.nvim
├── linting.lua       # nvim-lint
├── treesitter.lua    # nvim-treesitter
├── lsp/              # nvim-lspconfig, mason, ...
├── util.lua
├── xtras.lua         # ← extras 활성화 메커니즘 (다음 절)
└── extras/           # 선택 활성화 plugin pack 들
    ├── ai/copilot.lua
    ├── coding/mini-comment.lua
    ├── lang/java.lua
    ├── dap/core.lua
    └── ...
```

`plugins/init.lua` 에서 lazy.nvim 의 import 자동 탐색이 위 모든 파일(except `extras/`)을 spec 트리에 흡수한다. `extras/` 만 다르다 — 이건 **켤지 말지 사용자가 선택**하는 영역이고, 켜고 끄는 게 `xtras.lua` 의 일이다.

## 5. extras 와 `lazyvim.json` — `:LazyExtras` 의 정체

`:LazyExtras` 로 본인이 활성화한 extras 는 기본적으로 **설정 루트의 `lazyvim.json`**, 즉 `vim.fn.stdpath("config") .. "/lazyvim.json"`에 저장된다. 보통 경로는 `~/.config/nvim/lazyvim.json`이고 `lua/` 아래가 아니다. `vim.g.lazyvim_json`을 설정하면 위치를 바꿀 수 있다.

```json
{
  "extras": [
    "lazyvim.plugins.extras.ai.copilot",
    "lazyvim.plugins.extras.coding.mini-comment",
    "lazyvim.plugins.extras.dap.core",
    "lazyvim.plugins.extras.lang.java",
    ...
  ],
  "version": 8
}
```

`lazyvim/plugins/xtras.lua` 가 시작 시 이 파일을 읽고, 각 항목을 **spec 의 `import = "..."` 형태로 변환해서 반환**한다.

```lua
-- xtras.lua 핵심 (단순화)
return vim.tbl_map(function(extra)
  return { import = extra }
end, extras)
```

이게 다시 lazy.nvim 의 spec 트리에 흡수되니, extras 의 spec 도 **core 와 사용자 spec 사이의 한 층**으로 자연스레 들어간다.

> `xtras.lua` 에는 우선순위(`prios`) 테이블도 있어서, `dap.core`/`test.core`/`nvim-cmp` 같은 "다른 extra 가 의존하는 기반" 은 먼저 import 되도록 강제한다. 같은 spec 이름이 여러 extra 에서 등장할 때 머지 순서가 의미 있는 경우를 위한 것.

## 6. 사용자 plugin 의 위치 — override 와 신규 추가

사용자 `lua/plugins/*.lua` 의 spec 은 두 가지 일을 한다.

### (a) 기존 LazyVim/extras spec 의 override

같은 이름으로 spec 을 다시 쓰면 merge:

```lua
-- plugins/lazygit.lua
return {
  -- 신규 추가
  { "kdheepak/lazygit.nvim", lazy = true, dependencies = { "nvim-lua/plenary.nvim" } },

  -- LazyVim core 의 snacks.nvim spec override (opts.lazygit 만 추가)
  {
    "folke/snacks.nvim",
    opts = {
      lazygit = {
        configure = true,
        config = { os = { editPreset = "", ... } },
      },
    },
  },
}
```

여기서 `snacks.nvim` 은 LazyVim core 가 이미 priority/lazy 설정과 함께 가져온 플러그인이다. 사용자가 빈 `opts.lazygit` 만 덧붙이면 나머지는 그대로 두고 그 키만 deep-merge 된다.

### (b) extras가 만든 spec의 의존성만 보강 — 실제 장애 사례

`lazyvim.plugins.extras.editor.refactoring` 사용 중 `refactoring.nvim/lua/refactoring.lua:45: module 'async' not found` 오류가 발생했던 사례가 있다. 당시 extra가 `lewis6991/async.nvim` 의존성을 아직 포함하지 않아 사용자 spec으로 보강했다([관련 이슈](https://github.com/LazyVim/LazyVim/issues/7130)).

```lua
-- lua/plugins/refactoring.lua
return {
  {
    "ThePrimeagen/refactoring.nvim",
    dependencies = { "lewis6991/async.nvim" },
  },
}
```

```vim
:Lazy sync
:Lazy reload refactoring.nvim
```

**핵심은 기존 extra를 복사하거나 fork하지 않고, 같은 플러그인 이름의 spec을 추가해 `dependencies`만 머지한다는 점**이다. 기존 설정과 의존성은 유지되며 새 의존성만 보강한다. 이는 `event`·`cmd`·`keys` 같은 필드의 추가/변경에도 응용할 수 있지만 필드별 병합 규칙은 구분해야 한다.

> 이 오류는 LazyVim [#7124](https://github.com/LazyVim/LazyVim/pull/7124)에서 이미 수정되어 최신 버전에서는 해당 override가 필요하지 않다. 위 코드는 **spec merge 원리를 설명하는 과거 장애 사례**로만 남긴다.

### (c) 순수 신규 플러그인

LazyVim/extras 와 무관한 새 플러그인은 그냥 일반 spec.

## 7. 전체 그림

```
init.lua
  └─ require("config.lazy")
       └─ lazy.setup{ spec = {
            { "LazyVim/LazyVim", import = "lazyvim.plugins" },
            { import = "plugins" },
          }}
                ↓ lazy.nvim 이 spec 트리 빌드
                ↓
  ┌─────────────────────────────────────────────────────────┐
  │ Layer 1 — LazyVim core                                  │
  │   plugins/init.lua + coding.lua + ui.lua + editor.lua + │
  │   formatting.lua + linting.lua + treesitter.lua + lsp/ +│
  │   colorscheme.lua                                       │
  ├─────────────────────────────────────────────────────────┤
  │ Layer 2 — LazyVim extras (lazyvim.json 에서 활성화된 것)│
  │   plugins/xtras.lua → vim.tbl_map(import = "...")       │
  │   ai/copilot, coding/mini-comment, dap/core,            │
  │   lang/java, lang/kotlin, lang/typescript, ...          │
  ├─────────────────────────────────────────────────────────┤
  │ Layer 3 — 사용자 plugins                                │
  │   lua/plugins/*.lua                                     │
  │   - 같은 이름의 spec 이면 deep merge로 override         │
  │   - 새 이름이면 신규 추가                               │
  └─────────────────────────────────────────────────────────┘
                ↓
        최종 플러그인 목록
        (lazy=false 인 것은 즉시, true 인 것은 트리거 시 로드)
```

## 8. 디버깅 — "이 플러그인/키맵 어디서 왔지?"

| 명령 | 보여주는 것 |
|---|---|
| `:Lazy` → 플러그인 선택 → `i` (inspect) | 머지된 **최종 spec**. 어떤 spec 파일들이 머지에 참여했는지까지 |
| `:Lazy log <plugin>` | 머지 결과·로드 시점 |
| `:verbose nmap <leader>ff` | 키맵을 마지막으로 설정한 **파일·줄 번호**. "이 키 내가 안 짰는데?" 정체를 즉시 추적 |
| `:LazyExtras` | 켜진 extras 목록 (= `lazyvim.json`의 `extras` 배열을 편집하는 UI) |
| `:checkhealth lazy` | spec 충돌·중복·의존성 누락 진단 |

`:verbose nmap`이 특히 강력하다 — `Last set from .../lazyvim/plugins/editor.lua line 42` 같은 출처가 바로 떠서, 키맵이 core·extras·사용자 중 어디서 왔는지 한 줄로 판별된다. core spec 자체를 읽고 싶으면 `~/.local/share/nvim/lazy/LazyVim/lua/lazyvim/plugins/` 를 직접 보면 된다. 코드가 짧고 깔끔하다.

### 머지 결과를 코드로 확인하는 헬퍼

`:Lazy` UI 외에 Lua 함수로도 머지된 spec 을 들여다볼 수 있다.

```lua
function _G.dump_spec(name)
  local Config = require("lazy.core.config")
  for _, plugin in pairs(Config.plugins) do
    if plugin.name == name then
      print(vim.inspect(plugin))
      return
    end
  end
  print("not found: " .. name)
end
```

`:lua dump_spec("nvim-lspconfig")` 를 호출하면 **core + extras + 사용자 plugin 이 머지된 최종 spec** 이 그대로 출력된다.

### 오버라이드를 명시화하는 주석 컨벤션

사용자 `lua/plugins/*.lua` 에 spec 을 추가할 때 의도를 한 줄로 남기면 나중에 머지 의도가 보인다. 세 태그면 충분하다.

```lua
-- plugins/lsp.lua
return {
  -- [OVERRIDE] LazyVim 기본 lspconfig 에 kotlin_language_server 추가
  { "neovim/nvim-lspconfig", opts = { servers = { kotlin_language_server = { ... } } } },

  -- [NEW] LazyVim 에 없는 플러그인
  { "someone/new-plugin.nvim" },

  -- [DISABLE] 기본 비활성화
  { "folke/noice.nvim", enabled = false },
}
```

- `[OVERRIDE]` — 기존 spec 부분 수정 (deep merge)
- `[NEW]` — 신규 추가
- `[DISABLE]` — `enabled = false`

## 정리

- **lazy.nvim** 은 spec 트리를 받는다. 같은 플러그인의 spec을 필드별 규칙으로 합치는 것이 override의 기반이다.
- **LazyVim core** 는 그냥 spec 묶음. 사용자 plugin 과 동등한 자격으로 트리에 들어간다.
- **extras** 는 `:LazyExtras` 로 lazyvim.json 에 기록되고, 시작 시 `xtras.lua` 가 import spec 으로 변환해 트리에 흡수한다.
- **사용자 plugin** 은 LazyVim/extras spec 위에 deep merge 되는 마지막 층이다. 같은 이름이면 override, 다른 이름이면 신규.

LazyVim 은 "특별한 매니저" 가 아니라 "잘 정리된 lazy.nvim spec 묶음" 이다. 이 구조만 잡히면 override 가 안 먹는 이유, extra 끼리 충돌하는 이유, dependencies 보강 같은 패턴이 다 lazy.nvim 의 같은 머지 규칙 하나로 설명된다.

## LazyVim 구조 시리즈

| 글 | 다루는 것 |
| --- | --- |
| [LazyVim 기능 지도](./2026-06-07-lazyvim-feature-plugin-map.md) | 기능 영역(Git·검색·LSP·완성·DAP)별로 어떤 플러그인이 협력하는지, snacks.nvim의 hub 역할 |
| **LazyVim 의존성 계층 — spec merge (현재 글)** | lazy.nvim → core → extras → 사용자 plugin이 합쳐지는 머지 알고리즘 |
| [lazy.nvim plugin spec 필드 완전 정리](../cheatsheets/2026-06-19-lazy-nvim-plugin-spec-fields.md) | 하나의 spec을 읽고 쓰는 법 — 로드 트리거 / init·opts·config / 의존성 |
