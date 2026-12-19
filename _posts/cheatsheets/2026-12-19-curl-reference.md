---
title: "curl — HTTP 요청 조립과 응답·연결 진단"
description: "HTTP 요청 조립과 응답·연결 진단"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["curl"]
permalink: "/reference/tools/curl/"
render_with_liquid: false
---

curl은 URL을 중심으로 네트워크 전송을 수행하는 CLI다. 여기서는 HTTP의 요청·응답 흐름을 기준으로 기능을 정리한다.

## 작동 모델

```text
URL + Method + Headers + Body
            │ curl 요청 조립
            ▼
DNS → 연결 → TLS(HTTPS) → HTTP Server
                              │ 응답
          stdout / 파일 ← Body┘
          stderr         ← 진행·진단
          exit status    ← 전송 및 지정한 실패 조건
```

## 명령의 공통 문법

```sh
curl [options] URL
curl -sS --fail-with-body https://example.com/api
curl -sS -H 'Accept: application/json' https://example.com/api
curl -X POST -H 'Content-Type: application/json' \
  --data '{"name":"demo"}' https://example.com/api
```

| 역할 | 옵션 |
|---|---|
| 요청 Method | `-X` (필요한 경우 명시) |
| 헤더 | `-H 'Name: value'` |
| 본문 | `-d`, `--data-binary @file`, `--json @file` |
| URL 쿼리 | `-G --data-urlencode 'q=hello world'` |
| 파일 업로드 | `-F 'file=@example.txt'` |
| 헤더 포함 출력 | `-i` |
| HEAD 요청 | `-I` |
| Body 저장 | `-o output.json` |
| 리다이렉트 따라가기 | `-L` |

`-d`는 보통 POST 요청을 만들며, `-I`는 GET의 본문을 숨기는 옵션이 아니라 HEAD 요청 방식이다. `--json` 등은 설치 버전에 따라 `curl --help all`로 확인한다.

## 오류와 시간 확인

```sh
curl -v https://example.com
curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' https://example.com
curl -sS --connect-timeout 5 --max-time 20 --fail-with-body https://example.com
```

HTTP 오류 응답도 전송 자체가 성공하면 기본 종료 상태는 성공일 수 있다. 자동화에서는 필요에 맞게 `--fail` 또는 `--fail-with-body`를 사용한다. verbose 출력과 복사한 cURL에는 인증 헤더·쿠키가 포함될 수 있다. TLS 검증 오류를 무조건 `-k`로 우회하지 않는다.

브라우저 실제 요청은 [Chrome DevTools](2026-12-19-chrome-devtools-reference.md)의 Copy as cURL로 가져올 수 있다. JSON 응답을 [jq](2026-12-19-jq-reference.md)로 변환하고 편리한 요청 문법이 필요하면 [HTTPie](2026-12-18-httpie-reference.md)를 참고한다.

## 공식 문서

- [curl manpage](https://curl.se/docs/manpage.html)
- [Everything curl](https://everything.curl.dev/)
