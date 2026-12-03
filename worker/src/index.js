// Worker Get Fit : va chercher tes données Garmin (API personnelle) et les sert à l'app.
// - Chaque heure (cron), il relit les 3 derniers jours chez Garmin et les range dans KV.
// - L'app lit GET /days (jeton APP_TOKEN obligatoire).
// Secrets (jamais dans le dépôt) : GARMIN_API_KEY (clé personnelle Garmin), APP_TOKEN (mot de passe partagé avec l'app).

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
async function jeton(env, force) {
  if (!force) {
    const c = await env.DATA.get('garmin:token', 'json');
    if (c && c.exp > Date.now() + 60_000) return c.value;
  }
  const r = await fetch(API + TOKEN_PATH, { method: 'POST', headers: { Authorization: `ApiKey ${env.GARMIN_API_KEY}`, Accept: '*/*' } });
  if (!r.ok) throw new Error(`Jeton Garmin refusé (HTTP ${r.status}) : la clé est peut-être expirée`);
  const value = (await r.text()).trim();
  let exp = Date.now() + 3_600_000;
  try { exp = JSON.parse(atob(value.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).exp * 1000; } catch {}
  await env.DATA.put('garmin:token', JSON.stringify({ value, exp }), { expirationTtl: Math.max(60, Math.floor((exp - Date.now()) / 1000)) });
  return value;
}

async function garmin(env, path) {
  let t = await jeton(env);
  let r = await fetch(API + path, { headers: { Authorization: `Bearer ${t}`, Accept: 'application/json' } });
  if (r.status === 401) { t = await jeton(env, true); r = await fetch(API + path, { headers: { Authorization: `Bearer ${t}`, Accept: 'application/json' } }); }
  if (r.status === 429) throw new Error('Garmin : trop de requêtes, on réessaiera à la prochaine heure');
  if (!r.ok) throw new Error(`Garmin ${path.split('?')[0]} : HTTP ${r.status}`);
  return r.json();
}

// Relit [debut, fin] chez Garmin et écrit un enregistrement par jour dans KV.
async function sync(env, nbJours = 3) {
  const fin = jour(), debut = moins(fin, nbJours - 1), jours = {};
  for (let k = 0; k < nbJours; k++) jours[moins(fin, k)] = { acts: [], sleep: null, sleepMin: null, steps: 0, rhr: null, bb: null };

  // 1) activités (séances)
  const acts = await garmin(env, `/activitylist-service/activities/search/activities?startDate=${debut}&endDate=${fin}&limit=100`);
  for (const a of acts || []) {
    const d = (a.startTimeLocal || '').slice(0, 10);
    if (!jours[d]) continue;
    jours[d].acts.push({ id: a.activityId, t: typeApp(a.activityType?.typeKey), g: a.activityType?.typeKey, mins: Math.round((a.duration || 0) / 60), src: 'garmin', hrAvg: a.averageHR ?? null, kcal: a.calories ?? null });
  }
  // 2) sommeil (31 jours max par requête)
  for (let s = 0; s < nbJours; s += 31) {
    const a = moins(fin, Math.min(nbJours - 1, s + 30)), b = moins(fin, s);
    const nuits = await garmin(env, `/sleep-service/sleep/dailySleepSummariesByDate?startDate=${a}&endDate=${b}`);
    for (const n of nuits || []) if (jours[n.calendarDate]) {
      jours[n.calendarDate].sleep = n.sleepScores?.overall?.value ?? null;
      jours[n.calendarDate].sleepMin = n.sleepTimeSeconds ? Math.round(n.sleepTimeSeconds / 60) : null;
    }
  }
  // 3) résumé quotidien : pas, FC au repos, Body Battery (un appel par jour)
  for (const d of Object.keys(jours)) {
    const u = await garmin(env, `/usersummary-service/usersummary/daily?calendarDate=${d}`);
    jours[d].steps = u?.totalSteps ?? 0;
    jours[d].rhr = u?.restingHeartRate ?? null;
    jours[d].bb = u?.bodyBatteryHighestValue ?? null;
  }
  for (const [d, v] of Object.entries(jours)) await env.DATA.put(`day:${d}`, JSON.stringify(v));
  await env.DATA.put('garmin:status', JSON.stringify({ ok: true, at: new Date().toISOString(), jours: nbJours }));
  return jours;
}

const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Allow-Methods': 'GET, PUT, OPTIONS' };
const json = (o, status = 200) => Response.json(o, { status, headers: CORS });

export default {
  async scheduled(_evt, env, ctx) {
    ctx.waitUntil(sync(env, 3).catch(e => env.DATA.put('garmin:status', JSON.stringify({ ok: false, at: new Date().toISOString(), erreur: e.message }))));
  },
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    if (!env.APP_TOKEN || req.headers.get('Authorization') !== `Bearer ${env.APP_TOKEN}`) return json({ erreur: 'Non autorisé' }, 401);
    const url = new URL(req.url);
    try {
      // Jours enregistrés (optionnel : ?from=AAAA-MM-JJ)
      if (url.pathname === '/days') {
        const from = url.searchParams.get('from') || '0000';
        const days = []; let cursor;
        do {
          const l = await env.DATA.list({ prefix: 'day:', cursor }); cursor = l.list_complete ? null : l.cursor;
          for (const k of l.keys) if (k.name.slice(4) >= from) days.push({ date: k.name.slice(4), ...(await env.DATA.get(k.name, 'json')) });
        } while (cursor);
        return json(days.sort((a, b) => a.date.localeCompare(b.date)));
      }
      // Synchro immédiate (ex. ?days=42 la première fois ; 45 jours max : limite de 50 requêtes par appel du plan gratuit)
      if (url.pathname === '/sync') {
        const n = Math.max(1, Math.min(45, +url.searchParams.get('days') || 3));
        const j = await sync(env, n);
        return json({ ok: true, jours: Object.keys(j).length, seances: Object.values(j).reduce((s, d) => s + d.acts.length, 0) });
      }
      // Partie de jeu (or, objets, talents, étapes…) : la même sur tous tes appareils
      if (url.pathname === '/save') {
        if (req.method === 'PUT') {
          const txt = await req.text();
          if (txt.length > 300_000) return json({ erreur: 'Sauvegarde trop grosse' }, 413);
          const o = JSON.parse(txt);
          const old = await env.DATA.get('save', 'json');
          if (old && (old.t || 0) > (o.t || 0)) return json({ ok: false, plusRecente: true, t: old.t });
          await env.DATA.put('save', JSON.stringify(o));
          return json({ ok: true, t: o.t });
        }
        return json((await env.DATA.get('save', 'json')) || {});
      }
      if (url.pathname === '/status') return json((await env.DATA.get('garmin:status', 'json')) || { ok: null, info: 'Aucune synchro encore' });
      return json({ app: 'Get Fit Worker', routes: ['/days', '/sync?days=42', '/status', '/save'] });
    } catch (e) {
      await env.DATA.put('garmin:status', JSON.stringify({ ok: false, at: new Date().toISOString(), erreur: e.message }));
      return json({ ok: false, erreur: e.message }, 502);
    }
  },
};
