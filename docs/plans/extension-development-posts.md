# 확장 개발 문서 정비 계획

상태: 계획 (미구현)

## 목적
도구별 확장 개발 지식을 공통 태그로 연결하고 파일명 일관성을 확보한다. 폴더 깊이는 늘리지 않는다.

## 대상 및 파일명 후보
기존 날짜 접두사는 유지한다. 본문 검토 후 확정한다.

| 기존 파일명 (날짜 생략) | 후보 |
|---|---|
| yazi-plugin-development.md | 유지 |
| herdr-plugin-development.md | 신규: Manifest, 실행 모델, CLI/Socket API, Marketplace, spread-panes 사례 |
| tmux-plugin-authoring.md | tmux-plugin-development.md |
| vim-core-engine.md | neovim-core-architecture.md (본문 범위 확인 후) |
| neovim-buffer-window-extmark.md | 유지 |
| neovim-plugin-distribution.md | 유지 |
| neovim-plugin-vimdoc-panvimdoc.md | neovim-plugin-documentation.md |
| xxh-portable-remote-shell.md | 유지 |

## 분류 원칙
- 기존 디렉터리와 카테고리 유지. 별도 탭이나 하위 폴더 추가 금지.
- 확장 API, 실행 모델, 직접 구현, 패키징·배포를 주로 다루는 글에 extension-development 태그 추가. 단순 사용법·추천·일반 아키텍처 글에는 강제하지 않는다.
- 파일명은 날짜-도구명-핵심주제.md. 유사 주제에만 architecture, plugin-development, plugin-distribution, plugin-documentation, configuration, integration 등의 어휘를 일관되게 사용한다.
- Vim/Neovim, tmux, Yazi, Fish/Zsh, XXH, Pi/OpenCode 관련 글을 추가 조사하되 실제 개발 내용이 있는 글만 포함한다.
- 중복 글은 병합 검토. 불필요한 새 글 생성 금지.

## 허브 문서
- 기존 개발자 도구의 확장 생태계 글을 거시적 허브로 유지하고, 도구별 확장 개발 글을 연결한다.
- Herdr 개발 글도 기존 분야 카테고리에 배치하고 `extension-development` 태그를 사용한다.

## 실행 순서
1. 기존 작성 규칙과 전체 관련 글의 본문, front matter, 링크를 조사한다.
2. 대상과 변경 파일명 및 태그를 확정한다.
3. Jekyll permalink 설정과 기존 공개 URL을 확인하고 필요한 경우 기존 permalink 또는 검증된 redirect 방식으로 보존한다.
4. 파일명 변경과 내부 상대 링크, post_url, 로드맵 및 인덱스 참조를 함께 수정한다.
5. Jekyll 빌드, 링크 및 태그 페이지 검증을 수행한다. 기존 URL 접근 가능 여부를 확인한다.
6. 변경사항을 검토하고 일괄 커밋한다.

## 완료 기준
폴더 깊이 증가 없음, 관련 글의 공통 태그 탐색 가능, 파일명과 내용 일치, 깨진 내부 링크 및 공개 URL 회귀 없음. 실제 정비와 검증은 아직 수행하지 않았다.
