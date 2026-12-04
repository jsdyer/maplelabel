import { matching, selection } from "./model.mjs?v=3";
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
  options("product", listings);
  $("product").value = first.id;
  $("query").value = query.get("q") || "";
  for (const id of ["province", "category", "rule"]) {
    if ([...$(id).options].some((o) => o.value === query.get(id)))
      $(id).value = query.get(id);
  }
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
    $("pair-summary").textContent = left.brand + " and " + right.brand +
      ". Check ingredients, processing and ownership separately. A blank in the evidence leaves that question open.";
    $("share-pair").href = "./?" + new URLSearchParams({product:left.id, compare:right.id}) + "#comparison";
    $("comparison-cards").replaceChildren(
      ...[left, right].map((p) => {
        const box = node("article");
        box.className = "card";
        const h = node("h3");
        h.append(link(p.name, "./records/" + p.id + "/"));
        const tag = node("p", p.claim);
        tag.className = "origin-label";
        box.append(h, node("p", p.brand), tag);
        const dl = node("dl");
        dl.className = "facts";
        for (const [key, title] of [
          ["inputs", "Ingredients or materials"],
          ["processing", "Manufacturing"],
          ["ownership", "Ownership"],
        ]) {
          const row = node("div");
          row.append(
            node("dt", title),
            node("dd", p[key] || "Not specified in the cited sources."),
          );
          dl.append(row);
        }
        box.append(
          node("p", p.summary),
          dl,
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
    history.replaceState(null, "", url);
  }
  const limit = 6;
  let expanded = false;
  function showResults() {
    const hits = matching(products, state(), rules);
    $("count").textContent = hits.length
      ? hits.length + " of " + products.length + " product records"
      : "No match in this selected collection. Clear filters or try a brand, ingredient or place.";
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
        select.type = "button";
        select.setAttribute("aria-label", "Compare " + p.name);
        select.addEventListener("click", () => {
          $("product").value = p.id;
          drawCards(p.related[0]);
          address();
          history.replaceState(null, "", "#comparison");
          $("comparison").scrollIntoView({ block: "start" });
          $("product").focus({ preventScroll: true });
        });
        row.append(main, select);
        return row;
      }),
    );
  }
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
      for (const id of ["province", "category", "rule"]) $(id).value = "";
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
  for (const id of ["finder", "filters", "results", "comparison", "by-place"])
    $(id).hidden = false;
  if (["#comparison", "#finder"].includes(location.hash)) document.querySelector(location.hash).scrollIntoView();
}
boot().catch(() => {
  $("finder").hidden = false;
  const message = node("p", "The interactive finder could not load. ");
  message.append(link("Browse all saved product records.", "./records/"));
  $("finder").append(message);
});
