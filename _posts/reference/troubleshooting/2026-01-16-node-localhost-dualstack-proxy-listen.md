---
title       : "Node localhost 듀얼스택 진단 — 프록시 대상과 개발 서버 리슨 경계"
description : "Node 기반 개발 서버에서 ECONNREFUSED나 AggregateError가 발생할 때 localhost의 IPv4·IPv6 해석, Proxy 연결 대상, Dev Server의 Bind 주소와 Port 점유를 하나의 흐름으로 진단한다."
date        : 2026-01-16 10:32:57 +0900
updated     : 2026-12-03 19:20:00 +0900
categories  : [troubleshooting, "javascript"]
tags        : [nodejs, webpack-dev-server, browser-sync, ipv4, ipv6, dns, troubleshooting]
pin         : false
hidden      : false
redirect_from:
  - /posts/javascript/node-proxy-err/
  - /posts/javascript/node-dualstack-webpack-browser-sync/
  - /posts/reference/troubleshooting/2025-01-16-node-proxy-dualstack/
  - /posts/reference/troubleshooting/2026-05-21-webpack-dualstack/
---

Node 버전을 바꾼 뒤 webpack Proxy만 `ECONNREFUSED`가 나거나, webpack-dev-server가 compile을 마친 뒤 `AggregateError`를 남기고 종료될 수 있다. 둘은 서로 다른 단계의 오류지만 공통으로 확인해야 할 경계가 있다.

```text
Node 개발 환경의 Socket 경계

Dev Server가 다른 Backend에 연결
→ Outbound Proxy Target

Browser가 Dev Server에 연결
→ Inbound Listen Address

공통 확인
→ localhost가 해석된 주소와 실제 Bind 주소가 일치하는가?
```

`localhost`는 하나의 고정 IP가 아니다. 환경에 따라 IPv4 loopback인 `127.0.0.1`과 IPv6 loopback인 `::1`이 모두 후보가 될 수 있다.

## 1. 오류가 연결의 어느 방향에서 났는지 구분한다

### Proxy가 Backend에 연결하지 못한다

```text
Browser → Frontend Dev Server
        정상

Dev Server → Proxy Target: localhost:8080
           ECONNREFUSED
```

Browser에서 Backend를 직접 열 수 있는데 Proxy만 실패한다면 Dev Server가 `localhost`를 어떤 주소로 해석했는지 확인한다.

### Dev Server 자체가 열리지 않는다

```text
Webpack Compile
→ 성공

Dev Server Listen
→ 실패
   ├─ Port를 다른 Process가 사용 중인가?
   ├─ 현재 Host에 없는 주소로 Bind했는가?
   └─ 후속 BrowserSync Server가 실패했는가?
```

`AggregateError`는 여러 하위 오류를 묶은 Container다. 실제 원인은 `errors` 배열의 socket error에서 찾는다.

## 2. HTTP 문제와 TCP 연결 실패를 구분한다

`ECONNREFUSED`는 HTTP response를 받은 뒤 Browser의 CORS 정책이 막은 상태가 아니다.

```text
TCP Connection 자체 실패
→ ECONNREFUSED

HTTP Response 도착
→ 그 다음에 HTTP Status와 CORS를 판단
```

Backend log에 요청이 전혀 없다면 CORS 설정을 바꾸기 전에 실제 연결 주소와 listener를 확인한다.

## 3. Address와 Port를 누가 Listen하는지 확인한다

macOS와 Linux에서는 다음처럼 확인한다.

```bash
lsof -nP -iTCP:8080 -sTCP:LISTEN
ss -lntp | grep ':8080'
```

Windows에서는:

```powershell
netstat -ano | findstr LISTENING | findstr ":8080 :9000"
tasklist /FI "PID eq <pid>"
```

대표적인 주소의 의미는 다음과 같다.

| Listener | 의미 |
|---|---|
| `127.0.0.1:8080` | IPv4 loopback에서만 받음 |
| `::1:8080` | IPv6 loopback에서만 받음 |
| `0.0.0.0:8080` | 모든 IPv4 interface에서 받음 |
| `:::8080` | IPv6 wildcard이며 IPv4 수용 여부는 환경 설정에 영향받음 |

Port를 이미 사용 중이면 `EADDRINUSE`, 현재 Host에 없는 주소로 Bind하려 하면 `EADDRNOTAVAIL`, 권한이나 정책에 막히면 `EACCES`가 나타날 수 있다.

필요한 Process임을 확인한 뒤에만 종료한다.

```powershell
taskkill /PID <pid> /F
```

모든 Node Process를 한꺼번에 종료하면 원인과 무관한 작업까지 중단할 수 있다.

## 4. localhost의 실제 후보와 순서를 확인한다

```bash
node -e "require('dns').lookup('localhost', { all: true }, console.log)"
```

예:

```text
[
  { address: '::1', family: 6 },
  { address: '127.0.0.1', family: 4 }
]
```

Node와 OS의 resolver 정책은 버전에 따라 결과 순서가 달라질 수 있다. 이를 `Node 17+는 항상 IPv6 우선`처럼 외우면 실제 환경 차이를 놓친다.

정확한 질문은 다음과 같다.

```text
Node가 localhost에서 먼저 선택한 주소
        =
상대 Process가 실제 Listen하는 주소인가?
```

IPv4와 IPv6를 직접 호출하면 가설을 확인할 수 있다.

```bash
curl -v http://127.0.0.1:8080/
curl -g -v 'http://[::1]:8080/'
```

`127.0.0.1`은 성공하고 `::1`은 거부된다면 IPv4에서만 listen 중인 server에 IPv6로 연결한 것이다.

## 5. Proxy target이 실패하는 경우

Backend가 IPv4 loopback만 사용하도록 설계됐다면 Proxy target도 같은 주소를 명시한다.

```javascript
proxy: {
  '/api': {
    target: 'http://127.0.0.1:8080',
    changeOrigin: true,
  },
}
```

특정 application 전체에서 IPv4를 먼저 시도해야 한다면 Node의 DNS 결과 정책을 정할 수도 있다.

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npm start
```

이 설정은 Process 전체의 name resolution에 영향을 준다. 특정 Proxy 하나만 문제라면 target 주소를 명시하는 방식의 영향 범위가 더 작다.

IPv6에서도 Backend에 접근해야 한다면 Proxy를 IPv4로 고정하기보다 Backend의 Bind 정책을 수정한다.

## 6. Dev Server의 listen이 실패하는 경우

webpack-dev-server가 IPv4 loopback에서만 열리도록 의도했다면 Bind 주소를 명시할 수 있다.

```javascript
module.exports = {
  devServer: {
    host: '127.0.0.1',
    port: 9060,
  },
};
```

LAN 접근이나 IPv6가 필요하다면 더 넓은 주소가 맞을 수 있다. 핵심은 특정 주소를 기본값으로 외우는 것이 아니라 필요한 listener 범위를 명시하는 것이다.

BrowserSync 계열에서는 화면에 표시할 host와 실제 socket을 열 주소가 별도 옵션일 수 있다.

```javascript
new BrowserSyncPlugin({
  host: '127.0.0.1',
  listen: '127.0.0.1',
  port: 9000,
});
```

옵션의 정확한 의미는 사용하는 BrowserSync version과 wrapper에서 확인한다.

```text
광고하거나 Browser에 보여줄 Host
        ≠
실제로 Socket을 Bind할 Address
```

## 7. AggregateError 안쪽을 확인한다

오류를 잡을 수 있는 위치에서 하위 오류를 출력한다.

```javascript
if (error && Array.isArray(error.errors)) {
  error.errors.forEach((item, index) => {
    console.error(`errors[${index}]`, item);
  });
}
```

로그에서 마지막으로 성공한 단계를 기준으로 범위를 좁힌다.

```text
Compile 완료 전 실패
→ Bundler와 Source 확인

Dev Server URL 출력 전 실패
→ Dev Server의 Bind와 Port 확인

Dev Server는 열렸고 BrowserSync 시작 중 실패
→ BrowserSync의 별도 Listen과 Port Scan 확인
```

## 진단 순서

```text
1. Outbound Proxy 실패인가, Inbound Listen 실패인가?
2. ECONNREFUSED인가, HTTP/CORS 오류인가?
3. 실제 socket error code는 무엇인가?
4. 원하는 Address와 Port에 누가 Listen하는가?
5. localhost는 어떤 주소와 순서로 해석되는가?
6. IPv4와 IPv6를 직접 호출하면 각각 어떤가?
7. Proxy Target·DNS 정책·Server Bind 중 어느 층을 고칠 것인가?
8. 변경 후 실제 Listener와 연결 결과를 다시 확인한다
```

## 정리

```text
localhost
→ 이름

127.0.0.1
→ IPv4 loopback

::1
→ IPv6 loopback
```

Node 버전 변경은 숨어 있던 주소 불일치를 드러내는 계기일 수 있다. 최종 원인은 버전명이 아니라 **선택된 연결 주소와 실제 listener의 불일치**에서 확인한다.
