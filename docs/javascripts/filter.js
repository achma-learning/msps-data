// Live filter for the "Tous les documents" table. Works with navigation.instant (document$ observable).
function setupDocFilter() {
  const input = document.getElementById("doc-filter");
  if (!input) return;
  const rows = document.querySelectorAll(".md-typeset table tbody tr");
  const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const cache = Array.from(rows, (r) => norm(r.textContent));
  input.addEventListener("input", () => {
    const terms = norm(input.value).split(/\s+/).filter(Boolean);
    rows.forEach((r, i) => { r.style.display = terms.every((t) => cache[i].includes(t)) ? "" : "none"; });
  });
}
if (typeof document$ !== "undefined") document$.subscribe(setupDocFilter);
else document.addEventListener("DOMContentLoaded", setupDocFilter);
