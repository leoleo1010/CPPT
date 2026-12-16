// Controllo delle flag dei lab SENZA ambiente virtuale, nel browser. Quelli con ambiente
// (FLAG_ENV_LABS in flags.js) li controlla il launcher con tools/launcher/flag_check.py,
// la stessa logica in Python, solo con l'ambiente acceso.
// Il sito non contiene le risposte: per ogni flag src/flags.js (generato da
// tools/build_flags.js a partire da tools/flag_answers.json) ha una regola fatta
// solo di hash SHA-256 con sale (id del lab e numero della flag). Qui la risposta viene normalizzata, passata nella regola e
// confrontata per hash. Funzioni pure: le usa anche tools/build_flags.js da Node.
//
// Limite dichiarato: chi legge il sorgente vede le regole ma non le risposte; una
// risposta corta si puo' comunque indovinare per tentativi. Per una verifica che
// non si possa aggirare serve un controllo lato server.

var FC_K = [
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
];

// SHA-256 di una stringa (codificata in UTF-8), in esadecimale.
function fcSha256Hex(str) {
  var bytes = new TextEncoder().encode(str);
  var len = bytes.length;
  var total = ((len + 9 + 63) >> 6) << 6;
  var m = new Uint8Array(total);
  m.set(bytes);
  m[len] = 0x80;
  var bitsHi = Math.floor(len / 0x20000000), bitsLo = (len * 8) >>> 0;
  m[total - 8] = bitsHi >>> 24; m[total - 7] = (bitsHi >>> 16) & 255; m[total - 6] = (bitsHi >>> 8) & 255; m[total - 5] = bitsHi & 255;
  m[total - 4] = bitsLo >>> 24; m[total - 3] = (bitsLo >>> 16) & 255; m[total - 2] = (bitsLo >>> 8) & 255; m[total - 1] = bitsLo & 255;
  var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
  var W = new Array(64);
  for (var off = 0; off < total; off += 64) {
    var i;
    for (i = 0; i < 16; i++) {
      var p = off + 4 * i;
      W[i] = (m[p] << 24) | (m[p + 1] << 16) | (m[p + 2] << 8) | m[p + 3];
    }
    for (i = 16; i < 64; i++) {
      var x = W[i - 15], y = W[i - 2];
      var s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3);
      var s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
      W[i] = (W[i - 16] + s0 + W[i - 7] + s1) | 0;
    }
    var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
    for (i = 0; i < 64; i++) {
      var S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      var t1 = (h + S1 + ((e & f) ^ (~e & g)) + FC_K[i] + W[i]) | 0;
      var S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      var t2 = (S0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
      h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
    H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
  }
  var out = '';
  for (var k = 0; k < 8; k++) out += ('00000000' + (H[k] >>> 0).toString(16)).slice(-8);
  return out;
}

// Hash con sale: la stessa risposta su due flag diverse da' hash diversi.
function fcHash(stageId, idx, kind, value) {
  return fcSha256Hex(stageId + '#' + (idx + 1) + '|' + kind + ':' + value);
}

// "  FLAG{ Abc }  " -> "abc"; null se manca la forma FLAG{...}.
function fcInner(given) {
  var s = String(given || '').trim().toLowerCase().replace(/\s+/g, ' ');
  var m = /^flag\{\s*([\s\S]*?)\s*\}$/.exec(s);
  return m && m[1] ? m[1] : null;
}

// Come urllib.parse.unquote di Python (unquote_plus se plus e' vero):
// %XX validi decodificati in UTF-8, gli altri lasciati com'erano.
function fcUnquote(s, plus) {
  if (plus) s = s.replace(/\+/g, ' ');
  var enc = new TextEncoder(), bytes = [];
  for (var i = 0; i < s.length; i++) {
    if (s.charAt(i) === '%' && /^[0-9a-fA-F]{2}$/.test(s.substr(i + 1, 2))) {
      bytes.push(parseInt(s.substr(i + 1, 2), 16));
      i += 2;
    } else {
      var cp = s.codePointAt(i);
      var b = enc.encode(String.fromCodePoint(cp));
      for (var j = 0; j < b.length; j++) bytes.push(b[j]);
      if (cp > 0xffff) i++;
    }
  }
  return new TextDecoder('utf-8').decode(new Uint8Array(bytes));
}

// Percorso finale di open(base + rel) su Linux, con una base profonda depth cartelle:
// ".." alla radice resta alla radice, "." e le barre doppie si ignorano.
function fcResolve(depth, rel) {
  var parts = [];
  for (var i = 0; i < depth; i++) parts.push('d' + i);
  rel.split('/').forEach(function(seg){
    if (seg === '' || seg === '.') return;
    if (seg === '..') parts.pop(); else parts.push(seg);
  });
  return '/' + parts.join('/');
}

// Come inet_aton (usata da gethostbyname per gli indirizzi numerici): da 1 a 4 parti,
// decimali, ottali (0...) o esadecimali (0x...). Restituisce l'indirizzo come numero o null.
function fcInetAton(h) {
  var parts = h.split('.');
  if (parts.length > 4) return null;
  var nums = [];
  for (var i = 0; i < parts.length; i++) {
    var p = parts[i];
    if (/^0x[0-9a-f]+$/.test(p)) nums.push(parseInt(p.slice(2), 16));
    else if (/^0[0-7]*$/.test(p)) nums.push(parseInt(p, 8));
    else if (/^[1-9][0-9]*$/.test(p)) nums.push(parseInt(p, 10));
    else return null;
  }
  var n = nums.length, val = 0;
  for (i = 0; i < n - 1; i++) {
    if (nums[i] > 255) return null;
    val += nums[i] * Math.pow(256, 3 - i);
  }
  if (nums[n - 1] >= Math.pow(256, 4 - (n - 1))) return null;
  return val + nums[n - 1];
}

// Indirizzo IPv4 da numero a forma puntata.
function fcIpString(n) {
  return [Math.floor(n / 16777216), Math.floor(n / 65536) % 256, Math.floor(n / 256) % 256, n % 256].join('.');
}

// Schema, host, porta e percorso di un URL, come urllib.parse.urlsplit.
function fcSplitUrl(u) {
  var m = /^([a-z][a-z0-9+.-]*):\/\/([^\/?#]*)([^?#]*)/.exec(u);
  if (!m) return null;
  var host = m[2].replace(/^.*@/, ''), port = '';
  if (host.charAt(0) === '[') {
    var end = host.indexOf(']');
    host = end > 0 ? host.slice(1, end) : '';
  } else {
    var p = /:([0-9]*)$/.exec(host);
    if (p) { port = p[1]; host = host.slice(0, p.index); }
  }
  return { scheme: m[1], host: host, port: port, path: m[3] };
}

// true se la risposta soddisfa la regola della flag idx del lab stageId.
function fcCheck(checks, stageId, idx, given) {
  var rule = checks && checks[stageId] && checks[stageId][idx];
  var v = fcInner(given);
  if (!rule || v === null) return false;
  function H(kind, value){ return fcHash(stageId, idx, kind, value); }

  // una delle risposte accettate
  if (rule.eq) return rule.eq.indexOf(H('eq', v)) >= 0;

  // lettere seguite da un suffisso fisso (es. il metodo che il server riporta nell'errore)
  if (rule.suffix) {
    if (v.length <= rule.n || !/^[a-z]+$/.test(v.slice(0, -rule.n))) return false;
    return H('suffix', v.slice(-rule.n)) === rule.suffix;
  }

  // valore di un parametro che lo script decodifica due volte e controlla in mezzo:
  // dopo la prima decodifica non deve esserci "../", dopo la seconda il percorso
  // risolto a partire dalla cartella dello script deve essere quello atteso
  if (rule.traversal) {
    var once = fcUnquote(v, true);
    if (once.indexOf('../') >= 0) return false;
    var twice = fcUnquote(once, false).toLowerCase();
    return H('path', fcResolve(rule.depth, twice)) === rule.traversal;
  }

  // URL passato a un gateway con lista nera, verso un pannello che risponde solo alla
  // macchina stessa: schema http sulla porta 80, host scritto in una forma non in lista
  // nera che porta alla macchina (127.0.0.0/8, 0.0.0.0 o un indirizzo del server); dopo
  // la prima decodifica il percorso deve avere ancora un carattere codificato (oltre
  // alle barre), dopo la seconda deve essere quello atteso
  if (rule.local) {
    var u = fcSplitUrl(fcUnquote(v, true));
    if (!u || u.scheme !== 'http' || !u.host || (u.port && parseInt(u.port, 10) !== 80)) return false;
    if (rule.deny.indexOf(H('host', u.host)) >= 0) return false;
    var ip = fcInetAton(u.host.replace(/\.$/, ''));
    if (ip === null) return false;
    if (Math.floor(ip / 16777216) !== 127 && ip !== 0 && rule.self.indexOf(H('ip', fcIpString(ip))) < 0) return false;
    if (!/%(?!2f)[0-9a-f]{2}/.test(u.path)) return false;
    var path = fcUnquote(u.path, false).toLowerCase().replace(/\/$/, '');
    return H('path', path) === rule.local;
  }
  return false;
}

if (typeof module !== 'undefined') {
  module.exports = { fcSha256Hex: fcSha256Hex, fcHash: fcHash, fcInner: fcInner, fcUnquote: fcUnquote,
                     fcResolve: fcResolve, fcInetAton: fcInetAton, fcIpString: fcIpString, fcSplitUrl: fcSplitUrl,
                     fcCheck: fcCheck };
}
