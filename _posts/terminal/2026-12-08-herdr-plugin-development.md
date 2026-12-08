---
title       : "Herdr 플러그인 개발 — Manifest와 Socket API"
description : "Herdr의 외부 프로세스 기반 확장 모델과 manifest, Socket API, 설치 및 pane 균등화 구현 사례를 정리한다."
date        : 2026-12-08 19:00:00 +0900
categories  : [terminal, herdr]
tags        : [herdr, plugin, architecture, extension-development]
pin         : false
hidden      : false
---

## 확장 구조

Herdr의 플러그인은 manifest로 실행할 명령을 선언하고 외부 프로세스에서 Herdr의 인터페이스를 호출하는 방식이다. 특정 언어의 SDK에 종속되지 않는다.

```text
Herdr
  └─ Plugin action
       └─ herdr-plugin.toml
            └─ 외부 프로세스
                 ├─ CLI
                 └─ Socket API → Herdr server
```

tmux의 TPM이 셸 스크립트 실행 관례를 제공하는 것과 달리 Herdr는 플러그인 manifest와 action을 본체에서 관리한다.

## Manifest

실제 [herdr-spread-panes](https://github.com/clang-engineer/herdr-spread-panes)의 구성은 다음과 같다.

```text
herdr-spread-panes/
├── herdr-plugin.toml
├── spread.mjs
├── tests/
├── README.md
└── LICENSE
```

```toml
id = "clang-engineer.spread-panes"
name = "Spread panes"
version = "1.0.0"
min_herdr_version = "0.9.0"
description = "Spread the nearest uneven group of panes around the focused pane."
platforms = ["linux", "macos"]

[[actions]]
id = "spread"
title = "Spread adjacent panes"
command = ["node", "spread.mjs"]
```

ID는 플러그인을 식별하고 action은 실행할 명령을 선언한다. 이 사례는 Node.js가 필요하지만 npm 패키지 의존성은 없다. 최소 버전은 manifest의 선언이며 실제 버전별 호환성은 별도 검증이 필요하다.

## Socket API와 실행 컨텍스트

이 사례는 HERDR_SOCKET_PATH와 HERDR_PANE_ID 환경변수를 이용한다.

```text
prefix + E
  → plugin action
  → layout.export (pane_id)
  → split tree 분석
  → layout.set_split_ratio (pane_id, path, ratio)
```

Socket 요청은 JSON 메시지로 전달하며 실제 구현은 응답 오류와 타임아웃을 처리한다. CLI를 사용하는 확장과 달리 레이아웃 트리의 구조를 직접 분석할 수 있다.

## 구현 사례: 포커스 기반 균등화

tmux의 select-layout -E 동작을 Herdr의 레이아웃 모델에 맞춰 재현하는 사례다.

```text
Before          First action    Second action
+-------+---+   +-------+---+   +-----+-----+
| A*    |   |   | A*    |   |   | A*  |     |
|       | C |   +-------+ C |   +-----+ C   |
+-------+   |   | B     |   |   | B   |     |
| B     |   |   |       |   |   |     |     |
+-------+---+   +-------+---+   +-----+-----+
```

현재 pane에서 시작해 가장 가까운 불균등 그룹을 조정한다. 이미 균등하면 상위 split으로 이동한다. 동일 축의 연속 binary split은 하나의 논리 그룹으로 계산하고, 직교 축의 하위 구조는 유지한다.

Herdr의 네이티브 사이드바는 pane split tree와 별개이므로 조정 대상이 아니다. 최소 pane 크기와 셀 반올림은 tmux와 다를 수 있고 여러 비율 변경은 원자적이지 않다.

## 설치와 배포

```sh
herdr plugin install clang-engineer/herdr-spread-panes
```

```toml
[[keys.command]]
key = "prefix+shift+e"
type = "plugin_action"
command = "clang-engineer.spread-panes.spread"
description = "spread adjacent panes"
```

설정 변경 후 herdr server reload-config를 실행한다. 스크립트형 플러그인은 별도 바이너리나 npm 배포 없이 Git 저장소를 설치 소스로 사용할 수 있다.

Marketplace 노출 조건과 최신 manifest 규격은 공식 문서를 확인한다. 테스트는 레이아웃 계산과 API 오류 처리처럼 외부 프로세스와 분리할 수 있는 로직부터 작성한다.

## 참고

- [Herdr 공식 플러그인 문서](https://herdr.dev/tui/docs/plugins/)
- [Herdr Marketplace](https://herdr.dev/tui/plugins/)
- [herdr-spread-panes 소스와 테스트](https://github.com/clang-engineer/herdr-spread-panes)
- [개발자 도구의 확장 생태계](/posts/shell/2026-11-22-developer-tool-extension-ecosystems/)
