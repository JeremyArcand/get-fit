// Worker Get Fit : va chercher tes données Garmin (API personnelle) et les sert à l'app.
// - Chaque heure (cron), il relit les 3 derniers jours chez Garmin et les range dans KV.
// - L'app lit GET /days (jeton APP_TOKEN obligatoire).
// Secrets (jamais dans le dépôt) : GARMIN_API_KEY (clé personnelle Garmin), APP_TOKEN (mot de passe partagé avec l'app).
// Plusieurs joueurs : le propriétaire garde APP_TOKEN et ses données sans préfixe. Un ami crée son compte avec
// POST /inscription {code, nom, cle} (code = secret INVITE_CODE) ; sa clé Garmin est chiffrée (secret MASTER_KEY)
// et ses données sont rangées sous « u:<id>: ». Son mot de passe est « <id>.<secret> » (seule l'empreinte est gardée).

const API = 'https://personal.connectapi.garmin.com';
const TOKEN_PATH = '/personalapitoken-service/personal-api/personal-api-key/token';
const TZ = 'America/Toronto';

// Types d'activité Garmin → types de l'app (voir MET dans app/index.html)
function typeApp(k = '') {
  if (k === 'strength_training') return 'muscu';
  if (k.includes('running')) return 'course';
  if (k.includes('hockey')) return 'hockey';
  if (k.includes('soccer') || k.includes('football')) return 'soccer';
  if (k.includes('basketball')) return 'basket';
  if (k.includes('swim')) return 'natation';
  if (k.includes('climb') || k.includes('boulder')) return 'escalade';
  if (k.includes('ski') || k.includes('snowboard')) return 'ski';
  if (k.includes('cycling') || k.includes('biking') || k.includes('ride')) return 'velo';
  if (k.includes('volleyball')) return 'volley';
  if (k.includes('tennis') || k.includes('pickleball') || k.includes('padel')) return 'tennis';
  if (k.includes('boxing') || k.includes('martial')) return 'boxe';
  return 'autre';
}

const jour = (d = new Date()) => d.toLocaleDateString('fr-CA', { timeZone: TZ }); // AAAA-MM-JJ
const moins = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() - n); return d.toISOString().slice(0, 10); };

// Jeton d'accès : la clé personnelle s'échange contre un JWT valable jusqu'à 24 h ; on le garde en cache dans KV.
async function jeton(env, U, force) {
  if (!force) {
    const c = await env.DATA.get(U.p + 'garmin:token', 'json');
    if (c && c.exp > Date.now() + 60_000) return c.value;
  }
  const r = await fetch(API + TOKEN_PATH, { method: 'POST', headers: { Authorization: `ApiKey ${U.cle}`, Accept: '*/*' } });
  if (!r.ok) throw new Error(`Jeton Garmin refusé (HTTP ${r.status}) : la clé est peut-être expirée`);
  const value = (await r.text()).trim();
  let exp = Date.now() + 3_600_000;
  try { exp = JSON.parse(atob(value.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).exp * 1000; } catch {}
  await env.DATA.put(U.p + 'garmin:token', JSON.stringify({ value, exp }), { expirationTtl: Math.max(60, Math.floor((exp - Date.now()) / 1000)) });
  return value;
}

async function garmin(env, U, path) {
  let t = await jeton(env, U);
  let r = await fetch(API + path, { headers: { Authorization: `Bearer ${t}`, Accept: 'application/json' } });
  if (r.status === 401) { t = await jeton(env, U, true); r = await fetch(API + path, { headers: { Authorization: `Bearer ${t}`, Accept: 'application/json' } }); }
  if (r.status === 429) throw new Error('Garmin : trop de requêtes, on réessaiera à la prochaine heure');
  if (!r.ok) throw new Error(`Garmin ${path.split('?')[0]} : HTTP ${r.status}`);
  return r.json();
}

// Relit [debut, fin] chez Garmin et écrit un enregistrement par jour dans KV.
async function sync(env, U, nbJours = 3) {
  const fin = jour(), debut = moins(fin, nbJours - 1), jours = {};
  for (let k = 0; k < nbJours; k++) jours[moins(fin, k)] = { acts: [], sleep: null, sleepMin: null, steps: 0, rhr: null, bb: null };

  // 1) activités (séances)
  const acts = await garmin(env, U, `/activitylist-service/activities/search/activities?startDate=${debut}&endDate=${fin}&limit=100`);
  for (const a of acts || []) {
    const d = (a.startTimeLocal || '').slice(0, 10);
    if (!jours[d]) continue;
    jours[d].acts.push({ id: a.activityId, t: typeApp(a.activityType?.typeKey), g: a.activityType?.typeKey, mins: Math.round((a.duration || 0) / 60), src: 'garmin', hrAvg: a.averageHR ?? null, kcal: a.calories ?? null });
  }
  // 2) sommeil (31 jours max par requête)
  for (let s = 0; s < nbJours; s += 31) {
    const a = moins(fin, Math.min(nbJours - 1, s + 30)), b = moins(fin, s);
    const nuits = await garmin(env, U, `/sleep-service/sleep/dailySleepSummariesByDate?startDate=${a}&endDate=${b}`);
    for (const n of nuits || []) if (jours[n.calendarDate]) {
      jours[n.calendarDate].sleep = n.sleepScores?.overall?.value ?? null;
      jours[n.calendarDate].sleepMin = n.sleepTimeSeconds ? Math.round(n.sleepTimeSeconds / 60) : null;
    }
  }
  // 3) résumé quotidien : pas, FC au repos, Body Battery (un appel par jour)
  for (const d of Object.keys(jours)) {
    const u = await garmin(env, U, `/usersummary-service/usersummary/daily?calendarDate=${d}`);
    jours[d].steps = u?.totalSteps ?? 0;
    jours[d].rhr = u?.restingHeartRate ?? null;
    jours[d].bb = u?.bodyBatteryHighestValue ?? null;
  }
  for (const [d, v] of Object.entries(jours)) await env.DATA.put(`${U.p}day:${d}`, JSON.stringify(v));
  await env.DATA.put(U.p + 'garmin:status', JSON.stringify({ ok: true, at: new Date().toISOString(), jours: nbJours }));
  return jours;
}

const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Allow-Methods': 'GET, PUT, POST, DELETE, OPTIONS' };
const json = (o, status = 200) => Response.json(o, { status, headers: CORS });

// --- comptes ---
const enc = new TextEncoder(), b64 = u => btoa(String.fromCharCode(...new Uint8Array(u))), deb64 = t => Uint8Array.from(atob(t), c => c.charCodeAt(0));
const hex = u => [...new Uint8Array(u)].map(x => x.toString(16).padStart(2, '0')).join('');
const sha = async t => hex(await crypto.subtle.digest('SHA-256', enc.encode(t)));
const egal = (a, b) => a.length === b.length && [...a].reduce((r, c, i) => r | (c.charCodeAt(0) ^ b.charCodeAt(i)), 0) === 0;
const cleAES = async env => crypto.subtle.importKey('raw', await crypto.subtle.digest('SHA-256', enc.encode(env.MASTER_KEY)), 'AES-GCM', false, ['encrypt', 'decrypt']);
async function chiffrer(env, txt) { const iv = crypto.getRandomValues(new Uint8Array(12)); return { iv: b64(iv), c: b64(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await cleAES(env), enc.encode(txt))) } }
async function dechiffrer(env, o) { return new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: deb64(o.iv) }, await cleAES(env), deb64(o.c))) }
const proprio = env => ({ id: 'proprio', p: '', cle: env.GARMIN_API_KEY });
async function joueur(env, id) { const u = await env.DATA.get('user:' + id, 'json'); return u && { id, p: `u:${id}:`, cle: await dechiffrer(env, u.cle), u } }
// Qui appelle ? APP_TOKEN = le propriétaire ; « id.secret » = un ami inscrit.
async function auth(env, req) {
  const t = (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
  if (!t) return null;
  if (env.APP_TOKEN && egal(t, env.APP_TOKEN)) return proprio(env);
  const [id, sec] = t.split('.');
  if (!id || !sec || !/^[a-z0-9]{6,16}$/.test(id)) return null;
  const u = await env.DATA.get('user:' + id, 'json');
  if (!u || !egal(await sha(sec), u.h)) return null;
  return { id, p: `u:${id}:`, cle: await dechiffrer(env, u.cle), u };
}
async function inscription(env, req) {
  if (!env.INVITE_CODE || !env.MASTER_KEY) return json({ erreur: 'Inscriptions fermées' }, 403);
  const o = await req.json().catch(() => ({}));
  if (!o.code || !egal(String(o.code), env.INVITE_CODE)) return json({ erreur: "Code d'invitation invalide" }, 403);
  const cle = String(o.cle || '').trim(), nom = String(o.nom || '').trim().slice(0, 30) || 'Héros';
  if (cle.length < 10) return json({ erreur: 'Clé Garmin manquante' }, 400);
  const nb = (await env.DATA.list({ prefix: 'user:' })).keys.length;
  if (nb >= 20) return json({ erreur: 'Trop de joueurs sur ce serveur' }, 403);
  const id = hex(crypto.getRandomValues(new Uint8Array(5))), sec = b64(crypto.getRandomValues(new Uint8Array(24))).replace(/[^A-Za-z0-9]/g, '');
  const U = { id, p: `u:${id}:`, cle };
  try { await jeton(env, U, true) } catch (e) { return json({ erreur: 'Garmin refuse cette clé : vérifie-la.' }, 400) }
  await env.DATA.put('user:' + id, JSON.stringify({ nom, h: await sha(sec), cle: await chiffrer(env, cle), cree: new Date().toISOString() }));
  return json({ ok: true, id, nom, token: `${id}.${sec}` });
}
async function tous(env) {
  const L = [proprio(env)]; let cursor;
  do { const l = await env.DATA.list({ prefix: 'user:', cursor }); cursor = l.list_complete ? null : l.cursor; for (const k of l.keys) { try { const j = await joueur(env, k.name.slice(5)); if (j) L.push(j) } catch {} } } while (cursor);
  return L.filter(U => U.cle);
}


// --- Garmin Connect Developer Program (accès « Starter ») : OAuth 2.0 PKCE + données poussées par Garmin ---
// Le joueur est reconnu par son jeton de session Supabase (connexion Google dans l'app).
// Secrets : GARMIN_CLIENT_ID et GARMIN_CLIENT_SECRET (portail développeur Garmin). Variables publiques : SB_URL, SB_KEY.
// Supabase : tables garmin_connections et garmin_days (clé secrète SB_SECRET_KEY). KV : seulement oauth:<state> = vérificateur PKCE (10 min).
const G_AUTH = 'https://connect.garmin.com/oauth2Confirm', G_TOKEN = 'https://connectapi.garmin.com/di-oauth2-service/oauth/token', G_API = 'https://apis.garmin.com/wellness-api/rest';
const APP_URL = 'https://jeremyarcand.github.io/get-fit/';
const b64url = u => b64(u).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function joueurSb(env, req) {
  const t = (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
  if (!t || t.split('.').length !== 3 || !env.SB_URL) return null;
  const r = await fetch(env.SB_URL + '/auth/v1/user', { headers: { apikey: env.SB_KEY, Authorization: 'Bearer ' + t } });
  if (!r.ok) return null;
  const u = await r.json();
  return u?.id ? { uid: u.id, email: u.email } : null;
}
// --- Stockage dans Supabase (clé secrète SB_SECRET_KEY, côté serveur seulement ; elle passe outre les règles RLS) ---
// garmin_connections : user_id, garmin_user_id, access_token, refresh_token, expires_at
// garmin_days        : user_id, date, data (jsonb : acts, sleep, sleepMin, steps, rhr, bb)
async function sbReq(env, chemin, o = {}) {
  const r = await fetch(env.SB_URL + '/rest/v1/' + chemin, { ...o, headers: { apikey: env.SB_SECRET_KEY, 'Content-Type': 'application/json', ...(o.headers || {}) } });
  if (!r.ok) throw new Error(`Supabase ${chemin.split('?')[0]} : HTTP ${r.status} ${(await r.text()).slice(0, 160)}`);
  return r.status === 204 ? null : r.json().catch(() => null);
}
const connexionDe = async (env, uid) => (await sbReq(env, `garmin_connections?user_id=eq.${uid}&select=*`))?.[0] || null;
const uidDeGarmin = async (env, gid) => (await sbReq(env, `garmin_connections?garmin_user_id=eq.${encodeURIComponent(gid)}&select=user_id`))?.[0]?.user_id || null;
const enregistrerConnexion = (env, o) => sbReq(env, 'garmin_connections?on_conflict=user_id', { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=minimal' }, body: JSON.stringify(o) });
async function jetonGarmin(env, uid) {
  const g = await connexionDe(env, uid);
  if (!g) return null;
  if (new Date(g.expires_at).getTime() > Date.now() + 600_000) return g;
  const r = await fetch(G_TOKEN, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ grant_type: 'refresh_token', client_id: env.GARMIN_CLIENT_ID, client_secret: env.GARMIN_CLIENT_SECRET, refresh_token: g.refresh_token }) });
  if (!r.ok) throw new Error(`Garmin refuse de renouveler l'accès (HTTP ${r.status})`);
  const j = await r.json();
  Object.assign(g, { access_token: j.access_token, refresh_token: j.refresh_token || g.refresh_token, expires_at: new Date(Date.now() + (j.expires_in || 86400) * 1000).toISOString() });
  await enregistrerConnexion(env, g);
  return g;
}
// Journée vide au format de l'app
const journee = () => ({ acts: [], sleep: null, sleepMin: null, steps: 0, rhr: null, bb: null });
const dateLocale = (sec, off = 0) => new Date((sec + off) * 1000).toISOString().slice(0, 10);
async function majJour(env, uid, date, f) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) return;
  const d = (await sbReq(env, `garmin_days?user_id=eq.${uid}&date=eq.${date}&select=data`))?.[0]?.data || journee();
  f(d);
  await sbReq(env, 'garmin_days?on_conflict=user_id,date', { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=minimal' }, body: JSON.stringify({ user_id: uid, date, data: d, updated_at: new Date().toISOString() }) });
}
// Garmin pousse les résumés vers POST /garmin/push : { activities:[…], dailies:[…], sleeps:[…], deregistrations:[…], userPermissionsChange:[…] }
// Mode « ping » : Garmin envoie seulement une adresse (callbackURL) ; on va chercher les résumés avec le jeton du joueur.
async function deplier(env, o) {
  const out = {};
  for (const [k, L] of Object.entries(o || {})) {
    if (!Array.isArray(L)) continue;
    out[k] = [];
    for (const x of L) {
      if (!x?.callbackURL) { out[k].push(x); continue }
      try {
        const uid = await uidDeGarmin(env, x.userId), g = uid && await jetonGarmin(env, uid);
        const r = await fetch(x.callbackURL, { headers: g ? { Authorization: 'Bearer ' + g.access_token } : {} });
        if (r.ok) { const j = await r.json(); for (const y of Array.isArray(j) ? j : []) out[k].push({ userId: x.userId, ...y }) }
      } catch (e) { console.log('ping', e.message) }
    }
  }
  return out;
}
async function recevoir(env, brut) {
  const o = await deplier(env, brut);
  const memo = {}, uidDe = async gid => gid ? (memo[gid] ??= await uidDeGarmin(env, gid)) : null;
  for (const a of [...(o.activities || []), ...(o.manuallyUpdatedActivities || [])]) {
    const uid = await uidDe(a.userId); if (!uid) continue;
    const g = String(a.activityType || '').toLowerCase();
    await majJour(env, uid, dateLocale(a.startTimeInSeconds || 0, a.startTimeOffsetInSeconds || 0), d => {
      const id = a.summaryId || a.activityId; d.acts = d.acts.filter(x => x.id !== id);
      d.acts.push({ id, t: typeApp(g), g, mins: Math.round((a.durationInSeconds || 0) / 60), src: 'garmin', hrAvg: a.averageHeartRateInBeatsPerMinute ?? null, kcal: a.activeKilocalories ?? null });
    });
  }
  for (const s of o.dailies || []) {
    const uid = await uidDe(s.userId); if (!uid) continue;
    await majJour(env, uid, s.calendarDate, d => { d.steps = s.steps ?? d.steps; d.rhr = s.restingHeartRateInBeatsPerMinute ?? d.rhr; if (s.bodyBatteryHighestValue != null) d.bb = s.bodyBatteryHighestValue });
  }
  for (const s of o.sleeps || []) {
    const uid = await uidDe(s.userId); if (!uid) continue;
    await majJour(env, uid, s.calendarDate, d => {
      d.sleepMin = s.durationInSeconds ? Math.round(s.durationInSeconds / 60) : d.sleepMin;
      const sc = s.overallSleepScore?.value ?? s.sleepScores?.overall?.value ?? s.sleepScore ?? null; if (sc != null) d.sleep = sc;
    });
  }
  for (const x of o.deregistrations || []) { const uid = await uidDe(x.userId); if (uid) await sbReq(env, `garmin_connections?user_id=eq.${uid}`, { method: 'DELETE' }) }
}
async function routesGarmin(req, env, url) {
  const p = url.pathname;
  // retour de Garmin après le consentement (navigation du navigateur, sans jeton)
  if (p === '/garmin/callback') {
    const st = url.searchParams.get('state'), code = url.searchParams.get('code'), o = st && await env.DATA.get('oauth:' + st, 'json');
    const retour = r => Response.redirect(APP_URL + '?garmin=' + r, 302);
    if (!o || !code) return retour(url.searchParams.get('error') ? 'refus' : 'erreur');
    await env.DATA.delete('oauth:' + st);
    const r = await fetch(G_TOKEN, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ grant_type: 'authorization_code', client_id: env.GARMIN_CLIENT_ID, client_secret: env.GARMIN_CLIENT_SECRET, code, code_verifier: o.v, redirect_uri: url.origin + '/garmin/callback' }) });
    if (!r.ok) return retour('erreur');
    const j = await r.json(), access = j.access_token;
    const u = await fetch(G_API + '/user/id', { headers: { Authorization: 'Bearer ' + access } }).then(x => x.ok ? x.json() : null).catch(() => null);
    if (!u?.userId) return retour('erreur');
    await enregistrerConnexion(env, { user_id: o.uid, garmin_user_id: String(u.userId), access_token: access, refresh_token: j.refresh_token, expires_at: new Date(Date.now() + (j.expires_in || 86400) * 1000).toISOString() });
    return retour('ok');
  }
  // Garmin pousse les données : on répond vite et on range en arrière-plan
  if (p === '/garmin/push' && req.method === 'POST') {
    const o = await req.json().catch(() => ({}));
    await recevoir(env, o).catch(e => console.log('push', e.message));
    return new Response('ok', { status: 200 });
  }
  const J = await joueurSb(env, req).catch(() => null);
  if (!J) return json({ erreur: 'Connecte-toi avec Google dans l\'app' }, 401);
  if (p === '/garmin/start' && req.method === 'POST') {
    if (!env.GARMIN_CLIENT_ID || !env.SB_SECRET_KEY) return json({ erreur: 'Garmin pas encore configuré sur le serveur' }, 503);
    const v = b64url(crypto.getRandomValues(new Uint8Array(48))), st = b64url(crypto.getRandomValues(new Uint8Array(18)));
    const ch = b64url(await crypto.subtle.digest('SHA-256', enc.encode(v)));
    await env.DATA.put('oauth:' + st, JSON.stringify({ uid: J.uid, v }), { expirationTtl: 600 });
    const q = new URLSearchParams({ response_type: 'code', client_id: env.GARMIN_CLIENT_ID, code_challenge: ch, code_challenge_method: 'S256', redirect_uri: url.origin + '/garmin/callback', state: st });
    return json({ url: G_AUTH + '?' + q });
  }
  if (p === '/garmin/status') { const g = await connexionDe(env, J.uid); return json({ connecte: !!g, depuis: g?.created_at || null }) }
  if (p === '/garmin/days') {
    const from = url.searchParams.get('from') || '2000-01-01';
    const L = await sbReq(env, `garmin_days?user_id=eq.${J.uid}&date=gte.${from}&select=date,data&order=date`);
    return json((L || []).map(x => ({ date: x.date, ...x.data })));
  }
  // déconnecter Garmin (Garmin exige de le prévenir) ; ?tout=1 efface aussi les journées reçues
  if (p === '/garmin/connexion' && req.method === 'DELETE') {
    const g = await jetonGarmin(env, J.uid).catch(() => null);
    if (g) await fetch(G_API + '/user/registration', { method: 'DELETE', headers: { Authorization: 'Bearer ' + g.access_token } }).catch(() => {});
    await sbReq(env, `garmin_connections?user_id=eq.${J.uid}`, { method: 'DELETE' });
    if (url.searchParams.get('tout')) await sbReq(env, `garmin_days?user_id=eq.${J.uid}`, { method: 'DELETE' });
    return json({ ok: true });
  }
  return json({ erreur: 'Route inconnue' }, 404);
}

export default {
  async scheduled(_evt, env, ctx) {
    ctx.waitUntil((async () => { for (const U of await tous(env)) await sync(env, U, 3).catch(e => env.DATA.put(U.p + 'garmin:status', JSON.stringify({ ok: false, at: new Date().toISOString(), erreur: e.message }))); })());
  },
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    const url = new URL(req.url);
    if (url.pathname === '/inscription' && req.method === 'POST') return inscription(env, req);
    if (url.pathname.startsWith('/garmin/')) { try { return await routesGarmin(req, env, url) } catch (e) { return json({ erreur: e.message }, 502) } }
    const U = await auth(env, req).catch(() => null);
    if (!U) return json({ erreur: 'Non autorisé' }, 401);
    try {
      // Jours enregistrés (optionnel : ?from=AAAA-MM-JJ)
      if (url.pathname === '/days') {
        const from = url.searchParams.get('from') || '0000';
        const days = []; let cursor;
        do {
          const l = await env.DATA.list({ prefix: U.p + 'day:', cursor }); cursor = l.list_complete ? null : l.cursor;
          for (const k of l.keys) { const d = k.name.slice(U.p.length + 4); if (d >= from) days.push({ date: d, ...(await env.DATA.get(k.name, 'json')) }) }
        } while (cursor);
        return json(days.sort((a, b) => a.date.localeCompare(b.date)));
      }
      // Synchro immédiate (ex. ?days=42 la première fois ; 45 jours max : limite de 50 requêtes par appel du plan gratuit)
      if (url.pathname === '/sync') {
        const n = Math.max(1, Math.min(45, +url.searchParams.get('days') || 3));
        const j = await sync(env, U, n);
        return json({ ok: true, jours: Object.keys(j).length, seances: Object.values(j).reduce((s, d) => s + d.acts.length, 0) });
      }
      // Partie de jeu (or, objets, talents, étapes…) : la même sur tous tes appareils
      if (url.pathname === '/save') {
        if (req.method === 'PUT') {
          const txt = await req.text();
          if (txt.length > 300_000) return json({ erreur: 'Sauvegarde trop grosse' }, 413);
          const o = JSON.parse(txt);
          const old = await env.DATA.get(U.p + 'save', 'json');
          if (old && (old.t || 0) > (o.t || 0)) return json({ ok: false, plusRecente: true, t: old.t });
          await env.DATA.put(U.p + 'save', JSON.stringify(o));
          return json({ ok: true, t: o.t });
        }
        return json((await env.DATA.get(U.p + 'save', 'json')) || {});
      }
      if (url.pathname === '/status') return json({ ...((await env.DATA.get(U.p + 'garmin:status', 'json')) || { ok: null, info: 'Aucune synchro encore' }), joueur: U.u?.nom || 'proprio' });
      // un ami peut supprimer son compte et toutes ses données
      if (url.pathname === '/compte' && req.method === 'DELETE' && U.p) { let c; do { const l = await env.DATA.list({ prefix: U.p, cursor: c }); c = l.list_complete ? null : l.cursor; for (const k of l.keys) await env.DATA.delete(k.name) } while (c); await env.DATA.delete('user:' + U.id); return json({ ok: true }) }
      return json({ app: 'Get Fit Worker', routes: ['/days', '/sync?days=42', '/status', '/save', 'POST /inscription', 'DELETE /compte'] });
    } catch (e) {
      await env.DATA.put(U.p + 'garmin:status', JSON.stringify({ ok: false, at: new Date().toISOString(), erreur: e.message }));
      return json({ ok: false, erreur: e.message }, 502);
    }
  },
};
