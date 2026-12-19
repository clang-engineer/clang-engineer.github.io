---
layout: page
icon: fas fa-bookmark
title: Reading
permalink: /reading/
hidden: true
navigation: radar
page_class: radar-page reading-page
---

다시 찾아볼 가치가 있는 기술 글을 선별해 소개합니다.

{% assign entries = site.reading | sort: 'added_date' | reverse %}
{% assign groups = entries | group_by: 'category' | sort: 'name' %}
<div class="reading-filter" hidden>
  <label for="reading-category">분야</label>
  <select id="reading-category" class="form-select form-select-sm">
    <option value="">전체</option>
    {% for group in groups %}
    <option value="{{ group.name | escape }}">{{ group.name | escape }}</option>
    {% endfor %}
  </select>
</div>
<div class="reading-list">
  {% for entry in entries %}
  <article class="reading-entry" data-category="{{ entry.category | escape }}">
    <div class="reading-meta">
      <time datetime="{{ entry.added_date | escape }}">{{ entry.added_date | escape }}</time>
      <span>{{ entry.category | escape }}</span>
    </div>
    <h2><a href="{{ entry.source_url | escape }}" target="_blank" rel="noopener noreferrer">{{ entry.title | escape }} <i class="fas fa-external-link-alt" aria-hidden="true"></i></a></h2>
    <div class="reading-source">{{ entry.source_author | escape }} · 원문 {{ entry.published_date | escape }}</div>
    <div class="reading-summary">{{ entry.content | markdownify }}</div>
    <div class="reading-tags">
      {% for tag in entry.tags %}<span>{{ tag | escape }}</span>{% endfor %}
    </div>
  </article>
  {% endfor %}
</div>

<style>
.reading-filter { display:flex; align-items:center; gap:.6rem; margin:1rem 0; max-width:19rem; font-size:.85rem; }
.reading-filter[hidden], .reading-entry[hidden] { display:none; }
.reading-list { margin:1rem 0 2rem; }
.reading-entry { padding:1.2rem 0; border-bottom:1px solid var(--main-border-color); }
.reading-entry h2 { font-size:1.15rem !important; margin:.3rem 0 !important; }
.reading-entry h2 i { font-size:.7em; color:var(--text-muted-color); }
.reading-meta, .reading-source, .reading-tags { color:var(--text-muted-color); font-size:.8rem; }
.reading-meta, .reading-tags { display:flex; flex-wrap:wrap; gap:.35rem .8rem; }
.reading-summary { margin:.6rem 0; line-height:1.65; font-size:.95rem; }
.reading-summary p:last-child { margin-bottom:0; }
</style>
<script>
(() => {
  const select = document.getElementById('reading-category');
  if (!select) return;
  const entries = document.querySelectorAll('.reading-entry');
  if (select.options.length > 2) select.parentElement.hidden = false;
  select.addEventListener('change', () => {
    entries.forEach(entry => {
      entry.hidden = Boolean(select.value && entry.dataset.category !== select.value);
    });
  });
})();
</script>
