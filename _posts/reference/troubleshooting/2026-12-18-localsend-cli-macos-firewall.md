---
title: "LocalSend CLI에서 Mac으로만 전송이 안 될 때: macOS 방화벽 확인"
description: "Mac에서 휴대폰으로는 전송되지만 반대 방향만 TLS 오류가 날 때, CLI의 수신 상태와 macOS 방화벽을 확인한 사례다."
date: 2026-12-18 00:00:00 +0900
categories: [macos, "트러블슈팅"]
tags: [localsend, firewall, tls, troubleshooting]
---

Homebrew로 설치한 `localsend-cli` 1.19.1에서 **Mac → 휴대폰은 정상인데, 휴대폰 → Mac은 `TLS handshake` 오류**로 실패했다. 이 사례에서는 macOS 방화벽에서 `localsend-cli`의 들어오는 연결을 허용한 뒤 휴대폰 앱에서 Mac으로 전송할 수 있었다.

## 보내기가 성공해도 받기가 된다는 뜻은 아니다

LocalSend는 받는 기기가 서버를 열고 보내는 기기가 먼저 연결한다. Mac에서 보낼 때는 Mac이 나가는 연결을 시작하지만, 반대 방향에서는 휴대폰이 Mac의 수신 포트에 접속한다. 따라서 Mac에서 보내기가 된다는 사실만으로 Mac이 외부 연결을 받을 수 있다고 판단할 수 없다. `TLS handshake` 오류 역시 연결을 맺지 못했다는 단서이지, 그 자체로 인증서가 잘못됐다는 증거는 아니다.

## CLI가 수신 중인지, 방화벽에서 허용하는지 확인한다

Mac에서 다른 LocalSend 인스턴스를 종료하고 `localsend-cli`만 실행한 뒤 확인했다. 아래 명령은 기본 포트 `53317`을 사용한다. 포트를 변경했다면 실행 화면에 표시된 포트로 바꾼다.

```sh
lsof -nP -iTCP:53317 -sTCP:LISTEN
/usr/libexec/ApplicationFirewall/socketfilterfw --getappblocked "$(realpath "$(command -v localsend-cli)")"
```

첫 명령으로 CLI가 포트를 열고 있음을 확인했다. 두 번째 명령은 Homebrew 심볼릭 링크가 가리키는 실제 실행 파일의 방화벽 상태를 조회한다. 이때 `Incoming connection ... is blocked.`가 출력됐다. 브라우저 수신 모드를 잠깐 켜서 비교했을 때도 Mac 자체의 `127.0.0.1`에서는 `HTTP 200`이었지만, Mac의 Wi-Fi 주소로는 응답을 받지 못했다. 로컬 주소에서 페이지가 열린다는 사실은 휴대폰에서도 열린다는 뜻이 아니다.

## 방화벽에서 CLI만 허용하고 앱 전송으로 다시 확인한다

1. **시스템 설정 → 네트워크 → 방화벽 → 옵션**에서 `localsend-cli`의 **들어오는 연결 허용**을 선택한다. 방화벽 전체를 끄거나 LocalSend의 암호화를 끌 필요는 없다.
2. 위 조회 명령을 다시 실행해 `Incoming connection ... is permitted.`가 표시되는지 확인한다.
3. 브라우저 수신 모드를 켰다면 끄고, 휴대폰의 LocalSend 앱에서 Mac을 선택해 파일을 다시 보낸다. 실제로 수신 요청이 뜨고 파일이 저장되는지 확인한다.

허용 후 이 환경에서는 **휴대폰 앱 → Mac CLI 전송이 성공했다.** 반면 휴대폰 브라우저에서 Mac의 Wi-Fi 주소로 여는 수신 페이지는 여전히 열리지 않았다. 해당 주소의 연결 경로는 확인하지 못했으므로, 브라우저 접속 실패까지 같은 원인으로 보지는 않는다.

일반 송수신과 브라우저 수신의 조작법은 [LocalSend 치트시트](../../cheatsheets/2026-12-18-localsend-reference.md)를 참고한다.
