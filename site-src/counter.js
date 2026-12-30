/* The editorial calendar is Eastern time. No analytics, storage, or network. */
(() => {
  const counter = document.querySelector('[data-last]');
  if (!counter) return;
  const calendar = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' });
  const last = Date.parse(counter.dataset.last + 'T00:00:00Z');
  function paint() {
    const parts = Object.fromEntries(calendar.formatToParts(new Date()).map(v => [v.type, v.value]));
    const now = Date.UTC(+parts.year, +parts.month - 1, +parts.day);
    const days = Math.max(0, Math.round((now - last) / 86400000));
    if (counter.textContent !== String(days)) counter.textContent = String(days);
  }
  paint(); document.addEventListener('visibilitychange', paint); window.addEventListener('pageshow', paint); setInterval(paint, 30000);
})();
