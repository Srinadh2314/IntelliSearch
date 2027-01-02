let words = [];
let wordSet = new Set();
function distanceWithin(a, b, limit) {
  if (Math.abs(a.length - b.length) > limit) return limit + 1;
  let previous = Array.from({length: b.length + 1}, (_, i) => i);
  let current = new Array(b.length + 1);
  for (let i = 1; i <= a.length; i++) {
    current[0] = i;
    let minimum = i;
    for (let j = 1; j <= b.length; j++) {
      current[j] = Math.min(current[j-1] + 1, previous[j] + 1, previous[j-1] + (a[i-1] === b[j-1] ? 0 : 1));
      minimum = Math.min(minimum, current[j]);
    }
    if (minimum > limit) return limit + 1;
    [previous, current] = [current, previous];
  }
  return previous[b.length];
}
self.onmessage = async ({data}) => {
  if (data.type === 'init') {
    try {
      const response = await fetch(new URL('../data/english_words.txt', self.location.href));
      if (!response.ok) throw new Error('Dictionary could not be loaded.');
      const content = await response.text();
      wordSet = new Set(content.split(/\r?\n/).map(word => word.trim().toLowerCase()).filter(Boolean));
      words = Array.from(wordSet).sort();
      self.postMessage({type:'ready', count:words.length});
    } catch (error) {
      self.postMessage({type:'error', message:error.message});
    }
  } else if (data.type === 'browse') {
    const prefix = String(data.prefix || '').trim().toLowerCase();
    const pageSize = 24;
    const filtered = prefix ? words.filter(word => word.startsWith(prefix)) : words;
    const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
    const page = Math.max(0, Math.min(pages - 1, Number(data.page) || 0));
    self.postMessage({type:'browse', prefix, page, pages, total:filtered.length,
      words:filtered.slice(page * pageSize, (page + 1) * pageSize)});
  } else if (data.type === 'search') {
    const query = data.query.toLowerCase();
    const limit = query.length < 5 ? 2 : 3;
    const matches = [];
    const start = performance.now();
    const compare = (a,b) => a.distance - b.distance || (a.word < b.word ? -1 : a.word > b.word ? 1 : 0);
    for (const word of words) {
      const cutoff = matches.length === 6 ? Math.min(limit, matches[5].distance) : limit;
      if (Math.abs(word.length - query.length) > cutoff) continue;
      const distance = distanceWithin(query, word, cutoff);
      if (distance > cutoff) continue;
      const candidate = {word, distance};
      if (matches.length === 6 && compare(candidate, matches[5]) >= 0) continue;
      matches.push(candidate);
      matches.sort(compare);
      if (matches.length > 6) matches.pop();
    }
    self.postMessage({type:'results', query, exact:wordSet.has(query), matches:matches.slice(0, 6), elapsed:performance.now()-start});
  }
};



