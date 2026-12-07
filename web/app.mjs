import { inspectionNumber, hasNote, matching, selection, topics } from "./model.mjs?v=6";
const $ = (id) => document.getElementById(id);
function node(tag, text) {
  const n = document.createElement(tag);
  if (text != null) n.textContent = text;
  return n;
}
function link(text, href) {
  const a = node("a", text);
  a.href = href;
  return a;
}
function options(id, entries) {
  $(id).replaceChildren(
    ...entries.map(([value, label]) => new Option(label, value)),
  );
}
function unique(rows, field) {
  return [...new Set(rows.map((r) => r[field]).filter(Boolean))].sort((a, b) =>
    a.localeCompare(b),
  );
}
async function boot() {
  const response = await fetch("./data/catalogue.json", { cache: "no-cache" });
  if (!response.ok) throw new Error("Catalogue unavailable");
  const { products, rules: ruleList, reviewed_at, sources } = await response.json();
  const rules = new Map(ruleList.map((r) => [r.id, r]));
  const byId = new Map(products.map((p) => [p.id, p]));
  const query = new URLSearchParams(location.search);
  const [first, second] = selection(products, query);
  const listings = products.map((p) => [p.id, p.name + " · " + p.brand])
    .sort((a, b) => a[1].localeCompare(b[1], "en-CA"));
  options("province", [
    ["", "All places"],
    ...unique(products, "province").map((s) => [s, s]),
    ...(products.some((p) => !p.province)
      ? [["unspecified", "Location unspecified"]]
      : []),
  ]);
  options("category", [
    ["", "All categories"],
    ...unique(products, "category").map((s) => [s, s]),
  ]);
  options("rule", [
    ["", "All claims and programs"],
    ...ruleList
      .filter((r) => products.some((p) => p.rule === r.id))
      .map((r) => [r.id, r.name]),
  ]);
  options("evidence", [["", "Any notes"], ...topics]);
  options("product", listings);
  $("product").value = first.id;
  $("query").value = query.get("q") || "";
  for (const id of ["province", "category", "rule", "evidence"]) {
    if ([...$(id).options].some((o) => o.value === query.get(id)))
      $(id).value = query.get(id);
  }
  let held = byId.get(query.get("hold"));
  function drawCards(preferred = $("compare").value) {
    const left = byId.get($("product").value);
    const right =
      byId.get(preferred) && preferred !== left.id
        ? byId.get(preferred)
        : byId.get(left.related[0]);
    options(
      "compare",
      listings.filter(([id]) => id !== left.id),
    );
    $("compare").value = right.id;
    $("pair-summary").textContent =
      "Read across each row. A note may cover just one ingredient or a past owner. A gap means this record leaves the question open.";
    const pair = [left, right];
    const table = node("table");
    table.setAttribute("aria-label", "What the sources say about each product");
    const header = table.createTHead().insertRow();
    for (const p of pair) {
      const th = node("th");
      th.scope = "col";
      th.append(node("small", p.brand), link(p.name, "./records/" + p.id + "/"));
      header.append(th);
    }
    for (const [field, label] of [["claim","Label or program"], ...topics]) {
      const group = table.createTBody();
      const heading = node("th", label);
      heading.colSpan = 2;
      heading.scope = "rowgroup";
      group.insertRow().append(heading);
      const row = group.insertRow();
      for (const p of pair) {
        const cell = row.insertCell();
        cell.textContent = hasNote(p, field) ? p[field] : "No note in this record.";
        if (!hasNote(p, field)) cell.className = "unknown";
      }
    }
    $("side-by-side").replaceChildren(table);
    $("share-pair").href = "./?" + new URLSearchParams({product:left.id, compare:right.id}) + "#comparison";
    $("pair-sources").replaceChildren(
      ...pair.map((p) => {
        const box = node("article");
        box.className = "card";
        const h = node("h3");
        h.append(link(p.name, "./records/" + p.id + "/"));
        box.append(h, node("p", p.brand), node("p", p.summary),
          link("Read the original listing", sources.find(s => s.id === p.sources[0]).url),
          node("p", "Reviewed " + (p.reviewed_at || reviewed_at)),
          link("What this wording means", "./records/label-guide/#" + p.rule),
          node("br"),
          link("Sources and product record", "./records/" + p.id + "/"),
        );
        return box;
      }),
    );
  }
  function state() {
    return {
      q: $("query").value.trim(),
      province: $("province").value,
      category: $("category").value,
      rule: $("rule").value,
      evidence: $("evidence").value,
    };
  }
  function address() {
    const url = new URL(location.href);
    for (const [k, v] of Object.entries(state())) {
      if (v) url.searchParams.set(k, v);
      else url.searchParams.delete(k);
    }
    url.searchParams.set("product", $("product").value);
    url.searchParams.set("compare", $("compare").value);
    if (held) url.searchParams.set("hold",held.id);
    else url.searchParams.delete("hold");
    history.replaceState(null, "", url);
  }
  const limit = 6;
  let expanded = false;
  function showResults() {
    $("held").hidden = !held;
    $("held-name").textContent = held ? "Keeping " + held.name + ". Search or filter, then choose a second product." : "";
    const filters = state();
    const number = inspectionNumber(filters.q);
    const lookup = $("inspection-link");
    lookup.hidden = !number;
    if (number) {
      lookup.href = "./establishments/#number=" + encodeURIComponent(number);
      lookup.textContent = "Meat inspection mark? Look up " + number + " in the CFIA directory →";
    }
    const candidates = matching(products, {...filters, evidence:""}, rules);
    for (const option of $("evidence").options) {
      const field = option.value;
      const label = topics.find(([key])=>key===field)?.[1] || "Any notes";
      const total = field ? candidates.filter(p=>hasNote(p,field)).length : candidates.length;
      option.textContent = label + " (" + total + ")";
    }
    const hits = matching(candidates, filters, rules);
    $("count").textContent = hits.length
      ? hits.length + " of " + products.length + " product records"
      : "No match in this selected collection. Clear filters or try a brand, ingredient or place.";
    if (filters.evidence && hits.length) $("count").textContent +=
      ". These records mention the subject. Check the wording for dates and gaps.";
    $("more").hidden = hits.length <= limit;
    $("more").textContent = expanded ? "Show fewer" : "Show all " + hits.length + " matches";
    $("more").setAttribute("aria-expanded", String(expanded));
    $("matches").replaceChildren(
      ...(expanded ? hits : hits.slice(0, limit)).map((p) => {
        const row = node("li"),
          main = node("div"),
          select = node("button", "Compare"),
          name = link(p.name, "./records/" + p.id + "/");
        main.append(name, node("span", p.brand + " · " + p.claim));
        if (filters.evidence) {
          const note = node("p",p[filters.evidence]);
          note.className = "matched-note";
          main.append(note);
        }
        const actions = node("div");
        actions.className = "product-actions";
        const keep = node("button", held ? "Keep instead" : "Keep to compare");
        keep.type = "button";
        keep.setAttribute("aria-label",keep.textContent + " · " + p.name);
        keep.onclick = () => {
          held = p;
          address();
          showResults();
          $("query").focus();
          $("query").select();
        };
        select.type = "button";
        if (held) select.textContent = held === p ? "Kept" : "Compare both";
        select.disabled = held === p;
        select.setAttribute("aria-label", select.textContent + " · " + p.name + (held && held !== p ? " with " + held.name : ""));
        select.addEventListener("click", () => {
          $("product").value = (held || p).id;
          drawCards(held ? p.id : p.related[0]);
          address();
          history.replaceState(null, "", "#comparison");
          $("comparison").scrollIntoView({ block: "start" });
          $("product").focus({ preventScroll: true });
        });
        actions.append(select);
        if (held !== p) actions.append(keep);
        row.append(main, actions);
        return row;
      }),
    );
  }
  $("release").onclick = () => {
    held = undefined;
    address();
    showResults();
    $("query").focus();
  };
  $("more").addEventListener("click", () => {
    expanded = !expanded;
    showResults();
    $("matches").querySelectorAll("a")[expanded ? limit : 0]?.focus();
  });
  $("filters").addEventListener("input", () => {
    expanded = false;
    showResults();
    address();
    if (location.hash === "#comparison") history.replaceState(null, "", "#finder");
  });
  $("filters").addEventListener("submit", (e) => e.preventDefault());
  $("filters").addEventListener("reset", () => {
    expanded = false;
    queueMicrotask(() => {
      $("query").value = "";
      for (const id of ["province", "category", "rule", "evidence"]) $(id).value = "";
      showResults();
      address();
    });
  });
  for (const id of ["product", "compare"])
    $(id).addEventListener("change", () => {
      drawCards();
      address();
      history.replaceState(null, "", "#comparison");
    });
  $("another").onclick = () => {
    const candidates = products.filter(p => p.id !== $("product").value);
    const next = candidates[Math.floor(Math.random() * candidates.length)];
    $("product").value = next.id;
    drawCards(next.related[0]);
    address();
    history.replaceState(null, "", "#comparison");
    $("product").focus();
  };
  drawCards(second.id);
  showResults();
  for (const id of ["starters", "finder", "filters", "results", "comparison", "by-place"])
    $(id).hidden = false;
  if (["#comparison", "#finder", "#query"].includes(location.hash)) document.querySelector(location.hash).scrollIntoView();
}
boot().catch(() => {
  $("finder").hidden = false;
  const message = node("p", "The interactive finder could not load. ");
  message.append(link("Browse all saved product records.", "./records/"));
  $("finder").append(message);
});
