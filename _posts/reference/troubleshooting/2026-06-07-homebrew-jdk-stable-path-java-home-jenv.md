---
title       : "Homebrew JDK 경로가 cleanup 뒤 깨질 때 — java_home과 jenv를 opt로 연결하기"
description : "Homebrew JDK의 버전별 Cellar 경로가 cleanup으로 사라질 때 macOS java_home과 jenv 등록이 각각 어떻게 깨지는지 구분하고, 안정적인 opt 경로로 복구한다."
date        : 2026-06-07 12:00:00 +0900
updated     : 2026-12-03 19:20:00 +0900
categories  : [troubleshooting, "macos"]
tags        : [macos, java, homebrew, jenv, troubleshooting]
pin         : false
hidden      : false
redirect_from:
  - /posts/etc/2026-06-07-homebrew-cleanup-java-symlink-broken/
  - /posts/etc/2026-07-08-jenv-homebrew-cellar-path-breakage/
  - /posts/reference/troubleshooting/2026-06-07-homebrew-java-symlink/
  - /posts/reference/troubleshooting/2026-07-08-jenv-homebrew-path/
---

Homebrew에는 JDK가 설치되어 있는데 `brew cleanup` 뒤 `/usr/libexec/java_home`이나 `jenv`가 해당 버전을 찾지 못할 수 있다. 두 증상의 공통 원인은 외부 registry가 Homebrew의 버전별 Cellar 경로를 직접 가리키는 데 있다.

```text
깨지기 쉬운 참조
외부 Registry
    ↓
$HOMEBREW_PREFIX/Cellar/openjdk@17/17.0.x/...
                                      ↑
                         upgrade와 cleanup으로 사라질 수 있음

안정적인 참조
외부 Registry
    ↓
$HOMEBREW_PREFIX/opt/openjdk@17
    ↓ Homebrew가 갱신
현재 Cellar Keg
```

macOS의 Java discovery와 jenv는 별도 registry이므로 어느 쪽이 깨졌는지 구분해서 복구한다.

## 1. Homebrew package가 실제로 있는지 확인한다

```bash
brew list --versions openjdk@17
brew list --versions openjdk@21
```

설치 경로는 다음처럼 확인한다.

```bash
brew --prefix openjdk@17
brew --prefix openjdk@21
```

예:

```text
/opt/homebrew/opt/openjdk@17
```

JDK bundle과 Java home은 각각 다음 위치에 있다.

```text
$(brew --prefix openjdk@17)/libexec/openjdk.jdk
$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home
```

## 2. 어떤 registry가 깨졌는지 구분한다

```text
/Library/Java/JavaVirtualMachines
        ↓
/usr/libexec/java_home
→ macOS가 발견하는 JDK

~/.jenv/versions
        ↓
jenv shim
→ jenv가 선택하는 JDK
```

### macOS discovery 확인

```bash
/usr/libexec/java_home -V
/usr/libexec/java_home -v 21
```

Homebrew에는 JDK가 있는데 여기에 나타나지 않으면 `/Library/Java/JavaVirtualMachines`의 link를 확인한다.

### jenv registry 확인

```bash
jenv versions
jenv doctor
```

프로젝트의 `.java-version`이 요구하는 버전이 목록에 없으면 `~/.jenv/versions`의 link를 확인한다.

```bash
for path in ~/.jenv/versions/*; do
  [ -e "$path" ] || echo "DANGLING: $path -> $(readlink "$path")"
done
```

## 3. 왜 Cellar 직접 참조가 깨지는가

Homebrew는 실제 package를 정확한 version이 포함된 Cellar 경로에 설치한다.

```text
$HOMEBREW_PREFIX/Cellar/openjdk@17/17.0.17/
$HOMEBREW_PREFIX/Cellar/openjdk@17/17.0.20.1/
```

외부 link가 `17.0.17`을 직접 가리킨 상태에서 다음 과정이 일어나면 dangling link가 된다.

```text
brew upgrade
   ↓
새 Keg 설치
   ↓
brew cleanup
   ↓
이전 Keg 삭제
   ↓
외부 Registry의 기존 Link가 끊어짐
```

`opt/openjdk@17`은 Homebrew가 현재 keg를 가리키도록 관리하는 안정 경로다. 외부 설정은 정확한 Cellar version보다 이 경로를 참조해야 한다.

## 4. macOS java_home 등록을 복구한다

현재 link를 확인한다.

```bash
ls -l /Library/Java/JavaVirtualMachines/
readlink /Library/Java/JavaVirtualMachines/openjdk-21.jdk
```

특정 Cellar version을 직접 가리키거나 link가 끊어졌다면 Homebrew의 안정 경로로 교체한다.

```bash
sudo ln -sfn \
  "$(brew --prefix openjdk@21)/libexec/openjdk.jdk" \
  /Library/Java/JavaVirtualMachines/openjdk-21.jdk
```

복구 결과를 확인한다.

```bash
/usr/libexec/java_home -V
/usr/libexec/java_home -v 21
"$(/usr/libexec/java_home -v 21)/bin/java" -version
```

## 5. jenv registry를 복구한다

깨진 version alias를 제거하고 Homebrew의 안정 경로를 다시 등록한다.

```bash
jenv remove 17 2>/dev/null || true
jenv add "$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home"
jenv rehash
```

여러 JDK를 관리한다면 반복할 수 있다.

```bash
for version in 11 17 21; do
  prefix="$(brew --prefix "openjdk@$version" 2>/dev/null || true)"
  java_home="$prefix/libexec/openjdk.jdk/Contents/Home"
  [ -x "$java_home/bin/java" ] && jenv add "$java_home"
done

jenv rehash
```

프로젝트에서 실제 선택 결과를 확인한다.

```bash
cd my-project
jenv version
java -version
which java
```

`which java`가 `~/.jenv/shims/java`를 가리키면 현재 shell에서 jenv shim을 사용하고 있다.

## 6. java_home은 정상인데 jenv만 실패할 수도 있다

macOS discovery와 jenv registry는 자동으로 동기화되지 않는다.

```text
/usr/libexec/java_home -v 17 성공
        +
jenv version 17 실패

→ jenv에 해당 JDK를 별도로 등록해야 함
```

반대로 jenv 초기화가 shell에 없으면 깨진 registry가 잠복할 수도 있다.

```text
jenv init 없음
→ system Java 직접 사용
→ 깨진 jenv link가 드러나지 않음

jenv init 활성화
→ shim이 version을 해석
→ 기존 dangling link가 드러남
```

따라서 shell이나 dotfiles 변경 직후 오류가 나타나도 그 변경이 JDK를 삭제했다고 단정하지 않는다.

## 7. JAVA_HOME도 Cellar version에 고정하지 않는다

다음처럼 정확한 Cellar version을 저장하면 같은 문제가 반복된다.

```text
JAVA_HOME=/opt/homebrew/Cellar/openjdk@21/21.0.10/...
```

macOS discovery를 사용한다면:

```bash
export JAVA_HOME="$(/usr/libexec/java_home -v 21)"
```

jenv를 사용한다면 `JAVA_HOME` 선택을 jenv에 맡긴다. 어느 방식을 쓰든 외부 설정에서 삭제될 수 있는 Cellar version을 직접 참조하지 않는 것이 핵심이다.

## 8. 새 Mac의 provisioning에 등록을 포함한다

Brewfile은 JDK와 jenv package를 설치하지만 jenv registry까지 자동으로 구성하지 않는다. 새 환경에서 같은 문제가 반복되지 않도록 bootstrap 단계에 안정 경로 등록을 넣을 수 있다.

```bash
if command -v jenv >/dev/null 2>&1; then
  for version in 11 17 21; do
    prefix="$(brew --prefix "openjdk@$version" 2>/dev/null || true)"
    java_home="$prefix/libexec/openjdk.jdk/Contents/Home"
    [ -x "$java_home/bin/java" ] && jenv add "$java_home" >/dev/null 2>&1 || true
  done
  jenv rehash >/dev/null 2>&1 || true
fi
```

## 진단 순서

```text
1. Homebrew에 JDK가 설치되어 있는가?
2. java_home과 jenv 중 어느 registry가 실패하는가?
3. 해당 link가 특정 Cellar version을 가리키는가?
4. macOS discovery는 opt의 JDK bundle로 다시 연결
5. jenv는 opt의 Contents/Home을 다시 등록
6. 실제 java binary와 shim 선택 결과 확인
```

## 정리

Homebrew의 Cellar는 실제 version별 package 저장소이고, `opt`는 현재 keg를 가리키는 안정적인 연결 계층이다. `java_home`과 `jenv`는 서로 다른 registry지만, 둘 다 외부 참조를 `opt`에 두면 minor upgrade와 cleanup에 덜 흔들린다.

## 참고

- [Homebrew Formula — openjdk@17](https://formulae.brew.sh/formula/openjdk@17)
- [Homebrew Formula — openjdk@21](https://formulae.brew.sh/formula/openjdk@21)
- [jenv](https://github.com/jenv/jenv)
