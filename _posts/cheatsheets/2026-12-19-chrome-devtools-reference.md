---
title: "Chrome DevTools — 브라우저 관찰과 제어 치트시트"
description: "웹 페이지의 요청·DOM·JavaScript·렌더링·저장 상태를 관찰하고 변경하는 개발자 도구의 작동 모델과 실전 기능."
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["chrome", "devtools", "debugging"]
permalink: "/reference/tools/chrome-devtools/"
render_with_liquid: false
---

Chrome DevTools는 브라우저에서 실행 중인 웹 앱을 관찰하고, 상태를 바꿔 보거나 실행을 멈춰 문제의 원인을 찾는 내장 도구다. 서버에서 반환한 결과와 브라우저 안에서 처리된 결과를 구분할 수 있다는 점이 중요하다.

## 작동 모델

```text
                         Chrome DevTools UI
                     명령 ↓             ↑ 관찰 결과
                  Chrome DevTools Protocol 등
                           ↕ 제어·상태 조회
┌──────────────────── Chrome / 검사 대상 페이지 ────────────────────┐
│                                                                  │
│  서버 ↔ HTTP 요청·응답 ──→ 리소스(HTML·CSS·JS·이미지)              │
│           Network                │                               │
│                                  ├─→ DOM·CSSOM ─→ 레이아웃·페인트 │
│                                  │    Elements     Rendering     │
│                                  └─→ JavaScript 실행 ─┘           │
│                                       Console / Sources          │
│                                            ↕                     │
│                                  Cookies·Storage·Service Worker  │
│                                            Application           │
│                                                                  │
│  실행 시간·프레임·메모리 ── 관측 ──→ Performance / Memory         │
└──────────────────────────────────────────────────────────────────┘
```

화살표는 단순화한 데이터·제어 흐름이다. 실제로 네트워크 요청, JavaScript 실행, DOM 변경과 렌더링은 반복되거나 병행된다. Service Worker와 저장소도 요청 처리에 관여할 수 있다. 각 패널은 별개의 처리 단계가 아니라 같은 웹 앱을 다른 관점에서 보는 관찰 창이다.

| 질문 | 주 관찰 대상 | 패널 |
|---|---|---|
| 서버가 무엇을 반환했는가? | 요청·응답·지연·캐시 | Network |
| 브라우저가 무엇을 그렸는가? | DOM·CSS·접근성 | Elements |
| 누가 상태를 바꾸었는가? | 함수·실행 스택·변수 | Sources / Console |
| 왜 화면이 느리거나 멈추는가? | CPU·프레임·메모리 | Performance / Memory |
| 새로고침 후 무엇이 남는가? | 쿠키·저장소·Service Worker | Application |
| 특정 사용자 환경에서 재현되는가? | 화면 크기·네트워크·조작 흐름 | Device Mode / Recorder |

## 진입과 탐색

| 목적 | macOS | Windows / Linux |
|---|---|---|
| DevTools 열기 | `⌘⌥I` | `Ctrl+Shift+I` |
| Console 열기 | `⌘⌥J` | `Ctrl+Shift+J` |
| 요소 선택 | `⌘⌥C` | `Ctrl+Shift+C` |
| Command Menu (DevTools에 포커스) | `⌘⇧P` | `Ctrl+Shift+P` |
| 소스 파일 찾기 | `⌘P` | `Ctrl+P` |
| 전체 소스 검색 | `⌘⌥F` | `Ctrl+Shift+F` |
| Console Drawer 열기·닫기 | `Esc` | `Esc` |

Command Menu는 패널을 찾거나 기능을 실행하는 진입점이다. `Show Coverage`, `Show Performance monitor`, `Capture full size screenshot`처럼 목적을 검색한다. 일반 브라우저 조작은 [Chrome 단축키 치트시트](2026-12-18-chrome-reference.md)를 참고한다.

## DOM·CSS — 화면의 현재 상태 확인

Elements는 서버가 처음 보낸 HTML 원문이 아니라 JavaScript에 의해 변경될 수 있는 현재 DOM을 보여 준다. Styles에서 규칙과 우선순위를 보고 Computed에서 최종 적용 값을 확인한다.

| 작업 | 방법 |
|---|---|
| 요소와 적용 규칙 확인 | Inspect → Styles / Computed |
| 레이아웃 확인 | Box Model, Layout의 Flex/Grid overlay |
| 가상 클래스 상태 고정 | Styles → `:hov` → hover·focus·active 등 |
| 요소 배치 변경 | DOM 트리에서 드래그 앤 드롭 |
| 요소 숨기기·복원 | DOM 트리에서 선택 후 `H` (공간은 유지) |
| DOM·CSS 수정 | 텍스트·속성·스타일 직접 편집 |
| 선택 요소를 변수로 보관 | 우클릭 → Store as global variable |
| 접근성 검사 | Accessibility → 이름·역할·상태 확인 |

DevTools에서 수정한 DOM이나 CSS는 기본적으로 현재 페이지에만 적용된다. 소스 파일이나 서버를 수정한 것은 아니며 새로고침하면 사라질 수 있다.

## Network — 요청과 응답의 경계

```text
사용자 동작 → JavaScript fetch/XHR → HTTP 요청 → 서버
                                                  │
화면 갱신   ← JavaScript 응답 처리 ← HTTP 응답 ────┘
                       ↑
       Network에서 요청·응답을, Sources에서 호출·처리를 확인
```

| 질문 | 확인 방법 |
|---|---|
| 어떤 API가 호출됐는가? | Fetch/XHR 필터, URL·Method·Status |
| 실제로 무엇을 보냈는가? | Headers / Payload |
| 무엇을 돌려받았는가? | Preview / Response |
| 누가 호출했는가? | Initiator |
| 어디서 오래 걸렸는가? | Timing / Waterfall |
| 페이지 이동 전 요청도 필요한가? | Preserve log |
| 캐시 영향을 제외하고 싶은가? | Disable cache (DevTools가 열려 있는 동안) |
| 느린 네트워크에서도 동작하는가? | Throttling |
| 로딩 중 화면이 어떻게 보이는가? | Network 설정 → Capture screenshots → 새로고침 |

### 관찰한 요청을 재현하기

| 작업 | 방법 |
|---|---|
| XHR 다시 전송 | 요청 우클릭 → Replay XHR |
| 브라우저에서 요청 수정·재전송 | Edit and resend as fetch (지원되는 요청) |
| 터미널에서 요청 재현 | Copy → Copy as cURL |
| JavaScript 요청 코드 복사 | Copy → Copy as fetch |
| 요청 기록 공유 | HAR (sanitized) 내보내기 |
| 이미지 데이터 URL 복사 | 이미지 리소스의 미리보기에서 Copy image as data URI (메뉴가 제공되는 경우) |

XHR 재전송과 fetch 재실행은 실제 네트워크 작업이 될 수 있다. 생성·수정·삭제 요청은 개발 또는 테스트 환경에서만 안전하게 재현하고, cURL과 HAR에는 인증 토큰·쿠키·민감한 데이터가 포함될 수 있으므로 공유 전에 점검한다. 이미지의 data URL은 파일 내용을 문자열로 포함하는 방식이며 반드시 더 빠른 것은 아니다.

## Console — 실행 중인 상태를 코드로 검사

Console은 선택한 JavaScript 실행 컨텍스트에서 표현식을 평가한다. iframe을 조사할 때는 컨텍스트 선택을 확인한다. Console Utilities는 DevTools 전용이며 일반 애플리케이션 코드에서 그대로 사용할 수 있는 API가 아니다.

```javascript
$0                             // Elements에서 마지막으로 선택한 요소
$1                             // 그 이전 선택 ($1~$4)
$_                             // 직전 평가 결과
$('button')                    // 첫 번째 CSS 선택자 일치 요소
$$('button')                   // 일치 요소 배열
$x('//button')                 // XPath에 일치하는 결과
inspect($0)                    // 해당 요소를 Elements에서 표시
getEventListeners($0)           // 해당 객체의 이벤트 리스너
monitorEvents($0, 'click')      // 클릭 이벤트 관찰
unmonitorEvents($0, 'click')    // 관찰 중단
copy($0.outerHTML)              // HTML을 클립보드로 복사
```

`$0`과 `$_`를 활용하면 요소나 중간 값을 매번 별도 변수에 담을 필요가 없다. `getEventListeners`는 해당 객체에 등록된 리스너를 확인하는 도구이므로 상위 요소에서 위임 처리하는 이벤트는 그 요소도 확인해야 한다. 페이지 코드가 `$`를 자체 정의했다면 `document.querySelector()`를 명시적으로 사용한다.

일반 Console API는 애플리케이션 코드에서도 사용한다.

```javascript
const rows = [{ id: 1, status: 'READY' }, { id: 2, status: 'DONE' }];
console.table(rows, ['id', 'status']);
console.dir(rows);
console.time('work');
// 측정할 작업
console.timeEnd('work');
```

반복 확인하는 표현식은 Live Expression으로 등록한다. 결과 객체의 열을 펼치는 시점에 상태가 바뀌어 있을 수 있으므로 정확한 시점의 값이 필요하면 별도의 스냅샷을 남긴다.

## Sources — 문제를 일으킨 코드까지 추적

중단점은 특정 조건에서 실행을 멈춰 호출 스택과 변수 상태를 조사하는 기능이다. DOM·Network에서 결과를 발견했다면 Sources로 원인 코드를 좁힌다.

| 중단점 | 사용 시점 |
|---|---|
| Line / Conditional | 특정 줄 또는 조건이 참일 때 |
| Logpoint | 실행을 멈추지 않고 지정한 값 출력 |
| DOM change | 하위 요소·속성이 변경되거나 노드가 삭제될 때 |
| XHR/fetch | 특정 URL 문자열을 포함한 요청이 발생할 때 |
| Event Listener | 클릭·키 입력 등 특정 이벤트를 처리할 때 |
| Exception | 예외가 발생한 코드 추적 |

중단 후 Call Stack에서 호출 경로를, Scope와 Watch에서 변수·표현식을 확인한다. Step over는 현재 줄을 실행하고, Step into는 호출 함수 내부로 들어가며, Step out은 현재 함수가 끝날 때까지 진행한다. Resume은 다음 중단점 또는 정상 실행까지 진행한다.

```javascript
debug(myFunction)       // 다음 함수 호출에서 디버거로 진입
undebug(myFunction)     // 해당 중단 동작 해제
monitor(myFunction)     // 호출과 인자 기록
unmonitor(myFunction)   // 기록 중단
```

번들링된 코드는 Source Map이 제공되면 원본 파일·위치로 추적할 수 있다. 반복해서 실행하는 디버깅 코드는 Sources → Snippets에 저장한다.

## 변경을 어디에 반영하는가?

```text
DevTools 편집
  ├─ Elements / Console → 현재 페이지의 실행 상태 (보통 새로고침 시 소실)
  ├─ Local Overrides    → 지정된 로컬 리소스·응답으로 대체
  └─ Workspaces         → 연결한 로컬 소스 파일에 변경 저장
```

Local Overrides는 백엔드 수정을 기다리지 않고 응답과 화면을 실험할 때 유용하다.

1. Network에서 요청을 선택하고 Override content 또는 Override headers를 실행한다.
2. 처음에는 저장할 로컬 폴더를 지정하고 접근을 허용한다.
3. 응답 본문이나 응답 헤더를 수정한 후 저장한다.
4. 페이지를 새로고침해 대체된 응답과 UI를 확인한다.
5. Sources → Overrides에서 비활성화해 원래 응답으로 돌아간다.

Overrides는 해당 브라우저에서 로컬로 대체할 뿐 서버 자체를 변경하지 않는다. 활성화할 때 캐시는 비활성화되며 Elements의 DOM 변경까지 모두 저장하는 기능은 아니다. Workspaces는 소스에 직접 반영하는 목적이므로 저장 전 변경 범위를 확인한다.

## 저장 상태와 실행 환경

| 대상 | 위치 및 목적 |
|---|---|
| Cookies | Application → Cookies: 세션·만료·속성 확인 |
| Local / Session Storage | Application → Storage: 키·값 검사 및 수정 |
| IndexedDB | Application → IndexedDB: 객체 저장소 확인 |
| Cache Storage | Application → Cache Storage: Service Worker 등이 저장한 응답 확인 |
| Service Workers | Application → Service Workers: 등록·갱신·캐시 경유 확인 |
| Clear site data | Application → Storage: 선택한 사이트 데이터 삭제 |
| Issues / 보안 정보 | Issues 및 Security 관련 패널에서 문제 원인과 연결 상태 확인 |

사이트 데이터 삭제는 로그인과 로컬 데이터에 영향을 줄 수 있다. HTTP 캐시, Cache Storage, 쿠키는 서로 다른 저장 영역이므로 증상에 맞는 대상을 선택한다.

## 렌더링·성능·재현

| 기능 | 목적 |
|---|---|
| Device Mode / Sensors | 화면 크기·터치·일부 센서 환경과 모바일 표시 모의 |
| Rendering | Paint flashing, CSS media 환경 등 렌더링 진단 |
| Performance | 기록한 시간 구간의 메인 스레드 작업·프레임·상호작용과 병목 확인 |
| Performance Monitor | CPU·JS heap·DOM 노드 등 지속적으로 변화하는 지표 관찰 |
| Memory | Heap snapshot과 Allocation 계열 프로파일로 객체 및 누수 후보 확인 |
| Coverage | 기록 중 사용된/사용되지 않은 JS·CSS 범위 확인 |
| Recorder | 사용자 흐름 기록·재생·성능 측정 |

Coverage에서 사용되지 않았다고 표시된 코드는 **관찰한 시나리오에서 실행되지 않은 코드**다. 앱의 모든 상황에서 불필요하다고 단정하지 않는다. Device Mode도 실제 기기의 하드웨어·브라우저와 완전히 동일하지 않으므로 중요한 동작은 실제 기기에서 확인한다.

### 화면 캡처

Command Menu에서 screenshot을 검색한다.

| 명령 | 대상 |
|---|---|
| Capture screenshot | 현재 보이는 화면 |
| Capture full size screenshot | 스크롤 영역을 포함한 전체 페이지 |
| Capture node screenshot | Elements에서 선택한 요소의 영역 |
| Capture area screenshot | 지정한 화면 영역 (DevTools가 창에 도킹된 경우) |

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| Protocol | [Chrome DevTools Protocol (CDP)](https://chromedevtools.github.io/devtools-protocol/) | 브라우저 대상에 명령을 보내고 이벤트·상태를 수신하는 자동화 인터페이스 |
| Automation | [Puppeteer](https://pptr.dev/) | 코드로 브라우저를 제어하고 반복 가능한 검증·캡처 수행 |
| Audit | [Lighthouse](https://developer.chrome.com/docs/lighthouse/overview/) | 웹 페이지의 성능·접근성 등 자동 점검 |
| Agent integration | [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | 에이전트가 브라우저 관찰·조작과 디버깅 기능을 이용하도록 연결 |

Chrome의 일반 조작과 확장 프로그램은 [Chrome 단축키 치트시트](2026-12-18-chrome-reference.md), 개발자 확장 프로그램 비교는 [개발자를 위한 크롬 확장 비교](../reference/tools/2026-12-16-chrome-extensions-for-developers.md)를 참고한다.

## 참고 자료

- [Chrome DevTools 공식 문서](https://developer.chrome.com/docs/devtools/)
- [Command Menu](https://developer.chrome.com/docs/devtools/command-menu/)
- [Elements / DOM](https://developer.chrome.com/docs/devtools/dom/)
- [Console Utilities API](https://developer.chrome.com/docs/devtools/console/utilities/)
- [Network 기능 레퍼런스](https://developer.chrome.com/docs/devtools/network/reference/)
- [JavaScript 중단점](https://developer.chrome.com/docs/devtools/javascript/breakpoints/)
- [Local Overrides](https://developer.chrome.com/docs/devtools/overrides/)
- [Recorder](https://developer.chrome.com/docs/devtools/recorder/overview/)
- [Use Chrome DevTools Like a Senior Frontend Developer — Shuai Li (2020)](https://javascript.plainenglish.io/use-chrome-devtools-like-a-senior-frontend-developer-99a4740674)

2020년 글에서 소개된 팁을 기능별로 재배치하고 공식 문서의 기능을 보강했다. 세부 메뉴 이름과 제공 여부는 Chrome 버전에 따라 달라질 수 있다.
