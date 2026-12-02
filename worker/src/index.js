// Worker Get Fit : récupère les données Garmin et les sert à l'app.
// L'API personnelle Garmin fonctionne en lecture sur demande : ce Worker l'interroge
// chaque heure (cron) et garde le résultat dans KV.
// À COMPLÉTER quand la clé est générée : URL exacte des points d'accès et format
// d'authentification, d'après la documentation de l'API personnelle Garmin.

const GARMIN_BASE = 'A_REMPLIR'; // ex. URL de base de l'API personnelle Garmin

async function fetchGarmin(env, path) {
  const r = await fetch(`${GARMIN_BASE}${path}`, {
    headers: { Authorization: `Bearer ${env.GARMIN_API_KEY}` },
  });
  if (!r.ok) throw new Error(`Garmin ${path} : ${r.status}`);
  return r.json();
}

// Convertit les données Garmin au format de l'app (voir app/index.html, genDay()).
function toAppDay(activities, sleep, daily) {
  return {
    acts: activities.map(a => ({ t: a.type, mins: Math.round(a.durationSeconds / 60), src: 'garmin', hrAvg: a.averageHR })),
    sleep: sleep?.score ?? null,
    steps: daily?.steps ?? 0,
    rhr: daily?.restingHeartRate ?? null,
  };
}

async function sync(env) {
  // TODO : remplacer par les vrais points d'accès (activités, sommeil, résumé quotidien).
  const day = toAppDay([], null, null);
  const today = new Date().toLocaleDateString('fr-CA', { timeZone: 'America/Toronto' });
  await env.DATA.put(`day:${today}`, JSON.stringify(day));
}

export default {
  async scheduled(_evt, env) {
    await sync(env);
  },
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.headers.get('Authorization') !== `Bearer ${env.APP_TOKEN}`) return new Response('Non autorisé', { status: 401 });
    if (url.pathname === '/days') {
      const list = await env.DATA.list({ prefix: 'day:' });
      const days = await Promise.all(list.keys.map(async k => ({ date: k.name.slice(4), ...JSON.parse(await env.DATA.get(k.name)) })));
      return Response.json(days, { headers: { 'Access-Control-Allow-Origin': '*' } });
    }
    return new Response('Get Fit Worker', { status: 200 });
  },
};
