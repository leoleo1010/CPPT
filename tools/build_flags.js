// Genera src/flags.js da tools/flag_answers.json e prova le regole.
// Uso: node tools/build_flags.js
//
// src/flags.js contiene solo hash SHA-256 con sale: le risposte restano in
// tools/flag_answers.json (lato docente, non servito dal sito). Il controllo nel
// browser e' src/flagCheck.js, lo stesso codice usato qui per le prove.
// Se una prova fallisce src/flags.js non viene riscritto.
'use strict';
const fs = require('fs');
const path = require('path');
const fc = require('../src/flagCheck.js');

const ROOT = path.join(__dirname, '..');
const ANSWERS = path.join(__dirname, 'flag_answers.json');
const HTML = path.join(ROOT, 'src', 'index.html');
const OUT = path.join(ROOT, 'src', 'flags.js');

const errors = [];

function inner(answer, where) {
  const v = fc.fcInner(answer);
  if (v === null) throw new Error(where + ': manca la forma FLAG{...} in ' + answer);
  return v;
}

// Una voce di flag_answers.json -> la regola con soli hash che finisce nel sito.
function compile(id, idx, e) {
  const H = (kind, value) => fc.fcHash(id, idx, kind, value);
  const where = id + ' flag ' + (idx + 1);
  if (e.accept) return { eq: e.accept.map(a => H('eq', inner(a, where))) };
  switch (e.rule) {
    case 'letters+suffix': {
      const s = e.suffix.toLowerCase();
      return { n: s.length, suffix: H('suffix', s) };
    }
    case 'traversal':
      return { depth: e.depth, traversal: H('path', e.target.toLowerCase()) };
    case 'ssrf-local':
      return { local: H('path', e.path.toLowerCase().replace(/\/$/, '')),
               deny: e.deny.map(h => H('host', h.toLowerCase())),
               self: e.self.map(ip => H('ip', ip)) };
  }
  throw new Error(where + ': regola sconosciuta ' + e.rule);
}

// Domande dei lab nel sito (PATHS_IT e PATHS_EN di src/index.html).
function siteStages() {
  const html = fs.readFileSync(HTML, 'utf8');
  function grab(name, next) {
    const a = html.indexOf('var ' + name + ' = ');
    const b = html.indexOf('var ' + next + ' = ', a);
    if (a < 0 || b < 0) throw new Error('non trovo ' + name + ' in src/index.html');
    return html.slice(a, b);
  }
  const ctx = {};
  new Function('ctx', grab('PATHS_IT', 'PATHS_EN') + grab('PATHS_EN', 'STRINGS') +
               '; ctx.IT = PATHS_IT; ctx.EN = PATHS_EN;')(ctx);
  const out = {};
  for (const lang of ['IT', 'EN'])
    for (const p of Object.values(ctx[lang]))
      for (const s of p.stages) {
        // i tabletop hanno come flag semplici stringhe (obiettivi), senza risposta
        if (!s.flags || !s.flags.length || typeof s.flags[0] === 'string') continue;
        s.flags.forEach((f, i) => {
          if ('flag' in f) errors.push(lang + ' ' + s.id + ' flag ' + (i + 1) + ': risposta in chiaro in src/index.html');
        });
        if (out[s.id] !== undefined && out[s.id] !== s.flags.length)
          errors.push(s.id + ': numero di domande diverso tra IT ed EN');
        out[s.id] = s.flags.length;
      }
  return out;
}

const answers = JSON.parse(fs.readFileSync(ANSWERS, 'utf8'));
delete answers._readme;
const site = siteStages();

for (const id of Object.keys(site))
  if (!answers[id]) errors.push(id + ': lab del sito senza risposte in flag_answers.json');
  else if (answers[id].length !== site[id])
    errors.push(id + ': ' + site[id] + ' domande nel sito, ' + answers[id].length + ' risposte in flag_answers.json');
for (const id of Object.keys(answers))
  if (!(id in site)) errors.push(id + ': in flag_answers.json ma non nel sito');

const checks = {};
for (const [id, list] of Object.entries(answers)) checks[id] = list.map((e, i) => compile(id, i, e));

// Prove: riferimenti, risposte accettate ed esempi; il riferimento di una flag non
// deve aprire le altre flag dello stesso lab.
let tried = 0;
function expect(id, i, given, want) {
  tried++;
  if (fc.fcCheck(checks, id, i, given) !== want)
    errors.push(id + ' flag ' + (i + 1) + ': ' + JSON.stringify(given) + (want ? ' rifiutata' : ' accettata'));
}
for (const [id, list] of Object.entries(answers)) {
  const refs = list.map(e => e.accept ? e.accept[0] : e.reference);
  list.forEach((e, i) => {
    (e.accept || [e.reference]).forEach(a => expect(id, i, a, true));
    (e.pass || []).forEach(a => expect(id, i, a, true));
    (e.fail || []).forEach(a => expect(id, i, a, false));
    refs.forEach((r, j) => { if (j !== i) expect(id, i, r, false); });
    ['', 'FLAG{}', fc.fcInner(refs[i])].forEach(a => expect(id, i, a, false));
  });
}

if (errors.length) {
  console.error(errors.join('\n'));
  console.error('\n' + errors.length + ' errori: src/flags.js non riscritto');
  process.exit(1);
}

const body = Object.entries(checks).map(([id, list]) =>
  '  ' + JSON.stringify(id) + ': [\n' + list.map(r => '    ' + JSON.stringify(r)).join(',\n') + '\n  ]').join(',\n');
fs.writeFileSync(OUT,
  '// File generato da tools/build_flags.js a partire da tools/flag_answers.json: non modificare a mano.\n' +
  '// Solo hash SHA-256 con sale, le risposte non sono nel sito. Il controllo e\' in flagCheck.js.\n' +
  'var FLAG_CHECKS = {\n' + body + '\n};\n' +
  "if (typeof module !== 'undefined') module.exports = FLAG_CHECKS;\n");

const n = Object.values(checks).reduce((a, l) => a + l.length, 0);
console.log('src/flags.js: ' + Object.keys(checks).length + ' lab, ' + n + ' flag, ' + tried + ' prove superate');
