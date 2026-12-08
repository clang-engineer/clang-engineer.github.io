---
title       : "tmux에서는 되던 Ctrl+Shift+J가 Herdr에서는 안 된 이유"
description : "Harlequin 실행 키를 실제 입력 캡처와 Textual 파서로 추적하고, navigation 충돌과 Shift 전달 차이를 구분해 기본 Ctrl+Enter로 정리한 기록이다."
date        : 2026-12-08 00:00:00 +0900
categories  : [terminal, "트러블슈팅"]
tags        : [harlequin, herdr, tmux, textual, keyboard-protocol]
pin         : false
hidden      : false
---

Harlequin에서 쿼리를 실행할 때 **Ctrl+Shift+J**, 즉 Ctrl과 대문자 J를 만드는 조합을 사용하고 있었다. tmux에서는 실행됐지만 Herdr 안에서는 같은 키를 눌러도 실행되지 않았다.

처음에는 `Ctrl+j`를 pane 이동에 쓰는 navigation 설정과의 충돌만 의심했다. 그러나 **실제로 누른 것은 Shift가 포함된 키**였다. 이 관찰을 소문자 키 표기 문제로 치부하면 원인을 놓친다.

최종 선택은 **Harlequin의 기본 실행 키인 Ctrl+Enter를 사용하는 것**이었다. 임시로 추가했던 Herdr의 키 변환 바인딩은 동작을 확인한 뒤 제거했다. 이 글은 그 선택에 이르기까지 구분해야 했던 입력 계층을 기록한다. 일반적인 사용법은 [Harlequin 치트시트](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/harlequin.md)를 참고한다.

## 두 개의 문제를 분리해야 했다

당시 Herdr에는 `vim-herdr-navigation` 플러그인의 pane 이동 action을 전역 `ctrl+j`에 연결해 두었다. Herdr 자체의 기본 키맵이 아니라 **추가한 사용자 설정**이었다.

- **Ctrl+j가 실행되지 않는 이유:** Herdr가 먼저 navigation으로 처리하므로 Harlequin에 도달하지 않는다.
- **Ctrl+Shift+J가 tmux에서만 실행되는 이유:** multiplexer를 거친 뒤 앱이 받는 키 이벤트가 달랐다.

tmux에도 Ctrl+j navigation 바인딩이 있었다. 따라서 단순히 “tmux에는 충돌이 없고 Herdr에는 있다”는 설명도 맞지 않았다. 물리 키 입력과 앱에 전달되는 표현을 따로 봐야 했다.

## 공식 실행 키와 물리 키는 같은 층위가 아니다

설치된 Harlequin 2.18.0의 `harlequin_vscode` 키맵에는 다음 선언이 있었다.

```python
HarlequinKeyBinding(
    "ctrl+enter,ctrl+j",
    "code_editor.run_query",
    key_display="^⏎ or ^j",
)
```

`^`는 Ctrl을 나타낸다. 설명 문서에서 키 이름을 대문자로 적었다고 해서 반드시 Shift까지 누르라는 뜻은 아니다. 하지만 이 표기 관례만으로 **사용자가 Ctrl+Shift+J를 눌러 실행해 온 사실**을 부정할 수도 없다.

핵심은 세 가지를 구분하는 것이다.

1. 키보드에서 누른 조합: Ctrl+Shift+J
2. 터미널과 multiplexer가 전달하는 바이트
3. Harlequin이 해석한 키 이벤트와 action 바인딩

서로 다른 물리 조합이 같은 바이트로 전달되면 앱은 구분할 수 없다. 반대로 더 풍부한 프로토콜이 Shift를 보존하면, 이전에 같은 것으로 처리하던 두 입력이 달라진다.

## 실제 수신값과 파서 결과

확인한 환경은 macOS, Ghostty, Herdr 0.9.5, tmux 3.7b, Harlequin 2.18.0, Textual 8.2.8이었다. Textual은 Harlequin의 터미널 UI와 입력 처리를 담당하는 라이브러리다.

Herdr 안에 임시 raw 입력 수신기를 띄우고, Textual과 같은 Kitty 키보드 모드 요청을 보낸 뒤 실제 키를 눌렀다. tmux는 별도 임시 서버에서 같은 요청을 보내고 `send-keys C-S-j`로 논리 키를 주입했다. 수집한 값은 설치된 Textual의 `XTermParser`에 넣어 해석했다.

| 경로와 검증 방법 | 수신 바이트 | Textual 키 이벤트 |
|---|---|---|
| Herdr: 실제 Ctrl+Shift+J 입력 | `ESC[106;6u` | `ctrl+shift+j` |
| tmux: 격리 서버의 `send-keys C-S-j` | `0x0a` (`\n`) | `ctrl+j` |

Herdr 쪽에서는 Shift가 사라지지 않았다. `106`은 `j`의 코드 포인트이고, 이 시퀀스의 modifier 값 `6`은 Ctrl+Shift를 나타낸다. tmux 실험에서는 Shift 구분이 없는 제어 문자로 전달됐다.

Harlequin의 기본 실행 action은 `ctrl+j`와 매칭되지만, 별도 이벤트인 `ctrl+shift+j`와는 매칭되지 않았다. **tmux에서 누른 대문자 J 조합이 실행된다는 관찰과, 앱의 기본 바인딩 선언이 소문자 `ctrl+j`라는 사실은 모순이 아니다.**

### 검증 범위

- Herdr 수신값은 실제 키보드 입력으로 확인했다.
- tmux 수신값은 격리 서버에서 논리 키를 주입한 결과다. 같은 실험에서 Ghostty → tmux의 물리 입력 구간까지 다시 캡처한 것은 아니다.
- tmux에서 실제 Ctrl+Shift+J로 실행된다는 사용 관찰과 실험 결과는 일치했다.
- Ghostty에서 multiplexer 없이 실행한 비교 캡처는 완료하지 못했다. 그 경로의 동작은 이 글의 결론에 포함하지 않는다.

따라서 이 결과를 모든 버전·설정에서 “tmux는 항상 Shift를 없앤다”는 규칙으로 일반화하지 않는다.

## 왜 전달 방식이 달라졌나

Textual 8.2.8의 Linux 드라이버는 macOS 터미널에서도 사용되며, 해당 환경에서는 Kitty 키보드 프로토콜 비활성화 옵션이 꺼져 있었다. 드라이버가 요청하는 플래그는 다음 세 가지의 조합이다.

- 모호한 escape code 구분
- 모든 키 보고
- 연관 텍스트 보고

이 조합은 `ESC[>25u` 요청으로 전송된다. [Kitty keyboard protocol](https://sw.kovidgoyal.net/kitty/keyboard-protocol/)은 기존 제어 문자만으로 구분하기 어려운 modifier 정보를 전달하기 위한 확장이다.

같은 요청을 보낸 tmux 격리 실험에서 `pane_key_mode`는 `VT10x`였다. 당시 설정은 `extended-keys on`, `extended-keys-format csi-u`였지만, **출력 형식에 CSI-u를 지정하는 것과 Kitty 프로토콜 협상을 처리하는 것은 같은 의미가 아니다.** 설치된 tmux 매뉴얼은 `extended-keys`를 xterm의 `modifyOtherKeys`에 대응하는 옵션으로 설명한다.

Herdr의 실제 캡처에서는 Shift가 보존됐고, Textual도 이를 별도 이벤트로 해석했다. 문제는 Shift가 유실된 것이 아니라 **tmux에서 기존 제어 문자로 합쳐지던 입력이 Herdr에서는 구분된 것**이었다. 이것만으로 어느 한 도구의 명백한 버그라고 단정하지는 않았다.

## 임시 변환은 됐지만, 최종 선택은 Ctrl+Enter

익숙한 조합을 유지하려고 Herdr에서 Ctrl+Shift+J를 받아 pane에 Ctrl+j를 직접 보내는 바인딩을 잠시 추가했다. 이 방식은 Ctrl+j navigation을 유지하면서 앱에는 실행 키를 전달했다.

외부 DB가 아닌 메모리 SQLite에서 전달 action으로 쿼리 결과를 확인했고, 실제 Ctrl+Shift+J 입력으로도 실행된다는 확인을 받았다. 즉 해결할 수 없는 충돌은 아니었다.

하지만 최종적으로는 그 바인딩을 제거했다. Harlequin이 이미 **Ctrl+Enter**라는 충돌하지 않는 기본 실행 키를 제공했기 때문이다.

- 쿼리 실행: **Ctrl+Enter**
- pane 이동: 기존 **Ctrl+j** navigation
- Harlequin 공식 키맵: 변경 없음
- 별도 프로세스 감지나 키 변환 설정: 유지하지 않음

이는 프로토콜 구현을 고친 것이 아니라, **환경 사이의 키 변환에 의존하지 않는 기본 단축키를 선택한 해결**이다.

## 진단에서 배운 점

처음의 실수는 “기본 바인딩이 `ctrl+j`이므로 사용자가 말한 대문자 J도 소문자 키일 것”이라고 단정한 것이다. 실제 입력 관찰과 소스의 바인딩 선언은 서로 다른 계층의 증거다.

다음에는 **물리 키 → multiplexer 가로채기 → 수신 바이트 → 앱 이벤트 → action** 순서로 확인한다. API로 키를 보내는 실험이 물리 입력 경로 전체를 검증한 것처럼 설명하지 않는 것도 중요하다.

기본 키로 같은 작업을 할 수 있다면, 먼저 그 경로를 확인한다. 호환성을 위한 변환은 선택지로 남길 수 있지만, 한 번 추가한 커스텀을 문제 해결 자체와 동일시할 필요는 없다.

## 참고

- [Harlequin: About Key Bindings](https://harlequin.sh/docs/keymaps)
- [Harlequin: Selecting Keymaps](https://harlequin.sh/docs/keymaps/usage)
- [tmux: Modifier Keys](https://github.com/tmux/tmux/wiki/Modifier-Keys) — 문서 상단의 버전 주의사항을 함께 확인한다.
- [Kitty keyboard protocol](https://sw.kovidgoyal.net/kitty/keyboard-protocol/)
- [vim-herdr-navigation](https://github.com/paulbkim-dev/vim-herdr-navigation)
- [Herdr 플러그인의 Manifest와 Socket API](../../terminal/2026-12-08-herdr-plugin-development.md)
