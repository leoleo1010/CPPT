// Genera le regole delle flag da tools/flag_answers.json e le prova.
// Uso: node tools/build_flags.js
//
// Le regole contengono solo hash SHA-256 con sale: le risposte restano in
// tools/flag_answers.json (lato docente, non servito dal sito). Due uscite:
//  - src/flags.js: i lab SENZA ambiente virtuale, controllati nel browser da
//    src/flagCheck.js (lo stesso codice usato qui per le prove), piu' l'elenco
//    FLAG_ENV_LABS dei lab con ambiente;
//  - tools/launcher/flag_rules.json: i lab CON ambiente (_ambiente in
//    flag_answers.json), controllati dal launcher (tools/launcher/flag_check.py) solo
//    con l'ambiente acceso; il launcher non serve questo file al browser.
// Poi lancia le stesse prove con flag_check.py (python), se Python c'e'.
// Se una prova fallisce i file non vengono riscritti.
'use strict';
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const fc = require('../src/flagCheck.js');

const ROOT = path.join(__dirname, '..');
const ANSWERS = path.join(__dirname, 'flag_answers.json');
const HTML = path.join(ROOT, 'src', 'index.html');
const OUT = path.join(ROOT, 'src', 'flags.js');
const OUT_LAUNCHER = path.join(__dirname, 'launcher', 'flag_rules.json');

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
const ENV_LABS = answers._ambiente || [];
delete answers._ambiente;
for (const id of ENV_LABS)
  if (!answers[id]) errors.push(id + ': in _ambiente ma senza risposte in flag_answers.json');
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

function fail() {
  console.error(errors.join('\n'));
  console.error('\n' + errors.length + ' errori: src/flags.js e flag_rules.json non riscritti');
  process.exit(1);
}
if (errors.length) fail();

const browser = {}, launcher = {};
for (const [id, list] of Object.entries(checks)) (ENV_LABS.includes(id) ? launcher : browser)[id] = list;
const rulesJson = '{\n' + Object.entries(launcher).map(([id, list]) =>
  '  ' + JSON.stringify(id) + ': [\n' + list.map(r => '    ' + JSON.stringify(r)).join(',\n') + '\n  ]').join(',\n') + '\n}\n';

// le stesse prove con il controllo Python del launcher, su una copia delle regole nuove
let pyNote = 'Python non trovato: prove di flag_check.py saltate';
const tmp = path.join(require('os').tmpdir(), 'cpt_flag_rules_' + process.pid + '.json');
fs.writeFileSync(tmp, rulesJson);
for (const py of ['python', 'python3', 'py']) {
  const r = spawnSync(py, [path.join(__dirname, 'launcher', 'flag_check.py'), tmp], { encoding: 'utf8' });
  if (r.error) continue;
  if (r.status !== 0) errors.push('flag_check.py (' + py + '):\n' + (r.stdout || '') + (r.stderr || ''));
  else pyNote = r.stdout.trim();
  break;
}
fs.unlinkSync(tmp);
if (errors.length) fail();

const body = Object.entries(browser).map(([id, list]) =>
  '  ' + JSON.stringify(id) + ': [\n' + list.map(r => '    ' + JSON.stringify(r)).join(',\n') + '\n  ]').join(',\n');
fs.writeFileSync(OUT,
  '// File generato da tools/build_flags.js a partire da tools/flag_answers.json: non modificare a mano.\n' +
  '// Solo hash SHA-256 con sale, le risposte non sono nel sito. Il controllo e\' in flagCheck.js.\n' +
  '// Qui solo i lab senza ambiente virtuale: quelli in FLAG_ENV_LABS li controlla il launcher\n' +
  '// (tools/launcher/flag_rules.json), solo con l\'ambiente del lab acceso.\n' +
  'var FLAG_ENV_LABS = ' + JSON.stringify(ENV_LABS) + ';\n' +
  'var FLAG_CHECKS = {\n' + body + '\n};\n' +
  "if (typeof module !== 'undefined') module.exports = FLAG_CHECKS;\n");
fs.writeFileSync(OUT_LAUNCHER, rulesJson);

const count = o => Object.values(o).reduce((a, l) => a + l.length, 0);
console.log('src/flags.js: ' + Object.keys(browser).length + ' lab, ' + count(browser) + ' flag (controllo nel browser)');
console.log('tools/launcher/flag_rules.json: ' + Object.keys(launcher).length + ' lab, ' + count(launcher) + ' flag (controllo nel launcher)');
console.log(tried + ' prove superate in JavaScript; ' + pyNote);
