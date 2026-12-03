---
title       : git reflog로 사라진 커밋·브랜치 복구하기
description : "reset·rebase·브랜치 삭제 뒤 보이지 않게 된 커밋을 reflog에서 찾고, 먼저 안전한 브랜치로 보존한 뒤 필요한 상태를 복구하는 절차를 정리한다."
date        : 2025-10-03 12:46:15 +0900
updated     : 2026-11-16 12:00:00 +0900
categories  : [git, "커밋·히스토리"]
tags        : [git, reflog, recovery, how-to]
pin         : false
hidden      : false
redirect_from:
  - /posts/git/2025-10-03-restore/
---

`git reset`, `rebase`, 브랜치 삭제 뒤 원하는 commit이 일반 `git log`에서 보이지 않아도 바로 사라진 것은 아닐 수 있다. Git은 로컬 reference와 `HEAD`가 이동한 기록을 **reflog**에 남기므로, 아직 정리되지 않은 commit을 찾아 다시 reference를 붙일 수 있다.

이 글의 목표는:

```text
사라진 Commit 찾기
   ↓
안전한 이름으로 먼저 보존
   ↓
필요하면 Branch/HEAD 복구
   ↓
결과 확인
```

순서로 복구하는 것이다.

> reflog는 로컬 저장소의 reference 이동 기록이다. 영구 백업이 아니며 시간이 지나 Git의 정리 대상이 되면 해당 object를 복구하지 못할 수 있다.

## 1. 먼저 현재 작업을 보호한다

복구 과정에서 바로 `reset --hard`부터 실행하지 않는다. 현재 working tree에 필요한 변경이 있다면 먼저 commit, stash 또는 별도 복사로 보존한다.

```bash
git status
```

특히 `reset --hard`는 현재 working tree와 index를 대상 commit 상태로 맞추므로 **복구하려던 commit과 무관한 현재 변경까지 잃을 수 있다.**

## 2. reflog에서 원하는 시점을 찾는다

```bash
git reflog
```

예를 들어 reset이나 rebase 전의 HEAD 이동 기록에서 원하는 commit SHA를 찾는다.

```text
현재 HEAD
   ↑
reflog
   ├─ reset 전 위치
   ├─ rebase 전 위치
   └─ 이전 checkout 위치
```

reflog의 목적은 파일 내용을 직접 복원하는 것이 아니라 **예전에 reference가 가리켰던 commit을 다시 찾는 것**이다.

## 3. 찾은 Commit을 먼저 Branch로 보존한다

원하는 SHA를 찾았다면 바로 현재 브랜치를 강제로 이동시키기보다 임시 브랜치를 하나 만들어 commit에 이름을 붙이는 방법이 안전하다.

```bash
git branch recovery-work <commit-sha>
```

확인:

```bash
git log --oneline --decorate recovery-work -n 10
```

이제 해당 commit은 `recovery-work`라는 reference가 가리키므로 이후 복구 방법을 천천히 선택할 수 있다.

```text
reflog에서 발견한 Commit
        ↓
git branch recovery-work
        ↓
명시적인 Reference로 보존
```

## 4. 삭제된 Branch를 다시 만들기

삭제된 브랜치의 마지막 commit을 찾았다면 원하는 이름으로 다시 branch를 만들면 된다.

```bash
git switch -c <branch-name> <commit-sha>
```

기존 Git 버전에서는:

```bash
git checkout -b <branch-name> <commit-sha>
```

도 사용할 수 있다.

브랜치 삭제는 보통 commit object 자체를 즉시 삭제하는 것이 아니라 **그 commit을 가리키던 branch reference를 제거하는 것**이므로, commit이 남아 있는 동안 새 reference를 붙이면 복구된다.

## 5. 현재 Branch 자체를 과거 상태로 되돌려야 한다면

현재 브랜치를 해당 commit으로 실제 이동시키는 것이 목적이라면, 현재 작업을 보호하고 recovery branch까지 만든 뒤 실행한다.

```bash
git reset --hard <commit-sha>
```

관계는 다음과 같다.

```text
현재 Branch
    ↓ reset --hard
과거 Commit으로 Reference 이동
    +
Index / Working Tree도 그 상태로 맞춤
```

따라서 단순히 "사라진 commit을 다시 보고 싶다"는 목적이라면 `reset --hard`가 첫 선택일 필요는 없다. **먼저 branch를 붙여 보존하고, 현재 branch까지 이동해야 할 때만 reset을 선택한다.**

## 6. 특정 파일의 과거 History를 찾는 경우

문제가 "브랜치가 사라졌다"가 아니라 특정 파일이 언제 삭제·변경됐는지 찾는 것이라면 전체 reference 복구와 목적이 다르다.

```bash
git log --all --full-history -- <path-to-file>
```

이 명령으로 모든 접근 가능한 branch/reference의 history에서 해당 파일 변경을 추적할 수 있다.

원하는 commit을 찾은 뒤 파일 하나만 복원하려면 전체 branch를 reset하기보다 해당 commit의 파일을 현재 working tree로 가져오는 방법을 고려한다.

```bash
git restore --source=<commit-sha> -- <path-to-file>
```

## 7. 복구 결과 확인

브랜치를 복구했다면:

```bash
git log --oneline --decorate --graph -n 20
```

현재 상태는:

```bash
git status
```

로 확인한다.

원하는 commit이 새 branch나 현재 branch에서 정상적으로 reachable한지 확인한 뒤 불필요한 임시 recovery branch를 정리한다.

## 원격 브랜치가 잘못 이동했다면 — 로컬 복구와 다른 판단

위 절차는 **로컬** ref를 되찾는 이야기다. 누군가 원격 `main`의 tip을 잘못 옮겼다면 `origin/main`은 마지막으로 관측한 **로컬 원격 추적 ref**일 뿐, 서버의 현재 `main`과 같다고 단정할 수 없다. 먼저 쓰기 없이 원격 tip을 확인하고, 로컬 원격 추적 reflog에 과거 tip이 남았는지 본다.

```sh
git status --short --branch
git ls-remote --heads origin main
git reflog show --date=iso refs/remotes/origin/main
git show --no-patch --format=fuller <candidate-sha>
git rev-list --left-right --count <remote-tip-sha>...<candidate-sha>
git log --oneline --left-right <remote-tip-sha>...<candidate-sha>
git branch rescue-remote-main <candidate-sha>
```

`git ls-remote`는 서버의 현재 값을 조회하지만 로컬 `origin/main`을 갱신하지 않는다. 반면 `refs/remotes/origin/main`의 reflog는 **이 clone이 관측한 이동 기록**이므로, 다른 clone만 옛 tip을 본 경우 후보가 없을 수 있다. 커밋 작성자·목록·diff와 양쪽 이력의 관계를 확인하고 복구 후보에 안전 브랜치를 먼저 붙인다.

`rev-list --left-right --count A...B`가 `0 N`이면 현재 원격 tip `A`가 후보 `B`의 조상이므로 일반 `git push origin <candidate-sha>:refs/heads/main`으로 **fast-forward** 복구를 우선 시도한다. 양쪽 숫자가 모두 양수라면 diverged 상태다. 다른 사람의 커밋을 덮어쓰지 말고 이력을 병합·재적용할지 합의한다. 이력 재작성 외에 방법이 없고 권한·승인을 받은 경우에만, `git ls-remote`로 다시 읽은 정확한 tip을 예상값으로 고정한 `--force-with-lease=refs/heads/main:<expected-sha>`를 검토한다. lease도 이력 보존을 대신하지 않는다.

push 후에는 `git ls-remote --heads origin main`으로 서버를 확인하고, 로컬 추적 ref가 필요하면 `git fetch origin`으로 갱신한 다음 로컬 브랜치를 안전하게 동기화한다. **push만으로 `origin/main`이 언제나 갱신된다고 가정하지 않는다.** [Git push 공식 문서](https://git-scm.com/docs/git-push), [Git reflog 공식 문서](https://git-scm.com/docs/git-reflog).

## 정리

reflog 복구의 핵심은 `reset --hard` 명령 자체가 아니다.

```text
Reference가 이동했다
   ↓
reflog에서 이전 Commit을 찾는다
   ↓
새 Branch로 먼저 보존한다
   ↓
목적에 따라
├─ 삭제 Branch 재생성
├─ 현재 Branch reset
└─ 특정 파일만 restore
```

**먼저 commit을 다시 reachable하게 만든 뒤 어떤 상태를 복구할지 선택하는 것**이 가장 안전한 접근이다.
