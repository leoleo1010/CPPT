// Apre la vista TopoViewer (estensione containerlab) del lab CPT che il launcher del sito
// ha appena acceso. Il launcher scrive ~/lab-ansible-base/cpt/.topoviewer-richiesta.json
// con {"topologia": "<percorso del .clab.yml>", "quando": <ms>}: la prima finestra di VS Code
// collegata a WSL che la vede se la prende (rename atomico, una sola vince) e apre la vista.
// Gira nell'extension host remoto (WSL), dove ci sono il file e l'estensione containerlab.
'use strict';
const vscode = require('vscode');
const fs = require('fs');
const os = require('os');
const path = require('path');

const CARTELLA = path.join(os.homedir(), 'lab-ansible-base', 'cpt');
const RICHIESTA = path.join(CARTELLA, '.topoviewer-richiesta.json');
const APERTA = path.join(CARTELLA, '.topoviewer-aperta.json');
const VALIDITA_MS = 10 * 60 * 1000;

function controlla() {
  const presa = RICHIESTA + '.' + process.pid;
  try {
    fs.renameSync(RICHIESTA, presa);
  } catch (e) {
    return; // nessuna richiesta, o presa da un'altra finestra
  }
  let dati = null;
  try {
    dati = JSON.parse(fs.readFileSync(presa, 'utf8'));
  } catch (e) {
    dati = null;
  }
  try { fs.unlinkSync(presa); } catch (e) { /* gia' tolto */ }
  if (!dati || typeof dati.topologia !== 'string') return;
  const topo = path.normalize(dati.topologia);
  // solo topologie dei lab CPT, solo richieste recenti
  if (!topo.startsWith(path.join(CARTELLA, 'labs') + path.sep) || !/\.clab\.ya?ml$/.test(topo)) return;
  if (!(Date.now() - Number(dati.quando || 0) < VALIDITA_MS)) return;
  try {
    fs.writeFileSync(APERTA, JSON.stringify({ topologia: topo, quando: Date.now() }));
  } catch (e) { /* solo informativo per il launcher */ }
  vscode.commands.executeCommand('containerlab.lab.graph.topoViewer', vscode.Uri.file(topo)).then(
    undefined,
    (err) => vscode.window.showWarningMessage('CPT: la vista TopoViewer non si apre: ' + err)
  );
}

function activate(context) {
  controlla();
  const timer = setInterval(controlla, 1500);
  context.subscriptions.push({ dispose: () => clearInterval(timer) });
}

function deactivate() {}

module.exports = { activate, deactivate };
