// Chapter 14 browser evidence for NFR.2 and NFR.1 (PR #29 review).
// Paste into the console of http://127.0.0.1:8000 with the page in front.
// No product code is changed; these functions only observe the page.
//
// NFR.2  startRefreshLog() logs, for each automatic refresh:
//   received_epoch_ms   the /api/live response arrived (page's own fetch)
//   displayed_epoch_ms  the new status was written to the lot list AND the
//                       browser painted that frame (two requestAnimationFrame)
//   source_as_of        newest simulated observation time in the response
//   lots_text           the lot list text the driver saw after the refresh
//   updated_text, visibility, focused
// Read window.__nfr2 after at least 11 refreshes (10 intervals).
// Install it right after loading the page; the first refresh is logged when
// the page next writes the lot list.
//
// NFR.1  await measureCorrectDisplay(REQUESTS, {runs: 30, gapMs: 2000}) runs
// each request through the page's own search() path, as
// scripts/measure_display.js does, and adds, per run:
//   expected_primary / expected_backup  from scripts/ch14_nfr1_oracle.py,
//                                       called just before the request
//   shown_primary / shown_backup        lot IDs of the PRIMARY / BACKUP cards
//                                       painted on the page

function startRefreshLog() {
  // A refresh counts as shown when the lot list is rewritten with data whose
  // newest observation time differs from the one shown before. The response
  // time is matched by that observation time, not by order, so a response
  // and a repaint are never paired with the wrong refresh.
  window.__nfr2 = [];
  const receivedAt = {};
  let lastShown = null;
  const nativeFetch = window.fetch;
  window.fetch = async (...args) => {
    const response = await nativeFetch(...args);
    if (String(args[0]).endsWith("/api/live")) {
      const received = Date.now();
      response.clone().json().then((body) => { receivedAt[body.rounds[body.rounds.length - 1].as_of] = received; });
    }
    return response;
  };
  const nextPaint = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  new MutationObserver(async () => {
    const asOf = live && live.rounds[live.rounds.length - 1].as_of;  // the data the page just rendered
    if (!asOf || asOf === lastShown) return;
    lastShown = asOf;
    await nextPaint();
    window.__nfr2.push({
      received_epoch_ms: receivedAt[asOf] ?? null,
      displayed_epoch_ms: Date.now(),
      source_as_of: asOf,
      lots_text: document.getElementById("lots").innerText.replace(/\s+/g, " ").slice(0, 160),
      updated_text: document.getElementById("updated-text").textContent,
      visibility: document.visibilityState,
      focused: document.hasFocus(),
    });
  }).observe(document.getElementById("lots"), { childList: true, subtree: true });
}

async function measureCorrectDisplay(requests, { runs = 30, gapMs = 2000, oracle = "http://127.0.0.1:8001" } = {}) {
  const pad = (n) => String(n).padStart(2, "0");
  const isoLocal = (d) => {
    const off = -d.getTimezoneOffset();
    const sign = off >= 0 ? "+" : "-";
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}:00` +
      `${sign}${pad(Math.floor(Math.abs(off) / 60))}:${pad(Math.abs(off) % 60)}`;
  };
  const nextPaint = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const idOf = Object.fromEntries(Object.entries(live.lot_names).map(([id, name]) => [name, id]));
  const cards = document.getElementById("cards");
  const shownId = (role) => {
    const card = cards.querySelector(`article.card.${role}`);
    return card ? idOf[card.querySelector("h3").textContent.trim()] || card.querySelector("h3").textContent.trim() : "";
  };
  const rows = [];
  for (let i = 0; i < runs; i++) {
    const request = requests[i % requests.length];
    const form = request.form;
    if (gapMs) await new Promise((r) => setTimeout(r, gapMs));
    const start = new Date();
    start.setSeconds(0, 0);
    const arrive = new Date(start.getTime() + form.arrive_in_minutes * 60000);
    const leave = new Date(arrive.getTime() + form.stay_minutes * 60000);
    const trip = {
      destination: form.destination, arrival_time: isoLocal(arrive), departure_time: isoLocal(leave),
      vehicle_category: form.vehicle_category, declared_eligibility: form.declared_eligibility,
      access_needs: form.access_needs,
    };
    const expected = await (await fetch(oracle, { method: "POST", body: JSON.stringify(trip) })).json();
    cards.innerHTML = "";
    performance.clearResourceTimings();
    const t0 = performance.now();
    await search(trip);
    const tDom = performance.now();
    await nextPaint();
    const tPaint = performance.now();
    const res = performance.getEntriesByType("resource").filter((e) => e.name.endsWith("/api/confirm")).pop();
    rows.push({
      run: i + 1,
      request_id: request.id,
      requested_at: new Date().toISOString(),
      fetch_ms: res ? +(res.responseEnd - res.startTime).toFixed(1) : null,
      dom_ms: +(tDom - t0).toFixed(1),
      display_ms: +(tPaint - t0).toFixed(1),
      cards: cards.querySelectorAll("article.card").length,
      results_visible: !document.getElementById("results-view").hidden && !document.getElementById("plan-overlay").hidden,
      expected_primary: expected.expected_primary,
      expected_backup: expected.expected_backup,
      shown_primary: shownId("primary"),
      shown_backup: shownId("backup"),
      visibility: document.visibilityState,
    });
  }
  return rows;
}
