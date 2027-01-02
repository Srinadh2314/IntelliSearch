const byId = id => document.getElementById(id);
const searchInput = byId('searchInput');
const searchButton = byId('searchButton');
const results = byId('results');
const worker = new Worker('js/search-worker.js');
let ready = false;
let searching = false;
let currentPage = 0;
let pageCount = 1;
let browseRequest = 0;
let browseTimer;
let currentBrowseKey = '';
function readSaved(key, fallback) {
  try { return JSON.parse(localStorage.getItem('searchiq.' + key + '.v1')) ?? fallback; }
  catch { return fallback; }
}
function writeSaved(key, value) {
  try { localStorage.setItem('searchiq.' + key + '.v1', JSON.stringify(value)); } catch {}
}
function readWords(key, limit) {
  const value = readSaved(key, []);
  return Array.isArray(value) ? [...new Set(value.filter(x => typeof x === 'string'))].slice(0, limit) : [];
}
let historyWords = readWords('history', 8);
let favorites = readWords('favorites', 500);
const storedMetrics = readSaved('analytics', {});
let metrics = {
  total: Math.max(0, Number(storedMetrics.total) || 0),
  corrected: Math.max(0, Number(storedMetrics.corrected) || 0),
  duration: Math.max(0, Number(storedMetrics.duration) || 0)
};
function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
function actionButton(text, className, handler) {
  const button = element('button', className, text);
  button.type = 'button';
  button.addEventListener('click', handler);
  return button;
}
const activity = readSaved('activity', []);
let activityTimeline = Array.isArray(activity) ? activity.filter(x => x && typeof x.query === 'string' && Number.isFinite(x.at)).slice(0, 50) : [];
const events = readSaved('events', []);
let searchEvents = Array.isArray(events) ? events.filter(x => x && Number.isFinite(x.at) && Number.isFinite(x.elapsed)).slice(0, 2000) : [];
let trendMetric = 'count';
function formatTime(timestamp) {
  return new Intl.DateTimeFormat(undefined, {month:'short', day:'numeric', hour:'numeric', minute:'2-digit'}).format(new Date(timestamp));
}
function renderHistory() {
  const list = byId('historyList');
  list.replaceChildren();
  byId('historyMessage').hidden = activityTimeline.length > 0 || historyWords.length > 0;
  byId('clearHistory').disabled = activityTimeline.length === 0 && historyWords.length === 0;
  const items = activityTimeline.length ? activityTimeline.slice(0, 20) : historyWords.map(query => ({query}));
  items.forEach(item => {
    const li = element('li', 'timeline-item');
    const button = actionButton('', 'timeline-button', () => visitWord(item.query));
    const title = element('strong', '', item.query);
    const detail = element('small', '', item.at
      ? formatTime(item.at) + ' · ' + (item.exact ? 'Exact match' : item.result ? 'Suggested: ' + item.result : 'No close matches')
      : 'Earlier search');
    button.append(title, detail);
    li.append(button);
    list.append(li);
  });
}
function recordActivity(data) {
  const at = Date.now();
  activityTimeline = [{query:data.query, at, exact:data.exact, result:data.matches[0]?.word || ''}, ...activityTimeline].slice(0, 50);
  searchEvents = [{at, exact:data.exact, elapsed:Math.max(0, data.elapsed)}, ...searchEvents].slice(0, 2000);
  writeSaved('activity', activityTimeline);
  writeSaved('events', searchEvents);
}
function renderMetrics() {
  byId('metricSearches').textContent = metrics.total.toLocaleString();
  byId('metricRate').textContent = metrics.total ? Math.round(metrics.corrected / metrics.total * 100) + '%' : '—';
  byId('metricTime').textContent = metrics.total ? Math.max(1, Math.round(metrics.duration / metrics.total)) + ' ms' : '—';
  byId('resetAnalytics').disabled = !metrics.total;
}
function favoriteButton(word) {
  const saved = favorites.includes(word);
  const button = actionButton(saved ? '★' : '☆', 'star-button' + (saved ? ' selected' : ''), () => {
    favorites = favorites.includes(word) ? favorites.filter(item => item !== word) : [word, ...favorites].slice(0, 500);
    writeSaved('favorites', favorites);
    renderFavorites();
    document.querySelectorAll('.star-button').forEach(node => {
      if (node.dataset.word === word) updateStar(node, word);
    });
  });
  button.dataset.word = word;
  updateStar(button, word);
  return button;
}
function updateStar(button, word) {
  const saved = favorites.includes(word);
  button.textContent = saved ? '★' : '☆';
  button.classList.toggle('selected', saved);
  button.setAttribute('aria-pressed', String(saved));
  button.setAttribute('aria-label', (saved ? 'Remove favorite ' : 'Favorite ') + word);
  button.title = saved ? 'Remove favorite' : 'Save favorite';
}
function renderFavorites() {
  const list = byId('favoritesList');
  list.replaceChildren();
  byId('favoritesEmpty').hidden = favorites.length > 0;
  favorites.forEach(word => list.append(wordCard(word)));
}
function wordCard(word) {
  const card = element('div', 'word-card');
  card.append(actionButton(word, 'word-link', () => visitWord(word)), favoriteButton(word));
  return card;
}
function visitWord(word) {
  byId('search-section').scrollIntoView({behavior:'smooth', block:'start'});
  runSearch(word);
}
function showMessage(title, message) {
  results.replaceChildren(element('h3', '', title), element('p', '', message));
}
// Align the input and suggestion with Levenshtein edits to mark changed characters.
function highlightedPair(input, target) {
  const a = Array.from(input), b = Array.from(target);
  const matrix = Array.from({length:a.length + 1}, (_, i) => Array(b.length + 1).fill(0));
  for (let i = 0; i <= a.length; i++) matrix[i][0] = i;
  for (let j = 0; j <= b.length; j++) matrix[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) {
    matrix[i][j] = Math.min(matrix[i-1][j] + 1, matrix[i][j-1] + 1, matrix[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
  }
  const edits = [];
  let i = a.length, j = b.length;
  while (i || j) {
    if (i && j && matrix[i][j] === matrix[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1)) {
      edits.push({a:a[i-1], b:b[j-1], changed:a[i-1] !== b[j-1]}); i--; j--;
    } else if (i && matrix[i][j] === matrix[i-1][j] + 1) {
      edits.push({a:a[i-1], b:'', changed:true}); i--;
    } else {
      edits.push({a:'', b:b[j-1], changed:true}); j--;
    }
  }
  const original = element('span', 'original-word');
  const corrected = element('strong', 'corrected-word');
  edits.reverse().forEach(edit => {
    if (edit.a) original.append(element('span', edit.changed ? 'removed' : '', edit.a));
    if (edit.b) corrected.append(element('span', edit.changed ? 'changed' : '', edit.b));
  });
  return {original, corrected};
}
function runSearch(value) {
  const query = value.trim().toLowerCase().slice(0, 64);
  if (!query || !ready || searching) return;
  searching = true;
  searchInput.value = query;
  searchButton.disabled = true;
  results.classList.add('loading');
  showMessage('Searching…', 'Checking the local dictionary.');
  worker.postMessage({type:'search', query});
}
function renderResults(data) {
  const heading = element('h3', '', data.exact ? 'Word found in dictionary' : 'Closest matches');
  const description = element('p', '', data.matches.length
    ? 'Results for “' + data.query + '” · ' + Math.max(1, Math.round(data.elapsed)) + ' ms'
    : 'No close matches found. Try a different spelling.');
  const list = element('div', 'suggestions');
  data.matches.forEach(match => {
    const row = element('div', 'suggestion-item');
    const pair = highlightedPair(data.query, match.word);
    const select = actionButton('', 'suggestion-select', () => runSearch(match.word));
    const words = element('span', 'comparison');
    if (match.distance) {
      words.append(pair.original, element('span', 'comparison-arrow', '→'), pair.corrected);
    } else words.append(pair.corrected);
    select.append(words, element('small', 'distance', match.distance ? 'Edit distance ' + match.distance : 'Exact match'));
    row.append(select, favoriteButton(match.word));
    list.append(row);
  });
  results.replaceChildren(heading, description, list);
  recordActivity(data);
  historyWords = [data.query, ...historyWords.filter(x => x !== data.query)].slice(0, 8);
  writeSaved('history', historyWords);
  renderHistory();
  metrics.total++;
  if (!data.exact) metrics.corrected++;
  metrics.duration += data.elapsed;
  writeSaved('analytics', metrics);
  renderMetrics();
  renderTrend();
}
function browse() {
  if (!ready) return;
  const prefix = byId('dictionaryFilter').value.trim().toLowerCase();
  currentBrowseKey = prefix + '\n' + currentPage;
  worker.postMessage({type:'browse', prefix, page:currentPage});
}
function renderBrowse(data) {
  if (data.prefix !== byId('dictionaryFilter').value.trim().toLowerCase() || data.prefix + '\n' + data.page !== currentBrowseKey) return;
  currentPage = data.page;
  pageCount = data.pages;
  const list = byId('dictionaryList');
  list.replaceChildren();
  data.words.forEach(word => list.append(wordCard(word)));
  if (!data.total) list.append(element('p', 'history-empty', 'No words match this prefix.'));
  byId('pageInfo').textContent = data.total
    ? 'Page ' + (data.page + 1).toLocaleString() + ' of ' + data.pages.toLocaleString() + ' · ' + data.total.toLocaleString() + ' words'
    : '0 words';
  byId('prevPage').disabled = currentPage === 0;
  byId('nextPage').disabled = currentPage >= pageCount - 1;
}
worker.onmessage = ({data}) => {
  if (data.type === 'ready') {
    ready = true;
    byId('totalWords').textContent = data.count.toLocaleString();
    byId('status').className = 'status ready';
    byId('statusText').textContent = 'Dictionary ready';
    searchButton.disabled = false;
    browse();
  } else if (data.type === 'results') {
    renderResults(data);
    searching = false;
    searchButton.disabled = false;
    results.classList.remove('loading');
  } else if (data.type === 'browse') renderBrowse(data);
  else if (data.type === 'error') fail(data.message);
};
function fail(message) {
  ready = false;
  byId('status').className = 'status error';
  byId('statusText').textContent = 'Dictionary unavailable';
  searchButton.disabled = true;
  results.classList.remove('loading');
  showMessage('Dictionary unavailable', message);
  byId('pageInfo').textContent = 'Unavailable';
}
worker.onerror = () => fail('Please refresh the page to try again.');
searchButton.disabled = true;
byId('prevPage').disabled = byId('nextPage').disabled = true;
worker.postMessage({type:'init'});
byId('searchForm').addEventListener('submit', event => { event.preventDefault(); runSearch(searchInput.value); });
document.querySelectorAll('[data-query]').forEach(button => button.addEventListener('click', () => runSearch(button.dataset.query)));
byId('clearHistory').addEventListener('click', () => { historyWords = []; activityTimeline = []; writeSaved('history', historyWords); writeSaved('activity', activityTimeline); renderHistory(); });
byId('resetAnalytics').addEventListener('click', () => {
  metrics = {total:0, corrected:0, duration:0};
  searchEvents = [];
  writeSaved('events', searchEvents);
  writeSaved('analytics', metrics);
  renderMetrics();
  renderTrend();
});
byId('dictionaryFilter').addEventListener('input', () => {
  currentPage = 0;
  clearTimeout(browseTimer);
  browseTimer = setTimeout(browse, 180);
});
byId('prevPage').addEventListener('click', () => { if (currentPage > 0) { currentPage--; browse(); } });
byId('nextPage').addEventListener('click', () => { if (currentPage < pageCount - 1) { currentPage++; browse(); } });
const benchmarkData = [
  {name:'Naive', time:1.532436, words:89140},
  {name:'Optimized', time:0.480685, words:56839}
];
function renderChart(metric) {
  const chart = byId('benchmark');
  chart.replaceChildren();
  const maximum = Math.max(...benchmarkData.map(item => item[metric]));
  benchmarkData.forEach(item => {
    const row = element('div', 'chart-row');
    const label = element('div', 'bar-label');
    label.append(element('span', '', item.name), element('strong', '', metric === 'time' ? item.time.toFixed(3) + ' s' : item.words.toLocaleString()));
    const track = element('div', 'bar-track');
    const fill = element('div', 'bar-fill' + (item.name === 'Optimized' ? ' optimized' : ''));
    fill.style.width = (item[metric] / maximum * 100) + '%';
    track.append(fill); row.append(label, track); chart.append(row);
  });
  byId('chartInsight').textContent = metric === 'time'
    ? '3.19× faster in the recorded run'
    : '36.2% fewer words checked in the recorded run';
  document.querySelectorAll('[data-metric]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.metric === metric)));
}
document.querySelectorAll('[data-metric]').forEach(button => button.addEventListener('click', () => renderChart(button.dataset.metric)));
const toggle = byId('menuToggle');
const backdrop = byId('menuBackdrop');
function setMenu(open) {
  document.body.classList.toggle('menu-open', open);
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  backdrop.hidden = !open;
  byId('dashboard').inert = open;
  if (open) byId('menuClose').focus();
}
toggle.addEventListener('click', () => setMenu(!document.body.classList.contains('menu-open')));
backdrop.addEventListener('click', () => { setMenu(false); toggle.focus(); });
byId('menuClose').addEventListener('click', () => { setMenu(false); toggle.focus(); });
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && document.body.classList.contains('menu-open')) { setMenu(false); toggle.focus(); }
  if (event.key === 'Tab' && document.body.classList.contains('menu-open')) {
    const items = [...byId('sidebar').querySelectorAll('button, a[href]')];
    const first = items[0], last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  }
});
window.matchMedia('(min-width: 761px)').addEventListener('change', event => { if (event.matches) setMenu(false); });
function updateNavigation() {
  const hash = location.hash || '#dashboard';
  document.querySelectorAll('.nav-link').forEach(link => {
    const active = link.getAttribute('href') === hash;
    link.classList.toggle('active', active);
    if (active) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');
  });
}
document.querySelectorAll('.nav-link').forEach(link => link.addEventListener('click', () => setMenu(false)));
window.addEventListener('hashchange', updateNavigation);
renderHistory(); renderFavorites(); renderMetrics(); renderChart('time'); updateNavigation();



 document.querySelector('.brand').addEventListener('click', () => setMenu(false));



function svgNode(tag, attrs = {}) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, String(value)));
  return node;
}
function renderTrend() {
  const container = byId('trendChart');
  const range = Number(byId('trendRange').value);
  const now = new Date();
  const buckets = [];
  if (range === 1) {
    const midnight = new Date(now); midnight.setHours(0,0,0,0);
    for (let hour = 0; hour < 24; hour++) {
      const start = new Date(midnight); start.setHours(hour);
      const end = new Date(midnight); end.setHours(hour + 1);
      buckets.push({start:+start, end:+end, label:String(hour).padStart(2,'0') + ':00', events:[]});
    }
  } else {
    for (let days = range - 1; days >= 0; days--) {
      const start = new Date(now); start.setHours(0,0,0,0); start.setDate(start.getDate() - days);
      const end = new Date(start); end.setDate(end.getDate() + 1);
      buckets.push({start:+start, end:+end, label:start.toLocaleDateString(undefined,{month:'short',day:'numeric'}), events:[]});
    }
  }
  searchEvents.forEach(event => {
    const bucket = buckets.find(item => event.at >= item.start && event.at < item.end);
    if (bucket) bucket.events.push(event);
  });
  const value = bucket => {
    if (trendMetric === 'count') return bucket.events.length;
    if (!bucket.events.length) return 0;
    if (trendMetric === 'rate') return bucket.events.filter(event => !event.exact).length / bucket.events.length * 100;
    return bucket.events.reduce((sum, event) => sum + event.elapsed, 0) / bucket.events.length;
  };
  const values = buckets.map(value);
  const maximum = trendMetric === 'rate' ? 100 : Math.max(3, ...values);
  const unit = trendMetric === 'rate' ? '%' : trendMetric === 'time' ? ' ms' : '';
  const display = n => Math.round(n).toLocaleString() + unit;
  const svg = svgNode('svg', {viewBox:'0 0 640 185', role:'img', 'aria-label':'Search trend chart, ' + trendMetric});
  for (let i = 0; i <= 3; i++) {
    const y = 12 + i * 43;
    svg.append(svgNode('line',{x1:55,y1:y,x2:625,y2:y,class:'chart-gridline'}));
    const label = svgNode('text',{x:47,y:y+4,'text-anchor':'end',class:'chart-label'});
    label.textContent = display(maximum * (1 - i/3)); svg.append(label);
  }
  const points = values.map((v,i) => [55 + i * 570 / (values.length - 1), 141 - v / maximum * 129]);
  const path = points.map(([x,y],i) => (i ? 'L' : 'M') + x.toFixed(2) + ' ' + y.toFixed(2)).join(' ');
  const defs = svgNode('defs');
  const gradient = svgNode('linearGradient',{id:'trendGradient',x1:'0',y1:'0',x2:'0',y2:'1'});
  gradient.append(svgNode('stop',{offset:'0%','stop-color':'#43ad80','stop-opacity':'.35'}),
    svgNode('stop',{offset:'100%','stop-color':'#43ad80','stop-opacity':'.02'}));
  defs.append(gradient); svg.append(defs);
  if (buckets.some(bucket => bucket.events.length)) {
    if (trendMetric === 'count') {
      svg.append(svgNode('path',{d:path + ' L625 141 L55 141 Z',fill:'url(#trendGradient)'}));
      svg.append(svgNode('path',{d:path,fill:'none',class:'trend-line','stroke-linecap':'round','stroke-linejoin':'round'}));
    } else {
      let segment = '';
      points.forEach(([x,y],i) => {
        if (!buckets[i].events.length) { segment = ''; return; }
        const previousHasData = i > 0 && buckets[i-1].events.length;
        segment = (previousHasData ? 'L' : 'M') + x.toFixed(2) + ' ' + y.toFixed(2);
        if (previousHasData) {
          const [px,py] = points[i-1];
          svg.append(svgNode('path',{d:'M' + px + ' ' + py + ' ' + segment,fill:'none',class:'trend-line','stroke-linecap':'round'}));
        }
      });
    }
  }
  const readout = element('div','chart-readout', buckets.some(b => b.events.length)
    ? 'Select a point to inspect its value.' : 'No searches in this period yet.');
  readout.setAttribute('aria-live','polite');
  points.forEach(([x,y],i) => {
    if (buckets[i].events.length) {
      const dot = svgNode('circle',{cx:x,cy:y,r:5,class:'trend-dot',tabindex:0,role:'button',
        'aria-label':buckets[i].label + ': ' + display(values[i])});
      const inspect = () => { readout.textContent = buckets[i].label + ' · ' + display(values[i]); };
      dot.addEventListener('click',inspect); dot.addEventListener('focus',inspect);
      dot.addEventListener('keydown',e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); inspect(); } });
      svg.append(dot);
    }
    const stride = range === 30 ? 6 : range === 1 ? 5 : 1;
    if (i % stride === 0 || i === points.length - 1) {
      const label = svgNode('text',{x,y:166,'text-anchor':i === 0 ? 'start' : i === points.length-1 ? 'end' : 'middle',class:'chart-label'});
      label.textContent = buckets[i].label; svg.append(label);
    }
  });
  container.replaceChildren(svg); 
  if (!buckets.some(bucket => bucket.events.length)) container.append(element('div','chart-empty','Search to see your trend')); 
  container.append(readout);
}
document.querySelectorAll('[data-trend]').forEach(button => button.addEventListener('click', () => {
  trendMetric = button.dataset.trend;
  document.querySelectorAll('[data-trend]').forEach(b => b.setAttribute('aria-pressed',String(b === button)));
  renderTrend();
}));
byId('trendRange').addEventListener('change',renderTrend);
renderTrend();

const themeToggle = byId('themeToggle');
function updateThemeButton() {
  const dark = document.documentElement.dataset.theme === 'dark';
  themeToggle.textContent = dark ? '☀' : '☾';
  themeToggle.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
  themeToggle.title = dark ? 'Light theme' : 'Dark theme';
}
themeToggle.addEventListener('click', () => {
  const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem('searchiq.theme.v1',theme); } catch {}
  updateThemeButton();
});
updateThemeButton();

const dialog = byId('commandDialog');
const commandInput = byId('commandInput');
const commandItems = byId('commandItems');
const commands = [
  ['Dashboard','#dashboard'], ['Smart search','#search-section'], ['Dictionary explorer','#explorer'],
  ['Search analytics','#analytics'], ['Algorithm performance','#performance'], ['Search history','#history'], ['Favorites','#favorites']
];
let commandOptions = [];
let commandIndex = 0;
commandItems.id = 'commandItems';
commandItems.setAttribute('role','listbox');
commandInput.setAttribute('role','combobox');
commandInput.setAttribute('aria-controls','commandItems');
commandInput.setAttribute('aria-expanded','false');
function drawCommands() {
  const query = commandInput.value.trim();
  commandOptions = [];
  if (query) commandOptions.push({label:'Search for “' + query + '”', hint:'Word search', run:() => visitWord(query)});
  commands.filter(([label]) => !query || label.toLowerCase().includes(query.toLowerCase())).forEach(([label,hash]) => {
    commandOptions.push({label, hint:'Navigate', run:() => { location.hash = hash; if (hash === '#search-section') searchInput.focus(); }});
  });
  commandIndex = 0;
  commandItems.replaceChildren();
  commandOptions.forEach((option,i) => {
    const button = actionButton('', 'command-option', () => executeCommand(i));
    button.id = 'command-option-' + i; button.setAttribute('role','option'); button.tabIndex = -1;
    button.append(element('strong','',option.label),element('small','',option.hint));
    commandItems.append(button);
  });
  if (!commandOptions.length) commandItems.append(element('p','history-empty','No matching commands.'));
  highlightCommand();
}
function highlightCommand() {
  [...commandItems.querySelectorAll('[role="option"]')].forEach((node,i) => {
    node.classList.toggle('active',i === commandIndex);
    node.setAttribute('aria-selected',String(i === commandIndex));
  });
  if (commandOptions.length) commandInput.setAttribute('aria-activedescendant','command-option-' + commandIndex);
  else commandInput.removeAttribute('aria-activedescendant');
}
function executeCommand(index) {
  const option = commandOptions[index];
  if (!option) return;
  dialog.close();
  option.run();
}
function openCommands() {
  if (dialog.open) { dialog.close(); return; }
  commandInput.value = '';
  drawCommands();
  dialog.showModal();
  commandInput.setAttribute('aria-expanded','true');
  commandInput.focus();
}
byId('commandOpen').addEventListener('click',openCommands);
byId('commandClose').addEventListener('click',() => dialog.close());
dialog.addEventListener('close',() => commandInput.setAttribute('aria-expanded','false'));
dialog.addEventListener('click',event => { if (event.target === dialog) dialog.close(); });
commandInput.addEventListener('input',drawCommands);
commandInput.addEventListener('keydown',event => {
  if ((event.key === 'ArrowDown' || event.key === 'ArrowUp') && commandOptions.length) {
    event.preventDefault();
    commandIndex = (commandIndex + (event.key === 'ArrowDown' ? 1 : -1) + commandOptions.length) % commandOptions.length;
    highlightCommand();
    byId('command-option-' + commandIndex)?.scrollIntoView({block:'nearest'});
  } else if (event.key === 'Enter') { event.preventDefault(); executeCommand(commandIndex); }
});
document.addEventListener('keydown',event => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault(); openCommands();
  }
});

