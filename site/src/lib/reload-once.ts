/**
 * Runs in the page before anything else. A page starts with a few scripts and one style sheet, and when one of them does not
 * arrive, on a train or behind an office proxy, the page loads itself once more. A page that was reloaded is left alone.
 */
export const reloadOnce = `addEventListener('error', function (event) {
  var file = event.target;
  if (!file || !(file.tagName === 'SCRIPT' || file.rel === 'stylesheet') || document.readyState === 'complete') return;
  if (performance.getEntriesByType('navigation')[0].type !== 'reload') setTimeout(function () { location.reload(); }, 700);
}, true);`;
