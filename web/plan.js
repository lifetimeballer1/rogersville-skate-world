// Read the update plan (docs/UPDATE_PLAN_ROADS_AND_BUILDINGS.md) and draw it in
// the panel. One copy of the plan: the repository's markdown file. Nothing is
// duplicated here, so the panel can never drift from the document.
//
// The renderer covers what that document uses: headings, tables, fenced code,
// lists, rules, inline code, bold and links. No script in the document runs.

const PLAN_URL = './docs/UPDATE_PLAN_ROADS_AND_BUILDINGS.md';

function escapeHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function inline(s) {
  let out = escapeHtml(s);
  // Inline code first, and hold its contents aside so later rules cannot touch it.
  const held = [];
  out = out.replace(/`([^`]+)`/g, (_, code) => {
    held.push('<code>' + code + '</code>');
    return '\u0000' + (held.length - 1) + '\u0000';
  });
  out = out.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  out = out.replace(/(^|[\s(])\*([^*\n]+)\*/g, '$1<em>$2</em>');
  out = out.replace(/\u0000(\d+)\u0000/g, (_, i) => held[Number(i)]);
  return out;
}

function cells(row) {
  return row.replace(/^\s*\|/, '').replace(/\|\s*$/, '').split('|').map(c => c.trim());
}

function isRuleRow(row) {
  return /^\s*\|[\s:|-]+\|\s*$/.test(row) && row.indexOf('-') >= 0;
}

export function renderPlan(markdown) {
  const lines = markdown.replace(/\r\n?/g, '\n').split('\n');
  const html = [];
  let i = 0;
  let paragraph = [];
  let list = null; // { items: [[depth, ordered, html]] }

  const flushParagraph = () => {
    if (paragraph.length) {
      html.push('<p>' + inline(paragraph.join(' ')) + '</p>');
      paragraph = [];
    }
  };
  // Items are [depth, ordered, html] in document order. A numbered step stays
  // a number: the plan's order is part of what it says.
  const buildList = (items, start, depth) => {
    const tag = items[start][1] ? 'ol' : 'ul';
    let html = '<' + tag + '>';
    let k = start;
    while (k < items.length && items[k][0] === depth) {
      let inner = items[k][2];
      k += 1;
      if (k < items.length && items[k][0] > depth) {
        const child = buildList(items, k, items[k][0]);
        inner += child.html;
        k = child.next;
      }
      html += '<li>' + inner + '</li>';
    }
    return { html: html + '</' + tag + '>', next: k };
  };

  const flushList = () => {
    if (!list) return;
    html.push(buildList(list.items, 0, list.items[0][0]).html);
    list = null;
  };
  const flushAll = () => { flushParagraph(); flushList(); };

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    // Fenced code block.
    if (/^```/.test(trimmed)) {
      flushAll();
      const body = [];
      i += 1;
      while (i < lines.length && !/^```/.test(lines[i].trim())) {
        body.push(lines[i]);
        i += 1;
      }
      i += 1; // closing fence
      html.push('<pre><code>' + escapeHtml(body.join('\n')) + '</code></pre>');
      continue;
    }

    // Table: a header row followed by a rule row.
    if (trimmed.startsWith('|') && i + 1 < lines.length && isRuleRow(lines[i + 1])) {
      flushAll();
      const head = cells(trimmed);
      i += 2;
      const body = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        body.push(cells(lines[i].trim()));
        i += 1;
      }
      let out = '<table><thead><tr>' +
        head.map(c => '<th>' + inline(c) + '</th>').join('') + '</tr></thead><tbody>';
      for (const row of body) {
        out += '<tr>' + row.map(c => '<td>' + inline(c) + '</td>').join('') + '</tr>';
      }
      html.push(out + '</tbody></table>');
      continue;
    }

    // Headings.
    const heading = /^(#{1,4})\s+(.*)$/.exec(trimmed);
    if (heading) {
      flushAll();
      const level = heading[1].length;
      html.push('<h' + level + '>' + inline(heading[2]) + '</h' + level + '>');
      i += 1;
      continue;
    }

    // Horizontal rule (a line of three or more dashes, not a table rule).
    if (/^\s*---+\s*$/.test(line)) {
      flushAll();
      html.push('<hr>');
      i += 1;
      continue;
    }

    // List item, with nesting by leading spaces.
    const bullet = /^(\s*)[-*]\s+(.*)$/.exec(line);
    const numbered = /^(\s*)(\d+)\.\s+(.*)$/.exec(line);
    if (bullet || numbered) {
      flushParagraph();
      const indent = (bullet || numbered)[1].length;
      const text = inline(bullet ? bullet[2] : numbered[3]);
      if (!list) list = { items: [] };
      // Continuation lines append to the item's html, so the flag is [depth, ordered, html].
      list.items.push([indent >= 2 ? 2 : 1, Boolean(numbered), text]);
      i += 1;
      continue;
    }

    // A continuation line of a list item (indented, and not a new item: those
    // were taken by the branch above).
    if (list && /^\s+\S/.test(line)) {
      const last = list.items[list.items.length - 1];
      last[2] += ' ' + inline(trimmed);
      i += 1;
      continue;
    }

    if (!trimmed) {
      flushAll();
      i += 1;
      continue;
    }

    if (list) flushList();
    paragraph.push(trimmed);
    i += 1;
  }
  flushAll();
  return html.join('\n');
}

export function setupPlanPanel() {
  const panel = document.getElementById('plan');
  const body = document.getElementById('plan-md');
  if (!panel || !body) return;

  let loaded = false;
  const load = async () => {
    if (loaded) return;
    loaded = true;
    try {
      const response = await fetch(PLAN_URL, { cache: 'no-cache' });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      body.innerHTML = renderPlan(await response.text());
    } catch (err) {
      // Say why in the panel: no console is visible on a phone.
      body.innerHTML = '<p>The plan could not be read (' + escapeHtml(err.message) +
        '). Open <code>docs/UPDATE_PLAN_ROADS_AND_BUILDINGS.md</code> in the repository.</p>';
    }
  };

  const open = () => {
    panel.classList.add('open');
    load();
  };
  const close = () => panel.classList.remove('open');

  for (const b of document.querySelectorAll('[data-plan], #plan-btn')) {
    b.addEventListener('click', open);
  }
  const closeBtn = document.getElementById('plan-close');
  if (closeBtn) closeBtn.addEventListener('click', close);
  panel.addEventListener('click', e => { if (e.target === panel) close(); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && panel.classList.contains('open')) close();
  });
}
