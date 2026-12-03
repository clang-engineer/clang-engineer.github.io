---
title       : "원격 Vim과 로컬 tmux, Ctrl-hjkl은 누가 가져가야 할까"
description : "SSH 안의 Vim에서는 NERDTree 이동 키가 로컬과 다르게 동작했다. tmux가 키를 먼저 받는 경계와 두 우선순위의 대가를 비교하고 로컬 pane 이동을 남긴 이유를 기록한다."
date        : 2026-12-03 00:00:00 +0900
categories  : [reference, "도구 평가"]
tags        : [tmux, vim-tmux-navigator, ssh, xxh, vim, neovim]
pin         : false
hidden      : false
---

로컬 tmux에서 Vim의 파일 탐색 창(NERDTree)과 편집 창, 옆 pane을 `Ctrl+h/j/k/l`로 오가던 손버릇이 원격 접속 안에서는 끊겼다. SSH/xxh pane에서 같은 키를 누르면 원격 Vim의 창 대신 **로컬 tmux pane**이 바뀌었다. 플러그인이 원격에 없어서 생긴 문제라고 단정하기 전에, 키를 누가 먼저 받는지 봐야 했다.

결론은 원격 Vim에 키를 전부 넘기지 않는 것이었다. 원격 Vim 안에서는 `Ctrl+w`를 **누르고 놓은 뒤** `h/j/k/l`을 누르고, `Ctrl+h/j/k/l`은 원격 pane과 다른 로컬 pane을 오가는 데 남겨뒀다. 두 동작을 하나의 키로 동시에 얻을 수는 없었다.

## SSH를 통과하기 전에 로컬 tmux가 키를 본다

[vim-tmux-navigator](https://github.com/christoomey/vim-tmux-navigator)는 Vim/Neovim 창과 tmux pane 사이에 같은 방향키를 제공한다. tmux 쪽 바인딩은 현재 pane에서 Vim 프로세스를 찾으면 키를 에디터에 보내고, 아니면 tmux의 `select-pane`을 실행한다. 에디터 쪽 플러그인만 설치해서 되는 기능이 아니다. 플러그인 선택과 설치는 [tmux 플러그인 비교 글](../../tmux/2026-07-11-tmux-plugins-beyond-essentials.md)에 따로 정리했다.

SSH/xxh pane에서 로컬 tmux가 보는 프로세스는 원격 Vim이 아니라 **로컬의 SSH 클라이언트**다. 원격 Vim이 NERDTree를 열었는지, 어느 창의 끝에 도달했는지를 로컬 tmux의 일반적인 프로세스 검사만으로 알 수 없다. 이 구성에서는 SSH를 Vim으로 분류하지 않으므로 `Ctrl+h/j/k/l`을 누르면 SSH 너머로 보내는 대신 로컬 pane을 선택한다.

```text
키 입력 → 로컬 tmux → SSH/xxh pane → 원격 Vim
              ├─ 키를 소비해 로컬 pane 선택
              └─ 키를 전달해 원격 Vim에서 처리
```

이는 `Ctrl+w`의 제약과는 다르다. Vim/Neovim의 기본 창 이동 명령은 `Ctrl+w` 다음 `h/j/k/l`이다. **동시 입력이 아니라 순차 입력**이며, 로컬 tmux가 `Ctrl+w`를 가로채지 않는 이 구성에서는 SSH를 거쳐 원격 Vim까지 전달된다. 원격에서 명령이 안 된다고 느낀 첫 이유도 두 키를 동시에 누른 데 있었다. 먼저 순서대로 눌러 동작을 확인하는 편이 설정을 고치는 것보다 빠르다.

## 어느 쪽을 우선할까

| SSH/xxh pane의 `Ctrl+h/j/k/l` | 원격 Vim 창 이동 | 원격 pane에서 로컬 pane으로 이동 |
|---|---|---|
| 로컬 tmux 우선 (선택) | `Ctrl+w` 다음 `h/j/k/l` | `Ctrl+h/j/k/l` 그대로 |
| 원격 터미널 우선 | 원격 Vim의 `Ctrl+h/j/k/l` 매핑 사용 | tmux prefix 다음 방향키 등 별도 조작 |

원격 터미널 우선도 가능한 설정이다. 예를 들어 tmux 플러그인의 Vim 프로세스 판별 패턴에 `ssh`/`sshpass`를 포함시키면, 로컬 tmux는 해당 pane에서 방향키를 소비하지 않고 원격으로 보낸다. 단, **원격 Vim에 실제 `Ctrl+h/j/k/l` 매핑이 있어야** Vim 창 이동으로 이어진다. SSH 접속 중 원격 셸에 있을 때도 같은 키가 전달되므로, 그 키만으로 로컬 pane 밖으로 나올 수 없다. 완전히 갇히는 것은 아니다. tmux의 prefix 뒤 방향키로 로컬 pane을 선택할 수 있다.

이 설정도 잠시 시험했다가 되돌렸다. 원격 Vim의 탐색 창과 편집 창을 같은 키로 옮기는 편의보다, 원격 pane에서 로컬 pane으로 **즉시 빠져나오는 경로**가 더 중요했기 때문이다. 원격 Vim 안의 창 이동에는 이미 기본 명령이 있다. 반면 그 키를 SSH에 넘기면 로컬 pane 이동에는 매번 다른 조작이 필요하다. 어느 선택이 절대적으로 옳다는 뜻은 아니다. 원격 Vim 안에서 보내는 시간이 훨씬 길다면 반대 선택이 나을 수 있다.

## 내 구성의 경계

로컬 tmux의 `@vim_navigator_pattern`에서는 SSH를 Vim으로 취급하지 않고, 로컬 Vim 프로세스만 인식한다. fzf도 Vim으로 분류하지 않아 picker 안에서 `Ctrl+h/j/k/l`을 누르면 로컬 pane을 이동한다. 격리한 tmux 테스트에서는 `ssh`/`sshpass`라는 이름의 로컬 입력 수신 프로세스, fzf, Vim에 대한 키 전달·pane 이동을 확인했다. **실제 원격 호스트에 접속한 검증은 아니므로**, 원격 에디터의 매핑까지 이 테스트가 보장한다고 해석하지 않는다.

따라서 내 키 사용법은 두 경계를 나눈다. **로컬 pane 사이**는 `Ctrl+h/j/k/l`, **원격 Vim의 NERDTree ↔ 편집 창**은 `Ctrl+w` 다음 `h/j/k/l`. 원격 Vim에 같은 키를 억지로 관통시키기보다, 키를 먼저 받을 수밖에 없는 로컬 tmux의 위치를 인정한 선택이다. tmux의 다른 `Ctrl+l` 충돌(설정 로드 순서·반복 바인딩)은 이 SSH 경계 문제와 별개다. 창 전환 직후에만 키가 씹힌다면 [repeat 바인딩 사례](../troubleshooting/2026-07-14-repeat-pane-navigation.md)를 참고한다.
