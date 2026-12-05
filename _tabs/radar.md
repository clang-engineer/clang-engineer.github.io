---
layout: page
icon: fas fa-satellite-dish
order: 3
title: Radar
navigation: radar
page_class: radar-page
---

현재 공부 중인 기술 바깥의 흐름을 놓치지 않기 위한 기술 탐색 창구다.

여기서는 깊게 공부하지 않는다. 새로운 기술·도구·개발 흐름을 발견하고, 반복해서 눈에 들어오는 대상이 생기면 그때 Roadmap이나 별도 글로 Zoom-in한다.

<style>
.radar-facts {
  display: flex;
  flex-wrap: wrap;
  gap: .3rem .75rem;
  padding: .55rem .9rem .75rem;
  color: var(--text-muted-color);
  font-size: .75rem;
  line-height: 1.45;
}
.radar-facts a {
  color: var(--text-muted-color);
  text-decoration: underline;
  text-decoration-color: var(--main-border-color);
  text-underline-offset: 2px;
}
.radar-facts a:hover, .radar-facts a:focus-visible { color: var(--link-color); }
.radar-facts a:focus-visible { outline: 2px solid var(--link-color); outline-offset: 2px; }
.radar-section-heading {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: .35rem .85rem;
  margin: 0 0 .8rem;
}
.radar-section-heading h2 {
  margin: 0 !important;
  font-size: 1.2rem !important;
  font-weight: 650;
}
.radar-section-heading span {
  color: var(--text-muted-color);
  font-size: .8rem;
}
.tech-radar-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: .8rem;
  margin: 0 0 2.25rem;
}
.tech-radar-entry {
  display: flex;
  flex-direction: column;
  min-width: 0;
  border: 1px solid var(--main-border-color);
  border-radius: .65rem;
  background: var(--card-bg, var(--main-bg));
}
.tech-radar-card {
  display: flex;
  align-items: flex-start;
  flex: 1;
  gap: .8rem;
  min-width: 0;
  padding: 1rem .9rem .35rem;
  border: 0 !important;
  color: var(--text-color) !important;
  text-decoration: none !important;
}
.tech-radar-entry:hover, .tech-radar-entry:focus-within {
  border-color: var(--link-color);
}
.tech-radar-card:hover, .tech-radar-card:focus-visible { text-decoration: none !important; }
.tech-radar-card:focus-visible, .radar-source:focus-visible {
  outline: 2px solid var(--link-color);
  outline-offset: 2px;
  border-radius: .5rem;
}
.tech-radar-card .tech-radar-logo {
  display: block;
  width: 36px;
  height: 36px;
  flex: 0 0 36px;
  border: 1px solid var(--main-border-color);
  border-radius: .45rem;
  background-color: #fff;
  background-size: 24px 24px;
  background-position: center;
  background-repeat: no-repeat;
}
.tech-radar-card > div { min-width: 0; }
.tech-radar-card strong {
  display: block;
  margin-bottom: .25rem;
  font-size: .98rem;
  line-height: 1.4;
  font-weight: 650;
}
.tech-radar-card span:not(.tech-radar-logo) {
  display: block;
  color: var(--text-muted-color);
  font-size: .83rem;
  line-height: 1.55;
}
.radar-discovery {
  margin-top: .5rem;
  padding-top: 1.75rem;
  border-top: 1px solid var(--main-border-color);
}
.radar-discovery > p {
  max-width: 48rem;
  margin: 0 0 1.4rem;
  color: var(--text-muted-color);
  font-size: .88rem;
  line-height: 1.7;
}
.radar-discovery-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}
.radar-source-group {
  min-width: 0;
  padding: 1.1rem;
  border: 1px solid var(--main-border-color);
  border-radius: .65rem;
}
.radar-source-group h3 {
  margin: 0 0 .6rem !important;
  color: var(--text-color);
  font-size: .95rem !important;
  font-weight: 650;
}
.radar-source-entry { border-top: 1px solid var(--main-border-color); }
.radar-source {
  display: flex;
  gap: .7rem;
  position: relative;
  padding: .75rem 1.25rem .15rem 0;
  border: 0 !important;
  color: var(--text-color) !important;
  text-decoration: none !important;
}
.radar-source::after {
  content: '↗';
  position: absolute;
  top: .75rem;
  right: 0;
  color: var(--text-muted-color);
}
.radar-source:hover strong, .radar-source:focus-visible strong { color: var(--link-color); }
.radar-source strong {
  display: block;
  margin-bottom: .15rem;
  font-size: .88rem;
  font-weight: 650;
}
.radar-source span {
  display: block;
  color: var(--text-muted-color);
  font-size: .8rem;
  line-height: 1.5;
}
.radar-source .radar-source-logo {
  display: block;
  width: 32px;
  height: 32px;
  flex: 0 0 32px;
  border: 1px solid var(--main-border-color);
  border-radius: .4rem;
  background-color: #fff;
  background-position: center;
  background-repeat: no-repeat;
  background-size: 23px 23px;
}
.radar-source .radar-source-copy { min-width: 0; }
.radar-source-entry .radar-facts { padding: .25rem 0 .65rem 2.7rem; }
.radar-discovery .radar-method {
  margin: 1rem 0 0;
  font-size: .78rem;
}
.radar-principle {
  margin-top: 1.5rem;
  padding: .85rem 1rem;
  border-left: 2px solid var(--main-border-color);
  color: var(--text-muted-color);
  font-size: .85rem;
  line-height: 1.6;
}
.radar-principle strong { color: var(--text-color); }
@media (max-width: 700px) {
  .radar-discovery-grid { grid-template-columns: 1fr; }
}
@media (max-width: 600px) {
  .tech-radar-grid { grid-template-columns: 1fr; gap: .6rem; }
}
</style>

<div class="radar-section-heading"><h2 id="global">Global</h2><span>해외 오픈소스와 개발 커뮤니티</span></div>

<div class="tech-radar-grid">
  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://github.com/trending" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://github.com/favicon.ico');" aria-hidden="true"></span>
      <div><strong>GitHub Trending</strong><span>새로 뜨는 오픈소스 프로젝트와 개발 도구 발견</span></div>
    </a>
    <div class="radar-facts"><a href="https://github.blog/news-insights/company-news/explore-what-is-trending-on-github/">GitHub 운영 · 2013 개설</a></div>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://news.ycombinator.com/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://news.ycombinator.com/favicon.ico');" aria-hidden="true"></span>
      <div><strong>Hacker News</strong><span>개발자 커뮤니티의 기술 뉴스와 논쟁 확인</span></div>
    </a>
    <div class="radar-facts"><a href="https://paulgraham.com/hackernews.html">Y Combinator · 2007 개설</a></div>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://www.reddit.com/r/programming/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://www.google.com/s2/favicons?domain_url=https://www.reddit.com&sz=64');" aria-hidden="true"></span>
      <div><strong>Reddit · r/programming</strong><span>프로그래밍 전반의 개발 뉴스와 기술 토론을 폭넓게 탐색</span></div>
    </a>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://lobste.rs/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://lobste.rs/favicon.ico');" aria-hidden="true"></span>
      <div><strong>Lobsters</strong><span>시스템·언어·오픈소스 중심의 밀도 높은 기술 글</span></div>
    </a>
    <div class="radar-facts"><a href="https://lobste.rs/s/slfdci/one_dozen_lobsters">2012 개설</a><a href="https://lobste.rs/s/slfdci/one_dozen_lobsters">2024 가입자 17,217명</a></div>
  </div>
</div>

<div class="radar-section-heading"><h2 id="korea">Korea</h2><span>국내 개발 뉴스와 엔지니어링 사례</span></div>

<div class="tech-radar-grid">
  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://news.hada.io/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://news.hada.io/favicon.ico');" aria-hidden="true"></span>
      <div><strong>GeekNews</strong><span>개발·오픈소스·신기술을 빠르게 발견하는 국내 커뮤니티</span></div>
    </a>
    <div class="radar-facts"><a href="https://news.hada.io/blog/geeknews_3year">xguru 운영 · 2019 개설</a><a href="https://news.hada.io/blog/geeknews_3year">2022 뉴스레터 구독 4,901명</a></div>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://okky.kr/community" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://www.google.com/s2/favicons?domain_url=https://okky.kr&sz=64');" aria-hidden="true"></span>
      <div><strong>OKKY</strong><span>국내 개발자들의 기술 Q&amp;A와 경험 공유, 커뮤니티 토론</span></div>
    </a>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://devday.kr/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://www.google.com/s2/favicons?domain_url=https://devday.kr&sz=64');" aria-hidden="true"></span>
      <div><strong>DevDay</strong><span>국내외 기술 블로그를 한곳에서 보는 통합 큐레이션</span></div>
    </a>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://d2.naver.com/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://d2.naver.com/favicon.ico');" aria-hidden="true"></span>
      <div><strong>NAVER D2</strong><span>Frontend·Backend·AI 등 실제 엔지니어링 사례</span></div>
    </a>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://toss.tech/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://www.google.com/s2/favicons?domain_url=https://toss.tech&sz=64');" aria-hidden="true"></span>
      <div><strong>Toss Tech</strong><span>제품·서버·데이터·AI를 아우르는 실무 기술 글</span></div>
    </a>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://techblog.woowahan.com/" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://techblog.woowahan.com/favicon.ico');" aria-hidden="true"></span>
      <div><strong>우아한형제들 기술블로그</strong><span>서비스 아키텍처와 운영 문제 해결 사례</span></div>
    </a>
    <div class="radar-facts"><a href="https://techblog.woowahan.com/2495/">2016 개설</a></div>
  </div>

  <div class="tech-radar-entry">
    <a class="tech-radar-card" href="https://medium.com/daangn" target="_blank" rel="noopener noreferrer">
      <span class="tech-radar-logo" style="background-image: url('https://medium.com/favicon.ico');" aria-hidden="true"></span>
      <div><strong>당근 테크</strong><span>Engineering·AI/ML·Data 분야의 실제 적용 경험</span></div>
    </a>
    <div class="radar-facts"><a href="https://medium.com/daangn">팔로워 약 4,600명 · 2026.12</a></div>
  </div>
</div>

<section class="radar-discovery" aria-labelledby="discovery-sources">
  <div class="radar-section-heading"><h2 id="discovery-sources">Discovery Sources</h2><span>도구와 프로젝트를 찾는 참고 자료</span></div>
  <p>아래 목록은 참고용이며, 별도로 표시한 후보도 아직 자동 수집에 연결하지 않았다. 실제 랭킹은 <a href="{{ '/rankings/' | relative_url }}">Rankings</a>에서 확인한다.</p>

  <div class="radar-discovery-grid">
    {% for group in site.data.radar_discovery %}
    <section class="radar-source-group" aria-labelledby="radar-group-{{ forloop.index }}">
      <h3 id="radar-group-{{ forloop.index }}">{{ group.name | escape }}</h3>
      {% for source in group.items %}
      <div class="radar-source-entry">
        <a class="radar-source" href="{{ source.url | escape }}" target="_blank" rel="noopener noreferrer">
          <span class="radar-source-logo" style="background-image: url('{{ source.icon_url | relative_url | escape }}');" aria-hidden="true"></span>
          <span class="radar-source-copy"><strong>{{ source.name | escape }}</strong><span>{{ source.description | escape }}</span></span>
        </a>
        {% if source.facts %}
        <div class="radar-facts">
          {% for fact in source.facts %}
          <a href="{{ fact.url | escape }}">{{ fact.label | escape }}</a>
          {% endfor %}
        </div>
        {% endif %}
      </div>
      {% endfor %}
    </section>
    {% endfor %}
  </div>

  <p class="radar-method">작은 글씨는 공개 자료의 확인 시점·활동 지표다. 월 순방문 수는 운영자 발표치이며, 별점·구독자·이용자 수와 비교할 수 없다. 공개 자료가 없는 출처에는 수치를 붙이지 않았다.</p>

  <aside class="radar-principle"><strong>사용 원칙</strong> · 여기서 발견한 기술을 바로 공부 목록에 넣지 않는다. 여러 경로에서 반복해서 보이거나 현재 문제와 연결될 때만 다음 탐색 대상으로 올린다.</aside>
</section>
