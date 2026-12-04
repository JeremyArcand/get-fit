/* Son du jeu : bruitages et musiques 8 bits synthétisés en direct (Web Audio), aucun fichier.
   Son.sfx(nom, rareté?) · Son.musique(thème|null) · Son.mode() → 'tout' | 'sons' | 'muet' · Son.basculer()
   Le navigateur n'autorise le son qu'après un premier toucher : le contexte audio démarre à ce moment-là. */
const Son = (() => {
 let ctx = null, maitre, busSfx, busMus, bruit = null, mode = 'tout';
 try { mode = localStorage.getItem('getfit-son') || 'tout'; } catch (e) {}
 const VOL_SFX = .45, VOL_MUS = .22;

 function demarrer() {
  if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  ctx = new AC();
  maitre = ctx.createDynamicsCompressor(); maitre.threshold.value = -14; maitre.ratio.value = 4; maitre.connect(ctx.destination);
  busSfx = ctx.createGain(); busSfx.connect(maitre); busMus = ctx.createGain(); busMus.connect(maitre);
  appliquer();
  const n = ctx.sampleRate; bruit = ctx.createBuffer(1, n, n); const d = bruit.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
  if (voulu) { const t = voulu; voulu = null; musique(t); }
 }
 ['pointerdown', 'keydown', 'touchstart'].forEach(e => addEventListener(e, demarrer, { capture: true, passive: true }));
 document.addEventListener('visibilitychange', () => { if (!ctx) return; document.hidden ? ctx.suspend() : ctx.resume(); });

 function appliquer() {
  if (!ctx) return; const t = ctx.currentTime;
  busSfx.gain.setTargetAtTime(mode === 'muet' ? 0 : VOL_SFX, t, .05);
  busMus.gain.setTargetAtTime(mode === 'tout' ? VOL_MUS : 0, t, .3);
 }

 /* ---------- briques ---------- */
 const hz = m => 440 * Math.pow(2, (m - 69) / 12);
 function note(t, f, dur, type = 'square', vol = .3, dest = busSfx, glisse = null, attaque = .004) {
  const o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(f, t); if (glisse) o.frequency.exponentialRampToValueAtTime(glisse, t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + attaque); g.gain.setTargetAtTime(vol * .55, t + attaque, dur * .3);
  g.gain.setTargetAtTime(0, t + dur, .03);
  o.connect(g); g.connect(dest); o.start(t); o.stop(t + dur + .2);
 }
 function souffle(t, dur, vol = .3, filtre = 'bandpass', fq = 1500, dest = busSfx, fq2 = null, q = 1) {
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = bruit; s.loop = true; f.type = filtre; f.frequency.setValueAtTime(fq, t); f.Q.value = q; if (fq2) f.frequency.exponentialRampToValueAtTime(fq2, t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + dur);
  s.connect(f); f.connect(g); g.connect(dest); s.start(t, Math.random() * .5); s.stop(t + dur + .05);
 }
 const arpege = (t, notes, pas, type, vol, dur) => notes.forEach((m, i) => note(t + i * pas, hz(m), dur || pas * 1.1, type, vol));

 /* ---------- bruitages ---------- */
 const SFX = {
  clic: t => note(t, 1320, .03, 'square', .08),
  cui: t => { note(t, 2400, .05, 'sine', .05); note(t + .07, 2900, .04, 'sine', .05); note(t + .2, 2600, .05, 'sine', .04); },
  envol: t => { for (let k = 0; k < 4; k++) note(t + k * .035, 700 + k * 180, .03, 'triangle', .05); },
  pas: t => { note(t, 392, .05, 'triangle', .09); note(t + .06, 523, .05, 'triangle', .07); },
  ouvrir: t => { note(t, 660, .05, 'square', .12); note(t + .05, 990, .07, 'square', .12); },
  fermer: t => { note(t, 880, .05, 'square', .1); note(t + .05, 587, .07, 'square', .1); },
  coup: t => { souffle(t, .09, .5, 'bandpass', 1400, busSfx, 500); note(t, 240, .09, 'square', .3, busSfx, 90); },
  crit: t => { SFX.coup(t); note(t + .03, 1760, .12, 'square', .18); note(t + .08, 2637, .14, 'triangle', .2); },
  fort: t => { souffle(t, .22, .6, 'lowpass', 1800, busSfx, 200); note(t, 160, .2, 'square', .35, busSfx, 50); note(t, 80, .25, 'sine', .5, busSfx, 40); },
  garde: t => { note(t, 660, .18, 'triangle', .3); note(t, 1047, .22, 'square', .1); souffle(t, .06, .25, 'highpass', 4000); },
  touche: t => { note(t, 200, .14, 'square', .3, busSfx, 70); souffle(t, .12, .35, 'lowpass', 900); },
  victoire: t => { arpege(t, [72, 76, 79, 84], .09, 'square', .22); arpege(t + .4, [79, 84, 88], 0, 'triangle', .22, .5); note(t + .4, hz(60), .5, 'triangle', .3); },
  defaite: t => arpege(t, [67, 64, 60, 55], .16, 'triangle', .3, .2),
  fuite: t => { souffle(t, .35, .4, 'bandpass', 600, busSfx, 3000, 2); arpege(t, [72, 69, 65], .07, 'square', .12); },
  or: t => { note(t, hz(83), .06, 'square', .18); note(t + .06, hz(88), .22, 'square', .18); },
  butin: (t, r = 0) => { const L = [[72, 76, 79], [72, 76, 79, 84], [71, 74, 79, 83, 86], [69, 72, 76, 81, 84, 88], [72, 76, 79, 84, 88, 91, 96]][r]; arpege(t, L, .07, 'square', .18);
   for (let i = 0; i < r * 3; i++) note(t + .15 + i * .05, hz(96 + (i * 5) % 12), .05, 'triangle', .1); },
  equiper: t => { souffle(t, .07, .4, 'highpass', 3000); note(t, 330, .08, 'triangle', .3); note(t + .05, 494, .1, 'square', .12); },
  retirer: t => { souffle(t, .06, .3, 'highpass', 2500); note(t, 392, .06, 'triangle', .25); note(t + .05, 262, .09, 'triangle', .25); },
  marteau: t => { for (let i = 0; i < 2; i++) { const u = t + i * .16; note(u, 1568, .25, 'triangle', .22); note(u, 2350, .18, 'square', .06); souffle(u, .05, .4, 'highpass', 5000); } },
  coffre: t => { souffle(t, .3, .25, 'bandpass', 400, busSfx, 900, 6); arpege(t + .25, [76, 79, 84, 88], .06, 'square', .15); },
  talent: t => { for (let i = 0; i < 10; i++) note(t + i * .035, hz(72 + i * 2), .08, 'triangle', .14); },
  defi: t => { arpege(t, [67, 67, 67, 72], .1, 'square', .2); note(t + .4, hz(76), .35, 'square', .2); },
  portail: t => { souffle(t, .9, .35, 'bandpass', 300, busSfx, 4000, 3); for (let i = 0; i < 8; i++) note(t + .3 + i * .06, hz(84 + (i % 4) * 4), .1, 'triangle', .08); },
  carte: t => { souffle(t, .12, .3, 'bandpass', 2500, busSfx, 1200, 1.5); souffle(t + .1, .1, .25, 'bandpass', 1800, busSfx, 3000, 1.5); },
  esquive: t => { souffle(t, .18, .35, 'bandpass', 900, busSfx, 4000, 2); note(t + .02, 880, .08, 'triangle', .12, busSfx, 1320); },
  prise: t => note(t, 523, .06, 'square', .12, busSfx, 784),
  pas: t => souffle(t, .05, .12, 'lowpass', 700),
  niveau: t => { arpege(t, [60, 64, 67, 72, 76, 79, 84], .06, 'square', .2); note(t + .45, hz(84), .5, 'triangle', .25); note(t + .45, hz(72), .5, 'square', .1); },
  pierre: t => note(t, 220, .07, 'square', .12),
 };
 let dernier = {};
 function sfx(nom, r) {
  if (!ctx || mode === 'muet' || !SFX[nom]) return;
  const now = ctx.currentTime; if (dernier[nom] && now - dernier[nom] < .04) return; dernier[nom] = now;
  SFX[nom](now + .005, r);
 }

 /* ---------- musiques ----------
    Chaque thème : tempo, tonique (MIDI), gamme, mélodie et basse en degrés (0-9 puis a b c ; '.' silence, '-' tenue),
    batterie (k grosse caisse, s caisse claire, h charleston). 4 mesures de 16 doubles-croches, en boucle. */
 const G = { maj: [0, 2, 4, 5, 7, 9, 11], min: [0, 2, 3, 5, 7, 8, 10], dor: [0, 2, 3, 5, 7, 9, 10], phr: [0, 1, 3, 5, 7, 8, 10], lyd: [0, 2, 4, 6, 7, 9, 11], penta: [0, 2, 4, 7, 9], hmin: [0, 2, 3, 5, 7, 8, 11] };
 const T = {
  village: { bpm: 100, r: 60, g: 'maj', lead: 'square', bas: 'triangle',
   mel: '4-.45-4-2-..0-..' + '1-.12-1-0-----..' + '4-.45-7-9-7-5-4-' + '2-4-2-1---0---..',
   bass: '0---4---0---4---' + '3---5---4-------' + '0---4---5---3---' + '4---4---0---0---',
   drum: 'k...h...k.k.h...' + 'k...h...k.k.h...' + 'k...h...k.k.h...' + 'k...h...k.h.h.h.' },
  arcadie: { bpm: 92, r: 62, g: 'penta', lead: 'triangle', bas: 'triangle',
   mel: '2-3-4---3-2-1---' + '0-1-2-3-4-------' + '5-4-3---2-3-4---' + '3-2-1-0---------',
   bass: '0-------2-------' + '3-------1-------' + '0-------2-------' + '3-------0-------',
   drum: 'k.....h.k.....h.' + 'k.....h.k...h.h.' + 'k.....h.k.....h.' + 'k.....h.k.h.h.h.' },
  parnasse: { bpm: 76, r: 57, g: 'min', lead: 'triangle', bas: 'sine',
   mel: '4---------3-2---' + '1-------0-------' + '4---------5-6---' + '7-------4-------',
   bass: '0---------------' + '5---------------' + '3---------------' + '4---------------',
   drum: 'k.......h.......' + 'k.......h.......' + 'k.......h.......' + 'k.......h...h...' },
  volcan: { bpm: 128, r: 52, g: 'phr', lead: 'square', bas: 'sawtooth',
   mel: '0.0.1.0.3-2-1-0.' + '0.0.1.0.4-3-1---' + '7.7.8.7.6-5-4-3.' + '4-3-1-0-1---0---',
   bass: '0.0.0.0.0.0.1.0.' + '0.0.0.0.1.1.0.0.' + '3.3.3.3.4.4.3.3.' + '1.1.1.1.0.0.0.0.',
   drum: 'k.h.s.h.k.k.s.h.' + 'k.h.s.h.k.k.s.h.' + 'k.h.s.h.k.k.s.h.' + 'k.k.s.k.k.s.s.s.' },
  crete: { bpm: 104, r: 62, g: 'dor', lead: 'square', bas: 'triangle',
   mel: '0-2-3-4---3-2-0-' + '1-2-3---2-1-0---' + '4-5-6-7---6-5-4-' + '3-2-1-2---0-----',
   bass: '0---0-4-0---0-4-' + '3---3-6-3---3-6-' + '1---1-5-1---1-5-' + '4---4-0-0---0---',
   drum: 'k..hk.s.k..hk.s.' + 'k..hk.s.k..hk.s.' + 'k..hk.s.k..hk.s.' + 'k..hk.s.k.s.s.s.' },
  olympe: { bpm: 96, r: 65, g: 'lyd', lead: 'triangle', bas: 'triangle',
   mel: '4-----6-7-----9-' + '7---6---4-------' + '3-----4-6-----7-' + '9---a---b-------',
   bass: '0-------4-------' + '1-------5-------' + '0-------4-------' + '1-------0-------',
   drum: 'k.......h...h...' + 'k.......h...h...' + 'k.......h...h...' + 'k.......h.h.h.h.' },
  enfers: { bpm: 70, r: 50, g: 'hmin', lead: 'triangle', bas: 'sawtooth',
   mel: '0-------1---0---' + '6-------5---4---' + '0-------1---3---' + '2-----1-0-------',
   bass: '0---------------' + '5---------------' + '3---------------' + '4-------0-------',
   drum: 'k...........s...' + 'k...........s...' + 'k...........s...' + 'k.......k...s...' },
  combat: { bpm: 150, r: 57, g: 'min', lead: 'square', bas: 'triangle',
   mel: '0.0.2.3.4-.4.3.2' + '3.3.4.5.6-.5.4.3' + '4.4.6.7.8-.7.6.5' + '6-5-4-3-2-1-0---',
   bass: '0.0.0.0.0.0.0.0.' + '5.5.5.5.5.5.5.5.' + '3.3.3.3.3.3.3.3.' + '4.4.4.4.4.4.4.4.',
   drum: 'k.h.s.h.k.h.s.h.' + 'k.h.s.h.k.h.s.h.' + 'k.h.s.h.k.h.s.h.' + 'k.h.s.hkk.s.s.s.' },
  boss: { bpm: 164, r: 52, g: 'hmin', lead: 'sawtooth', bas: 'square',
   mel: '0.0.0.1.0.0.0.6.' + '0.0.0.1.2-1-0-6.' + '4.4.4.5.4.4.4.3.' + '2-3-4-5-6-5-4---',
   bass: '0.0.0.0.0.0.0.0.' + '0.0.0.0.0.0.0.0.' + '3.3.3.3.3.3.3.3.' + '4.4.4.4.6.6.6.6.',
   drum: 'k.hsk.hsk.hsk.hs' + 'k.hsk.hsk.hsk.hs' + 'k.hsk.hsk.hsk.hs' + 'kkskkskkskksssss' },
 };
 const deg = (th, ch, oct) => { const g = G[th.g], v = parseInt(ch, 36); return th.r + oct * 12 + 12 * Math.floor(v / g.length) + g[v % g.length]; };
 const tenue = (s, i) => { let n = 1; while (s[i + n] === '-') n++; return n; };

 let theme = null, voulu = null, pas = 0, prochain = 0, minuteur = null, busTheme = null;
 function planifier() {
  const th = T[theme]; if (!th || !ctx) return;
  const d = 60 / th.bpm / 4, len = th.mel.length;
  while (prochain < ctx.currentTime + .12) {
   const i = pas % len, t = prochain, m = th.mel[i], b = th.bass[i % th.bass.length], k = th.drum[i % th.drum.length];
   if (m && /[0-9a-z]/.test(m)) note(t, hz(deg(th, m, 1)), d * tenue(th.mel, i) * .92, th.lead, th.lead === 'square' || th.lead === 'sawtooth' ? .07 : .16, busTheme);
   if (b && /[0-9a-z]/.test(b)) note(t, hz(deg(th, b, -1)), d * tenue(th.bass, i % th.bass.length) * .9, th.bas, th.bas === 'triangle' || th.bas === 'sine' ? .22 : .06, busTheme);
   if (k === 'k') note(t, 140, .1, 'sine', .35, busTheme, 45);
   if (k === 's') souffle(t, .09, .16, 'bandpass', 1900, busTheme);
   if (k === 'h') souffle(t, .03, .07, 'highpass', 7000, busTheme);
   pas++; prochain += d;
  }
 }
 function musique(nom) {
  if (!ctx) { voulu = nom; return; }
  if (nom === theme) return;
  const t = ctx.currentTime;
  if (busTheme) { const vieux = busTheme; vieux.gain.setTargetAtTime(0, t, .25); setTimeout(() => vieux.disconnect(), 1500); }
  clearInterval(minuteur); theme = nom && T[nom] ? nom : null; busTheme = null;
  if (!theme) return;
  busTheme = ctx.createGain(); busTheme.gain.setValueAtTime(0, t); busTheme.gain.setTargetAtTime(1, t + .2, .4); busTheme.connect(busMus);
  pas = 0; prochain = t + .25; planifier(); minuteur = setInterval(planifier, 30);
 }
 function basculer() { mode = mode === 'tout' ? 'sons' : mode === 'sons' ? 'muet' : 'tout'; try { localStorage.setItem('getfit-son', mode); } catch (e) {} demarrer(); appliquer(); return mode; }
 return { sfx, musique, basculer, mode: () => mode, get theme() { return theme || voulu; } };
})();
