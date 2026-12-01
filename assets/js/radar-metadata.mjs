// Host-owned translation from Radar snapshots to reference-explorer display metadata.
export function radarMetadata(model, snapshot, iconUrl) {
  const index = new Map();
  for (const category of snapshot?.categories || []) {
    if (category.source !== 'github') continue;
    for (const item of category.items || []) {
      if (typeof item.id !== 'string' || !Number.isFinite(item.stars) || item.stars < 0) continue;
      const key = item.id.toLowerCase();
      if (!index.has(key) || (item.pushedAt || '') > (index.get(key).pushedAt || '')) index.set(key,item);
    }
  }
  const records = new Map();
  const date = value => typeof value === 'string' ? value.slice(0,10) : '—';
  for (const [id, tool] of model.tools) {
    // Official repository links only: unrelated references must not supply popularity.
    const repo = (tool.official || []).map(link => /^https:\/\/github\.com\/([\w.-]+\/[\w.-]+)\/?(?:[?#].*)?$/i.exec(link.url || '')?.[1]).find(Boolean)?.replace(/\.git$/i,'').toLowerCase();
    const item = index.get(repo);
    if (!item) continue;
    const detail = [{label:'생성',value:date(item.createdAt)},{label:'Radar 스냅샷',value:date(snapshot.updatedAt)}];
    if (Number.isFinite(item.periods?.['30'])) detail.push({label:'30일 변화',value:(item.periods['30']>0?'+':'')+item.periods['30']});
    records.set(id,{value:item.stars,label:'Stars',source:'GitHub',url:'https://github.com/'+repo,iconUrl,date:item.pushedAt,dateLabel:'최근 Push',detail,preserve:repo.startsWith('clang-engineer/')});
  }
  return records;
}
