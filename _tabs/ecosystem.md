---
layout: page
icon: fas fa-chart-bar
order: 4
title: Rankings
permalink: /rankings/
hidden: true
navigation: radar
page_class: radar-page rankings-page
redirect_from:
  - /ecosystem/
---

개발 도구와 플러그인을 분야별로 발견하고, **GitHub Stars 변화**를 비교합니다.

<ecosystem-rankings default-period="0" src="{{ '/data/rankings.json' | relative_url }}?v=20261125-plugin-framework-coverage"></ecosystem-rankings>

<script type="module" src="https://cdn.jsdelivr.net/gh/clang-engineer/ecosystem-rankings@5ff25c37f74bc2bebcc184d839dcced29dfd1bc0/viewer/element.js?v=20261123-ranking-skeleton"></script>

<dialog id="ranking-category-dialog" aria-labelledby="ranking-category-heading">
  <form method="dialog" class="ranking-picker-header">
    <h2 id="ranking-category-heading">랭킹 분야</h2>
    <button type="submit" autofocus>닫기</button>
  </form>
  <div class="ranking-picker-groups"></div>
</dialog>

<script type="module">
  const rankings = document.querySelector('ecosystem-rankings');
  const dialog = document.querySelector('#ranking-category-dialog');
  const groups = dialog.querySelector('.ranking-picker-groups');

  if (rankings && typeof dialog.showModal === 'function') {
    const layout = [
      ['터미널·셸', ['terminal-emulators', 'shell-environments', 'shell-prompts', 'terminal-multiplexers']],
      ['파일·코드 작업', ['cli-search-tools', 'terminal-file-managers', 'terminal-editors', 'git-tui']],
      ['개발·운영', ['cli-http-api-clients', 'cli-database-clients', 'terminal-system-monitors', 'container-tui']],
      ['환경·설정', ['package-managers', 'development-environment-managers', 'dotfiles-managers', 'declarative-system-managers']],
      ['셸 플러그인', ['shell-plugins', 'fish-plugins', 'zsh-plugins']],
      ['도구 확장', ['neovim-plugins', 'tmux-plugins', 'yazi-plugins', 'fzf-ecosystem', 'xxh-ecosystem']],
      ['화면·테마', ['developer-color-themes', 'terminal-effects', 'window-managers']],
      ['AI', ['ai-coding-agents', 'ai-agent-ecosystem']]
    ];
    const shellLabels = new Map([['shell-plugins', '통합 순위'], ['fish-plugins', 'Fish'], ['zsh-plugins', 'Zsh']]);

    function addGroup(title, options, selected) {
      if (!options.length) return;
      const section = document.createElement('section');
      const heading = document.createElement('h3');
      heading.textContent = title;
      const list = document.createElement('div');
      list.className = 'ranking-picker-items';
      for (const option of options) {
        const button = document.createElement('button');
        button.type = 'button';
        button.dataset.rankingCategory = option.value;
        button.textContent = shellLabels.get(option.value) ?? option.textContent;
        if (option.value === selected) {
          button.setAttribute('aria-current', 'true');
          button.setAttribute('autofocus', '');
        }
        list.append(button);
      }
      section.append(heading, list);
      groups.append(section);
    }

    function openPicker(select) {
      groups.replaceChildren();
      const remaining = new Map(Array.from(select.options, option => [option.value, option]));
      for (const [title, ids] of layout) {
        const options = [];
        for (const id of ids) {
          if (remaining.has(id)) {
            options.push(remaining.get(id));
            remaining.delete(id);
          }
        }
        addGroup(title, options, select.value);
      }
      addGroup('기타 분야', [...remaining.values()], select.value);
      dialog.showModal();
      groups.querySelector('[aria-current="true"]')?.focus();
    }

    function enhanceSelect() {
      const select = rankings.querySelector('select[data-category]');
      if (!select || select.parentElement.nextElementSibling?.matches('.ranking-picker-trigger')) return;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'ranking-picker-trigger';
      button.textContent = select.selectedOptions[0]?.textContent ?? '분야 선택';
      button.setAttribute('aria-haspopup', 'dialog');
      button.setAttribute('aria-controls', dialog.id);
      button.addEventListener('click', () => openPicker(select));
      const label = select.parentElement;
      label.insertAdjacentElement('afterend', button);
      select.hidden = true;
      label.hidden = true;
    }

    groups.addEventListener('click', event => {
      const button = event.target.closest('button[data-ranking-category]');
      const select = rankings.querySelector('select[data-category]');
      if (!button || !select) return;
      if (select.value !== button.dataset.rankingCategory) {
        select.value = button.dataset.rankingCategory;
        select.dispatchEvent(new Event('change', { bubbles: true }));
      }
      dialog.close();
    });

    dialog.addEventListener('close', () => {
      enhanceSelect();
      rankings.querySelector('.ranking-picker-trigger')?.focus();
    });

    new MutationObserver(enhanceSelect).observe(rankings, { childList: true, subtree: true });
    enhanceSelect();
  }
</script>

<style>
  .ranking-picker-trigger,
  #ranking-category-dialog button {
    padding: .45rem .65rem;
    border: 1px solid var(--main-border-color, #888);
    border-radius: .45rem;
    background: var(--main-bg, Canvas);
    color: var(--text-color, CanvasText);
    text-align: start;
  }
  ecosystem-rankings label[hidden] { display: none; }
  #ranking-category-dialog {
    width: min(45rem, calc(100% - 2rem));
    max-height: 85dvh;
    padding: 0;
    border: 1px solid var(--main-border-color, #888);
    border-radius: .75rem;
    background: var(--main-bg, Canvas);
    color: var(--text-color, CanvasText);
  }
  #ranking-category-dialog::backdrop { background: rgb(0 0 0 / 55%); }
  .ranking-picker-header {
    position: sticky;
    top: 0;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: .8rem 1rem;
    background: var(--main-bg, Canvas);
    border-bottom: 1px solid var(--main-border-color, #888);
  }
  .ranking-picker-header h2,
  .ranking-picker-groups h3 { margin: 0; font-size: 1rem; }
  .ranking-picker-groups {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
    padding: 1rem;
  }
  .ranking-picker-items { display: flex; flex-wrap: wrap; gap: .35rem; margin-top: .45rem; }
  #ranking-category-dialog button[aria-current="true"] {
    border-color: var(--link-color, #448aff);
    font-weight: 700;
  }
  .ranking-picker-trigger:focus-visible,
  #ranking-category-dialog button:focus-visible {
    outline: 2px solid var(--link-color, #448aff);
    outline-offset: 2px;
  }
  @media (max-width: 640px) {
    .ranking-picker-groups { grid-template-columns: 1fr; }
  }
</style>

<details class="ecosystem-about">
  <summary>랭킹 안내</summary>
  <p>GitHub Topic과 저장소 이름·설명 검색으로 프로젝트를 자동 발견하고, 공식·커뮤니티 목록에서 확인한 주요 저장소를 명시적 포함 목록으로 보완합니다. 목록 자체를 자동 동기화하는 방식은 아닙니다.</p>
  <p>플러그인 분야에는 해당 도구의 플러그인 매니저·설정 프레임워크도 포함합니다. 예를 들어 Oh My Fish와 Fisher는 Fish Plugins에, Oh My Zsh와 Prezto는 Zsh Plugins에 함께 표시합니다. Topic이나 설명에 “plugin”이 없어 검색에서 빠지는 주요 저장소는 포함 목록으로 보강하며, Shell Plugins와도 중복 노출될 수 있습니다. 순위에 포함된다는 것이 현재 유지보수나 설치를 권장한다는 뜻은 아닙니다.</p>
  <p>기존 분야와 Zsh Plugins, Fish Plugins, Yazi Plugins, fzf Ecosystem을 하나의 분야 선택 목록에서 탐색합니다. 같은 저장소는 관련 분야에 중복 노출될 수 있으며, 모음 저장소 안의 개별 플러그인에는 별도의 Stars를 부여하지 않습니다.</p>
  <p>Developer Color Themes는 여러 개발 도구에서 쓰이는 컬러 테마 프로젝트를 선별해 비교합니다. Stars는 저장소 전체의 수치이며, Catppuccin Latte 같은 개별 색상 변형의 인기도를 뜻하지 않습니다.</p>
  <p>주간·월간 순위는 수집된 과거 Stars와 비교하며, 기록이 부족하면 전체 누적 순위를 임시로 보여줍니다. 수집 범위와 최소 Stars 기준은 분야별로 다릅니다.</p>
  <p>Stars는 관심도 지표로, 품질이나 실제 사용량을 의미하지 않습니다. 검색 특성상 일부 프로젝트가 누락되거나 관련 없는 저장소가 포함될 수 있습니다.</p>
  <p><a href="https://github.com/clang-engineer/clang-engineer.github.io/blob/main/ecosystems.yml">수집 분야 설정</a> · <a href="https://github.com/clang-engineer/ecosystem-rankings">수집기 소스</a></p>
</details>

<style>
  .ecosystem-about {
    margin-top: 1.25rem;
    padding: .8rem 1rem;
    border: 1px solid var(--main-border-color);
    border-radius: .65rem;
    color: var(--text-muted-color);
    font-size: .86rem;
  }
  .ecosystem-about summary {
    cursor: pointer;
    color: var(--text-color);
    font-weight: 600;
  }
  .ecosystem-about[open] summary { margin-bottom: .75rem; }
  .ecosystem-about p { margin: .5rem 0; line-height: 1.65; }
  .ecosystem-about p:last-child { margin-bottom: 0; }
</style>
