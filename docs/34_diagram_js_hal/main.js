/* HAL — sistema nervoso: diagramma statico disegnato con diagram-js (bpmn-io).
 * Sorgente: docs/34_diagram_js_hal/main.js (bundle: esbuild → bundle.js). */
import Diagram from 'diagram-js/lib/Diagram.js';
import { createLine } from 'diagram-js/lib/util/RenderUtil.js';
import { create as svg } from 'tiny-svg';

// append di tiny-svg ritorna il target: qui serve il child
function add(parent, child) { parent.appendChild(child); return child; }

const W = 1680, H = 1060;

const diagram = new Diagram({
  canvas: { container: document.querySelector('#canvas'), width: W, height: H }
});
const canvas = diagram.get('canvas');
const root = canvas.getContainer().querySelector('svg');

const C = {
  ink: '#3b4a5a', sub: '#5a6a7a', line: '#465561',
  green: '#1a7f37', orange: '#c26200', gray: '#8a939e',
  node: '#ffffff', nodeStroke: '#5b6b7b'
};

/* ---- marker (punte di freccia) nel defs della canvas ---- */
const defs = add(root, svg('defs'));
function marker(id, color) {
  const m = add(defs, svg('marker', {
    id, viewBox: '0 0 12 12', refX: 11, refY: 6,
    markerWidth: 9, markerHeight: 9, orient: 'auto-start-reverse'
  }));
  add(m, svg('path', { d: 'M1,1 L11,6 L1,11 Z', fill: color }));
}
marker('arw', C.line); marker('arwG', C.green); marker('arwO', C.orange); marker('arwX', C.gray);

/* ---- helper testo: righe manuali (vectoriali, nitide in PDF) ---- */
function text(parent, str, x, y, { size = 12, weight = 'normal', color = C.ink, anchor = 'start', spacing = 14 } = {}) {
  const t = add(parent, svg('text', {
    x, y, 'font-size': size, 'font-weight': weight, fill: color, 'text-anchor': anchor
  }));
  String(str).split('\n').forEach((line, i) => {
    add(t, svg('tspan', { x, dy: i === 0 ? 0 : spacing })).textContent = line;
  });
  return t;
}
function wrap(str, chars) {
  const out = []; let cur = '';
  str.split(/\s+/).forEach(w => {
    if ((cur + ' ' + w).trim().length > chars) { if (cur) out.push(cur); cur = w; }
    else cur = (cur + ' ' + w).trim();
  });
  if (cur) out.push(cur);
  return out.join('\n');
}

const layers = {
  panels: canvas.getLayer('panels', 5),
  conn: canvas.getLayer('connections', 10),
  nodes: canvas.getLayer('nodes', 20),
  cards: canvas.getLayer('cards', 30),
  labels: canvas.getLayer('labels', 40)
};

/* ---- panel-organ ---- */
function panel(name, role, x, y, w, h, fill, stroke) {
  const g = add(layers.panels, svg('g'));
  add(g, svg('rect', { x, y, width: w, height: h, rx: 12, fill, stroke, 'stroke-width': 1.4, 'stroke-dasharray': '6 4', opacity: 0.9 }));
  text(g, name.toUpperCase(), x + 14, y + 24, { size: 14, weight: 'bold', color: stroke });
  text(g, role, x + 14, y + 42, { size: 11, color: C.sub });
  return g;
}

/* ---- node-componente ---- */
function node(x, y, w, h, title, sub, shape = 'rect') {
  const g = add(layers.nodes, svg('g'));
  if (shape === 'hex') {
    add(g, svg('polygon', {
      points: [[x, y + h / 2], [x + w * .18, y], [x + w * .82, y], [x + w, y + h / 2], [x + w * .82, y + h], [x + w * .18, y + h]]
        .map(p => p.join(',')).join(' '),
      fill: C.node, stroke: C.nodeStroke, 'stroke-width': 1.4
    }));
  } else if (shape === 'db') {
    add(g, svg('path', {
      d: `M${x},${y + 8} A${w / 2},8 0 0 1 ${x + w},${y + 8} L${x + w},${y + h - 8} A${w / 2},8 0 0 1 ${x},${y + h - 8} Z M${x},${y + 8} A${w / 2},8 0 0 0 ${x + w},${y + 8}`,
      fill: C.node, stroke: C.nodeStroke, 'stroke-width': 1.4
    }));
  } else {
    add(g, svg('rect', { x, y, width: w, height: h, rx: 7, fill: C.node, stroke: C.nodeStroke, 'stroke-width': 1.4 }));
  }
  const cy = y + (sub ? h / 2 - 4 : h / 2);
  text(g, title, x + w / 2, cy + 4, { size: 11.5, weight: 'bold', anchor: 'middle' });
  if (sub) text(g, sub, x + w / 2, cy + 18, { size: 9.5, color: C.sub, anchor: 'middle', spacing: 11 });
  return { x, y, w, h, g };
}

/* ---- scheda "Cosa fa / Vantaggi" ---- */
function card(x, y, w, items, { size = 10 } = {}) {
  const lines = [];
  items.forEach(([head, bullets]) => {
    if (head) lines.push({ t: head, bold: true });
    bullets.forEach(b => {
      const wrapped = wrap('• ' + b, Math.floor((w - 18) / (size * .54)));
      wrapped.split('\n').forEach((l, i) => lines.push({ t: l, bold: false, cont: i > 0 }));
    });
  });
  const h = 10 + lines.length * 13.6 + 4;
  const g = add(layers.cards, svg('g'));
  add(g, svg('rect', { x, y, width: w, height: h, rx: 8, fill: '#ffffff', stroke: '#b9c2cb', 'stroke-width': 1, 'stroke-dasharray': '2 3' }));
  let cy = y + 19;
  lines.forEach(l => {
    text(g, l.t, x + 9, cy, { size: l.bold ? size + 1 : size, weight: l.bold ? 'bold' : 'normal', color: l.bold ? C.ink : (l.cont ? '#4a5560' : '#33414e') });
    cy += 13.6;
  });
  return { h };
}

/* ---- connessioni ---- */
function edge(pts, { color = C.line, width = 1.6, dash = null, markerId = 'arw', label = null, labelX, labelY } = {}) {
  const a = { stroke: color, 'stroke-width': width, fill: 'none' };
  if (dash) a['stroke-dasharray'] = dash;
  const p = add(layers.conn, createLine(pts, a, 8));
  p.setAttribute('marker-end', `url(#${markerId})`);
  if (label) {
    const t = add(layers.labels, svg('text', {
      x: labelX, y: labelY, 'font-size': 10, 'font-weight': 'bold', fill: color,
      stroke: '#ffffff', 'stroke-width': 3, 'paint-order': 'stroke'
    }));
    t.textContent = label;
  }
}
const mid = n => ({ x: n.x + n.w / 2, y: n.y + n.h / 2 });
const cx = n => ({ x: n.x + n.w / 2, y: n.y + n.h / 2 });

/* ================= LAYOUT (coordinate assolute, 1680×1060) ================= */

text(layers.labels, 'HAL — Sistema nervoso', 24, 44, { size: 22, weight: 'bold' });
text(layers.labels, 'ridisegnato con diagram-js (bpmn-io): Canvas + layer SVG, path smussati, marker — niente Mermaid', 24, 68, { size: 12.5, color: C.sub });

/* --- stimolo / risposta --- */
function pill(x, y, w, h, t1, t2) {
  const g = add(layers.nodes, svg('g'));
  add(g, svg('rect', { x, y, width: w, height: h, rx: h / 2, fill: '#eef2f5', stroke: C.nodeStroke, 'stroke-width': 1.6 }));
  text(g, t1, x + w / 2, y + h / 2 + (t2 ? -2 : 4), { size: 12, weight: 'bold', anchor: 'middle' });
  if (t2) text(g, t2, x + w / 2, y + h / 2 + 14, { size: 9, color: C.sub, anchor: 'middle' });
  return { x, y, w, h, g };
}
const STIM = pill(24, 470, 120, 56, 'STIMOLO', 'Zed · MCP · CLI');
const RISP = pill(700, 748, 160, 42, 'RISPOSTA', null);

/* --- A: riflesso (midollo) --- */
panel('Riflesso · System 1 (Laya)', 'hal_system1 — router.py, /systemone', 170, 120, 330, 650, '#f9dce6', '#c27ba0');
const PF = node(194, 196, 282, 64, 'preflight TaskContract', 'atomico <400ch → skip remoto');
const NO = node(194, 286, 282, 64, 'noul triage / pre-filtro', '~2 ms · reuse 93,7%');
const GA = node(194, 376, 282, 72, '◇ laya_gate: decide a margine', 'mai a confidence · k≥4 solo ranking');
card(194, 480, 282, [
  ['Cosa fa', [
    'smista ogni richiesta senza ragionare',
    'noul → routing / choice / score',
    'margine ≥0,5 diretto; <0,15 escalation'
  ]],
  ['Vantaggi', [
    '~2 ms, reuse 93,7% su ~56k chiamate',
    'non paga il costo S2 se il caso è chiuso',
    'soglie tarate dalla telemetria'
  ]]
]);

/* --- B: tronco encefalico --- */
panel('Tronco encefalico · Gateway core', 'hal_gateway — gateway_core.py', 530, 90, 520, 640, '#d8efe2', '#3f8f5f');
const SID = node(556, 166, 300, 56, 'session_id deterministico', 'api_key + workspace + conversation');
const CAC = node(556, 238, 300, 56, 'Cache L1 Redis — SHA-256', 'mielinizzazione: mai ripagare');
const BRK = node(556, 310, 300, 76, '◇ Circuit breaker', 'probe half-open → fallback provider');
const CTX = node(556, 402, 300, 56, 'context_manager', 'compaction · filtro attentivo');
const RED = node(556, 474, 300, 56, 'Retention & Redaction', 'secret/PII → placeholder ({{secret}})');
card(556, 560, 300, [
  ['Cosa fa', [
    'identità, cache, breaker, contesto, redazione',
  ]],
  ['Vantaggi', [
    'contenuti identici mai ripagati',
    'provider in guasto degrada, non crolla',
    'veleni (secret/PII) mai nei log',
    'finestra sempre sotto soglia'
  ]]
]);

/* --- C: corteccia --- */
panel('Corteccia · System 2', 'hal_system2 — runner + evaluation', 1080, 90, 570, 410, '#fdeccd', '#c26200');
const POL = node(1104, 150, 240, 56, 'SystemTwoEngine', 'EXTERNAL_MODE=0 → ACTIVE_MODEL');
const SSE = node(1104, 222, 240, 56, 'streaming SSE', 'ToolCallAccumulator');
const EVA = node(1104, 294, 240, 56, 'EvaluationEngine', 'replay · shadow · rollback');
const SPE = node(1372, 150, 262, 120, 'Urgency / Speculativo', 'doc 16+23:\nbozza subito, corregge\nsolo se disaccordo (~33 ms)');
card(1104, 368, 530, [
  ['Cosa fa', ['pianificazione, codice, refactoring; valutazione con replay/shadow; sotto deadline serve la bozza (16/23)']],
  ['Vantaggi', ['profondità solo dove serve · gate rollback prima del cambio · latenza percepita dimezzata sui bucket concordi']]
], { size: 9.5 });

/* --- E: ippocampo (Toth) --- */
panel('Ippocampo · Toth v0', 'toth_index.py → toth-index.json', 1080, 550, 570, 220, '#dcefdc', '#3f7a3f');
const TIX = node(1104, 596, 160, 52, 'toth_index.py', 'gemello del canone');
const TJS = node(1284, 596, 150, 52, 'toth-index.json', 'byte-deterministico', 'db');
const TGA = node(1454, 596, 180, 52, '⬡ gate CI', 'check-toth-index --check', 'hex');
card(1104, 664, 510, [
  ['Cosa fa', ['indicizza il canone (33+ voci), marca il drift — registra, non decide']],
  ['Vantaggi', ['zero traffico · freshness come gate CI · fonti assenti subito (present:false)']]
], { size: 9.5 });

/* --- D: periferia --- */
panel('Periferia · agenti & consumer', 'a-agentzero → L1 → L2 di progetto', 530, 795, 520, 245, '#d7f0f7', '#2f7d93');
const A0 = node(556, 852, 200, 52, 'a-agentzero', 'L0 protocollo');
const L1N = node(556, 920, 200, 52, '9 agenti L1', 'a-harness, a-product…');
const L2N = node(778, 852, 256, 52, 'L2 · consumer hal_*', 'fence hal-contract · MCP on-demand');
card(778, 920, 256, [
  ['Cosa fa', ['porta il canone nei progetti reali']],
  ['Vantaggi', ['fonte unica, zero duplicazioni', 'monta solo ciò che serve']]
], { size: 9.5 });

/* --- F: propriocettori --- */
panel('Propriocettori · telemetria & plasticità', 'events/ · inbox/laya-outcomes · DB', 1080, 795, 570, 245, '#e5e2f4', '#5d4fa0');
const RH = node(1104, 848, 176, 52, 'request_hash', 'ecoato da ogni risposta');
const VOT = node(1104, 918, 176, 52, 'auto_vote', 'verità: diff HEAD/commit');
const CUR = node(1300, 918, 156, 52, 'curva margin→acc', 'HT-011 → soglie');
const TBs = node(1470, 848, 160, 52, 'token-budget.jsonl', 'S1:S2 ≥ 3:1', 'db');
const DBs = node(1470, 918, 160, 52, 'router_calls', 'tdd_requests', 'db');

/* ================= ARCHI ================= */

/* stimolo → A */
edge([{ x: 144, y: 498 }, { x: 160, y: 498 }, { x: 160, y: 228 }, { x: 194, y: 228 }]);
/* A catena */
edge([mid(PF), { x: 335, y: 286 }]); edge([mid(NO), { x: 335, y: 376 }]);
/* gate → risposta (diretta, verde) */
edge([{ x: 194, y: 412 }, { x: 152, y: 412 }, { x: 152, y: 768 }, { x: 700, y: 768 }],
  { color: C.green, markerId: 'arwG', width: 2, label: 'margin ≥ 0,5 · k<4 → direct', labelX: 170, labelY: 762 });
/* gate → tronco (escalation, arancio) */
edge([{ x: 476, y: 400 }, { x: 520, y: 400 }, { x: 520, y: 194 }, { x: 556, y: 194 }],
  { color: C.orange, markerId: 'arwO', width: 2, label: 'escalate', labelX: 490, labelY: 388 });
/* B catena */
edge([mid(SID), { x: 706, y: 238 }]); edge([mid(CAC), { x: 706, y: 310 }]);
edge([mid(BRK), { x: 706, y: 402 }]); edge([mid(CTX), { x: 706, y: 474 }]);
/* breaker → motore provider */
edge([{ x: 856, y: 348 }, { x: 870, y: 348 }, { x: 870, y: 142 }, { x: 1224, y: 142 }, { x: 1224, y: 150 }],
  { label: 'provider', labelX: 960, labelY: 136 });
/* C catena */
edge([mid(POL), { x: 1224, y: 222 }]); edge([mid(SSE), { x: 1224, y: 294 }]);
/* valutazione → contesto (via di ritorno) */
edge([{ x: 1104, y: 322 }, { x: 1062, y: 322 }, { x: 1062, y: 430 }, { x: 856, y: 430 }]);
/* redazione → risposta */
edge([{ x: 706, y: 530 }, { x: 706, y: 748 }]);
/* speculativo → risposta (punteggiato) */
edge([{ x: 1503, y: 270 }, { x: 1662, y: 270 }, { x: 1662, y: 755 }, { x: 860, y: 755 }],
  { color: C.gray, dash: '5 5', markerId: 'arwX', label: 'bozza + correzione', labelX: 1150, labelY: 741 });
/* risposta → periferia e → hash */
edge([{ x: 780, y: 790 }, { x: 780, y: 806 }, { x: 656, y: 806 }, { x: 656, y: 840 }]);
edge([{ x: 860, y: 769 }, { x: 940, y: 769 }, { x: 940, y: 830 }, { x: 1104, y: 830 }, { x: 1104, y: 848 }]);
/* D catena */
edge([mid(A0), { x: 656, y: 920 }]);
edge([{ x: 756, y: 946 }, { x: 830, y: 946 }, { x: 830, y: 904 }]);
/* F catena + feedback */
edge([mid(RH), { x: 1192, y: 918 }]); edge([{ x: 1280, y: 944 }, { x: 1300, y: 944 }]);
/* redazione → DB (scritture redatte) */
edge([{ x: 706, y: 530 }, { x: 870, y: 530 }, { x: 870, y: 512 }, { x: 1062, y: 512 }, { x: 1062, y: 1046 }, { x: 1550, y: 1046 }, { x: 1550, y: 970 }],
  { color: C.gray, dash: '5 5', markerId: 'arwX', label: 'scritture redatte', labelX: 900, labelY: 526 });
/* curva → gate (ricalibra) */
edge([{ x: 1378, y: 970 }, { x: 1378, y: 1052 }, { x: 508, y: 1052 }, { x: 508, y: 448 }, { x: 476, y: 448 }],
  { color: C.green, dash: '8 4', markerId: 'arwG', width: 2.4, label: 'ricalibra le soglie (voto = verità esterna)', labelX: 640, labelY: 1046 });
/* L2 → toth_index; gate toth → L1 */
edge([{ x: 1034, y: 878 }, { x: 1068, y: 878 }, { x: 1068, y: 622 }, { x: 1104, y: 622 }],
  { color: C.gray, dash: '5 5', markerId: 'arwX', label: 'rigenera indice', labelX: 1040, labelY: 892 });
edge([{ x: 1544, y: 648 }, { x: 1544, y: 672 }, { x: 1662, y: 672 }, { x: 1662, y: 1040 }, { x: 520, y: 1040 }, { x: 520, y: 946 }, { x: 556, y: 946 }],
  { color: C.gray, dash: '5 5', markerId: 'arwX', label: 'registra, non decide', labelX: 1180, labelY: 1034 });
