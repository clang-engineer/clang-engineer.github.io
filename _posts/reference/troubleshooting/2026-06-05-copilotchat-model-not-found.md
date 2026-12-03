---
title       : "CopilotChat.nvim Model not found — Auto 선택부터 Business 정책 진단까지"
description : "CopilotChat.nvim이 모델을 찾지 못할 때 기본 모델 변경과 Copilot Business 조직 정책을 구분하고, 모델 목록과 원본 응답을 확인해 해결하는 순서를 정리한다."
date        : 2026-06-05 10:00:00 +0900
updated     : 2026-12-03 18:30:00 +0900
categories  : [troubleshooting, "neovim"]
tags        : [neovim, lazyvim, copilotchat, copilot, debugging]
pin         : false
hidden      : false
redirect_from:
  - /posts/neovim/copilotchat-model-not-found/
  - /posts/neovim/copilotchat-copilot-business-model-not-found/
  - /posts/reference/troubleshooting/2026-06-17-copilot-business-model/
---

CopilotChat.nvim에서 `Model not found`가 발생하는 원인은 하나가 아니다. 플러그인의 기본 모델만 현재 Copilot 플랜과 맞지 않을 수도 있고, Copilot Business 조직 정책이 클라이언트에서 선택할 모델을 모두 숨겼을 수도 있다.

```text
Model not found
   ↓
모델 선택 화면에 사용 가능한 모델이 있는가?
├─ 있다 → Auto 또는 노출된 모델 선택
└─ 없다 → 개인 기능 설정과 Business 조직 정책 확인
             ↓
          원본 /models 응답과 플러그인 필터 비교
```

## 증상

대표적인 오류는 다음과 같다.

```text
Model not found: gpt-4.1
Model not found: gpt-5-mini
Resolved model not found:
```

마지막 오류처럼 콜론 뒤가 비어 있다면 `Auto`가 실제 모델로 해석되지 못한 상태일 수 있다.

## 1. 먼저 Auto 또는 노출된 모델을 선택한다

플러그인 업데이트로 기본 모델이 바뀌었지만 현재 Copilot 플랜에서 그 모델을 지원하지 않는 경우가 있다. 이때는 CopilotChat을 한 번 열어 플러그인을 로드한 뒤 모델 선택 명령을 실행한다.

```vim
:CopilotChatModels
```

목록에 `Auto`나 사용 가능한 모델이 나타나면 이를 선택한다. 같은 선택 화면은 다음 명령으로도 열 수 있다.

```vim
:lua require("CopilotChat").select_model()
```

LazyVim에서 `:CopilotChatModels`가 처음에는 없는 명령처럼 보일 수 있다. CopilotChat.nvim이 지연 로딩되기 때문이므로 `:CopilotChat`을 먼저 실행한 뒤 다시 확인한다.

## 2. 모델 목록이 비어 있으면 정책 문제를 확인한다

`Auto`를 선택해도 `Resolved model not found:`가 나오거나 모델 목록에 선택 가능한 항목이 없다면 단순한 기본값 문제와 다르다.

확인했던 Copilot Business 사례에서는 `/models` 응답에 여러 채팅 모델이 있었지만 모든 항목의 `model_picker_enabled`가 `false`였다. 당시 CopilotChat.nvim은 다음 조건을 만족한 모델만 선택 목록에 포함했다.

```lua
return model.capabilities.type == "chat" and model.model_picker_enabled
```

따라서 원본 응답에 모델이 있어도 필터를 통과한 항목은 0개가 된다. 모든 Business 구독이 같은 응답을 준다는 뜻은 아니며, 조직의 Copilot Models 정책과 사용자별 기능 설정에 따라 결과가 달라질 수 있다.

확인 순서는 다음과 같다.

1. 개인 GitHub Copilot 기능 설정에서 사용할 모델이 비활성화되어 있지 않은지 확인한다.
2. Business 조직 관리자에게 Copilot Models 정책과 허용 모델을 확인해 달라고 요청한다.
3. 정책상 허용된 모델이 있는데 CopilotChat만 목록을 비우면 플러그인의 모델 목록과 원본 `/models` 응답을 비교한다.
4. 재현 환경과 민감정보를 제거한 응답 필드를 upstream issue에 전달한다.

## 3. 플러그인 필터와 원본 응답을 비교한다

에러 문구만으로는 기본값, 플러그인 필터, 서버 정책 중 어느 단계에서 모델이 사라졌는지 알기 어렵다.

```text
Copilot /models 응답
        ↓
Provider가 Chat 모델을 필터링
        ↓
CopilotChat 모델 목록
        ↓
Auto 또는 명시한 Model ID 해석
```

다음 순서로 범위를 좁힌다.

1. 플러그인 소스에서 오류 문구를 검색해 실패 위치를 찾는다.
2. CopilotChat의 모델 선택 화면이나 런타임 API로 필터링 이후 목록을 확인한다.
3. Provider가 받은 원본 `/models` 응답을 확인한다.
4. 원본에는 있지만 목록에서 사라진 모델의 필드를 필터 조건과 대조한다.

지연 로딩된 플러그인을 Headless Neovim에서 조사하려면 필요한 플러그인을 먼저 강제로 로드한다.

```sh
nvim --headless \
  -c 'Lazy! load CopilotChat.nvim plenary.nvim' \
  -c 'luafile /tmp/dump-copilot-models.lua' \
  -c 'qa!'
```

비동기 API를 호출하는 조사 스크립트라면 요청이 끝나기 전에 Neovim이 종료되지 않도록 대기 처리도 필요하다.

## 4. 비슷한 사례와 변경 이력을 찾는다

업스트림에 같은 증상이 있는지 먼저 검색하면 로컬 패치가 필요한 문제인지, 이미 알려진 정책·호환성 문제인지 판단하기 쉽다.

```sh
gh issue list --repo <owner>/<repo> --search '<keyword>' --state all
gh issue view <number> --repo <owner>/<repo>
```

특정 필터가 언제 추가되거나 제거됐는지는 문자열의 변경 이력으로 확인할 수 있다.

```sh
cd ~/.local/share/nvim/lazy/<plugin>
git log --oneline --all -S '<symbol>' -- <path>
git show <commit> -- <path>
```

이 과정은 현재 동작이 단순 실수인지, 여러 사용 환경 사이의 Trade-off를 반영한 것인지 구분하는 데 도움이 된다.

## 5. 정책 필드를 로컬에서 바꾸지 않는다

Provider 함수나 HTTP 응답을 가로채 `model_picker_enabled = false`를 `true`로 바꾸면 목록을 강제로 만들 수는 있다. 그러나 이 방식은 다음 문제를 만든다.

- 조직이 의도한 모델 선택 정책을 우회한다.
- 목록에 나타난 모델의 실제 요청 권한을 보장하지 않는다.
- 플러그인 내부 구현과 전역 함수에 결합된다.
- 플러그인 업데이트 뒤 다시 깨질 수 있다.

응답 가로채기는 원인을 확인하는 일시적인 조사 수단으로만 사용한다. 최종 해결은 개인 기능 설정, 조직 정책 또는 upstream의 정식 지원에서 찾아야 한다.

## 정리

```text
목록에 모델이 있다
→ Auto 또는 실제 노출된 모델 선택

목록이 비어 있다
→ 개인 설정과 Business 조직 정책 확인

정책상 허용됐는데 플러그인에서만 사라진다
→ 원본 응답과 Provider 필터 비교 후 upstream에 재현 정보 전달
```

같은 `Model not found`라도 기본 모델 불일치와 조직 정책 문제는 해결 주체가 다르다. 먼저 모델이 어느 단계에서 사라졌는지 확인하면 불필요한 로컬 패치를 피할 수 있다.

## 참고

- [CopilotChat.nvim](https://github.com/CopilotC-Nvim/CopilotChat.nvim)
- [GitHub Copilot 기능 설정](https://github.com/settings/copilot/features)
