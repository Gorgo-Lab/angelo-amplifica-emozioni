// guida all'ordine ANGELO: checklist salvata nel browser, ricerca delle alternative,
// segnaposto per gli screenshot che mancano. niente librerie.
"use strict";

// --- screenshot mancanti: al posto dell'immagine un riquadro con il nome del file atteso ---
document.querySelectorAll("main img").forEach((img) => {
  const placeholder = () => {
    const box = document.createElement("div");
    box.className = "screenshot-mancante";
    box.textContent = `Screenshot in arrivo: ${img.getAttribute("src")} (${img.alt})`;
    img.replaceWith(box);
  };
  if (img.complete && img.naturalWidth === 0) placeholder();
  else img.addEventListener("error", placeholder);
});

// --- checklist: le spunte restano in localStorage finché non si azzera ---
const KEY = "angelo-checklist-v1";
const boxes = [...document.querySelectorAll("input[data-passo]")];

if (boxes.length) {
  const load = () => {
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; }
  };
  const save = (state) => {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* navigazione privata: pazienza */ }
  };

  const state = load();
  const bar = document.getElementById("barra");
  const count = document.getElementById("conteggio");

  const render = () => {
    const done = boxes.filter((b) => b.checked).length;
    bar.max = boxes.length;
    bar.value = done;
    count.textContent = done === boxes.length
      ? "Tutto fatto, complimenti!"
      : `${done} passi su ${boxes.length}`;
    boxes.forEach((b) => b.closest(".passo").classList.toggle("fatto", b.checked));
  };

  boxes.forEach((b) => {
    b.checked = Boolean(state[b.dataset.passo]);
    b.addEventListener("change", () => {
      state[b.dataset.passo] = b.checked;
      save(state);
      render();
    });
  });

  document.getElementById("azzera").addEventListener("click", () => {
    if (!confirm("Vuoi togliere tutte le spunte e ricominciare da capo?")) return;
    try { localStorage.removeItem(KEY); } catch { /* niente da fare */ }
    boxes.forEach((b) => { b.checked = false; });
    Object.keys(state).forEach((k) => delete state[k]);
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  render();
}

// --- ricerca delle alternative (pagina di aiuto) ---
const data = document.getElementById("alternative");
const input = document.getElementById("cerca");

if (data && input) {
  const rows = JSON.parse(data.textContent);
  const out = document.getElementById("risultato");

  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };

  const find = (q) => rows.filter((r) =>
    r.designatori.some((d) => d.toUpperCase() === q) ||
    r.codice.toUpperCase() === q ||
    r.alternative.some((a) => a.toUpperCase() === q));

  const show = () => {
    const q = input.value.trim().toUpperCase();
    out.replaceChildren();
    if (!q) return;
    const found = find(q);
    if (!found.length) {
      out.append(el("p", "Non lo troviamo. Controlla di averlo scritto bene, oppure scrivici: ti aiutiamo noi.", "nessuno"));
      return;
    }
    found.forEach((r) => {
      const card = el("div", null, "alternativa");
      card.append(el("h3", `${r.designatori.join(", ")} — ${r.valore}`));
      // se cerca un'alternativa, è esaurita anche lei (e quasi certamente il primario): proponiamo le altre
      const alts = r.alternative.filter((c) => c.toUpperCase() !== q);
      if (alts.length) {
        card.append(el("p", "Prova a cercare uno di questi codici, nell'ordine:"));
        const list = el("ol");
        alts.forEach((c) => list.append(el("li", c, "codice")));
        card.append(list);
      } else {
        card.append(el("p", "Per questo componente non conosciamo altre alternative. Scrivici e troviamo una soluzione insieme."));
        const link = el("a", "Come contattarci");
        link.href = "#contatti";
        card.append(link);
      }
      out.append(card);
    });
  };

  input.addEventListener("input", show);
  if (location.hash === "#esaurito") input.focus();
}
