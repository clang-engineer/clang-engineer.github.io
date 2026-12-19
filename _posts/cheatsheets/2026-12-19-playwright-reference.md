---
title: "Playwright — 브라우저 자동화·테스트·실행 추적"
description: "브라우저 자동화·테스트·실행 추적"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["playwright"]
permalink: "/reference/tools/playwright/"
render_with_liquid: false
---

Playwright는 실제 브라우저 엔진에서 페이지 조작을 코드로 재현한다. JavaScript 라이브러리와 Playwright Test 러너를 구분한다.

## 작동 모델

```text
테스트 파일 / 설정 → Test Runner → Browser
                                     └─ Browser Context (격리된 세션)
                                          └─ Page (탭)
                                               ↓
                                      Locator → Action → Assertion
                                               │
                                          Trace / Report
```

Locator는 DOM 노드의 고정 참조 대신 조건에 맞는 요소를 찾는다. 지원되는 조작은 화면 상태·활성 여부 등 필요한 조건을 자동으로 기다린다.

## 최소 테스트

```ts
import { test, expect } from '@playwright/test';

test('example', async ({ page }) => {
  await page.goto('https://example.com');
  await expect(page.getByRole('heading', { name: 'Example Domain' })).toBeVisible();
});
```

| 작업 | 명령 |
|---|---|
| 새 프로젝트 초기화 | `npm init playwright@latest` |
| 브라우저 설치 | `npx playwright install` |
| 테스트 실행 | `npx playwright test` |
| 화면 표시 실행 | `npx playwright test --headed` |
| 단계별 디버깅 | `npx playwright test --debug` |
| 대화형 테스트 UI | `npx playwright test --ui` |
| 조작 기록으로 코드 생성 | `npx playwright codegen https://example.com` |
| 리포트 | `npx playwright show-report` |
| 저장된 Trace | `npx playwright show-trace trace.zip` |

프로젝트 설정에서 브라우저 엔진·환경·재시도·Trace 수집 조건을 정의한다. 로그인 상태를 저장하면 세션 쿠키와 인증 정보가 포함될 수 있으므로 개인 저장소 밖에 노출하지 않는다.

[Chrome DevTools](2026-12-19-chrome-devtools-reference.md)는 수동 조사와 디버깅의 출발점, Playwright는 반복 재현·검증을 맡는다.

## 공식 문서

- [Playwright 설치·테스트](https://playwright.dev/docs/intro)
- [Trace Viewer](https://playwright.dev/docs/trace-viewer-intro)
