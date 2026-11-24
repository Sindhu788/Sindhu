// SINDHU scan trigger: Cloudflare Workers cron (free plan). NOT deployed by this repo; the owner pastes it into a Worker.
// Variables to set in the Worker (Settings > Variables): SINDHU_BASE_URL (plain variable, e.g. your Render URL) and
// SINDHU_CRON_SECRET (type "Secret"; the same value as the SINDHU_CRON_SECRET env var on Render). Never put the value in this file.
// Cron trigger: "*/5 * * * *". The call wakes a sleeping server; the server runs at most one scan per 5-minute slot (idempotent) and
// only if the flag nx_scan_trigger is on. Two schedulers at once are safe for that reason.
export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(trigger(env));
  },
  async fetch(request, env) {                       // optional manual test: open the Worker URL in a browser
    return new Response(await trigger(env), { headers: { "content-type": "text/plain" } });
  },
};

async function trigger(env) {
  if (!env.SINDHU_BASE_URL || !env.SINDHU_CRON_SECRET) return "missing SINDHU_BASE_URL or SINDHU_CRON_SECRET";
  const url = env.SINDHU_BASE_URL.replace(/\/+$/, "") + "/internal/nx/scan-trigger";
  const started = Date.now();
  try {
    // A cold start can take about a minute: wait up to 90 s, then give up quietly (the next slot tries again).
    const res = await fetch(url, { method: "POST", headers: { "X-Sindhu-Cron": env.SINDHU_CRON_SECRET }, signal: AbortSignal.timeout(90000) });
    const body = (await res.text()).slice(0, 200);
    return `status ${res.status} in ${Date.now() - started} ms: ${body}`;
  } catch (e) {
    return `failed after ${Date.now() - started} ms: ${e && e.name ? e.name : "error"}`;
  }
}
