# webpage/ — guida all'ordine (angelo.gorgolab.it)

Sorgente del sito, servito da GitHub Pages. Il perché delle scelte è in `docs/decisioni.md`.
Questo file non viene pubblicato.

- `index.html` — la checklist passo passo
- `aiuto.html` — se qualcosa va storto: alternative ai componenti esauriti, anteprima, contatti
- `app.js` — checklist salvata nel browser, ricerca delle alternative, riquadri per gli screenshot mancanti
- `style.css` — un sottoinsieme dello stile di www.gorgolab.it: colori, caratteri, bordi e ombre. Non è una copia del suo foglio di stile
- `fonts/` — Poppins 800, Space Grotesk e JetBrains Mono (solo latino), presi dai pacchetti @fontsource del sito ufficiale. Licenza OFL nei file `OFL-*.txt`
- `brand/` — logo e favicon del Gorgo Lab, presi da `public/` del sito ufficiale. **Non sono coperti dalla CC BY-SA del repository**:
  sono segni distintivi dell'associazione (vedi `LICENSES.md` del sito ufficiale) e chi riusa questi file deve toglierli
- `img/` — screenshot

Se cambia lo stile del sito ufficiale, si aggiornano a mano le variabili in cima a `style.css`: non c'è nessun collegamento automatico.

I segnaposto `{{...}}` (versione, file da scaricare, alternative) li sostituisce `scripts/site.py`.
Aperti direttamente, i file HTML mostrano i segnaposto.

Per pubblicare: merge di `main` nel branch `website` e push. La CI controlla, genera e pubblica.

    git switch website && git merge --ff-only main && git push && git switch main

Anteprima in locale:

    python3 scripts/site.py && python3 -m http.server -d _site

## Screenshot
Basta salvare il file in `img/` con il nome giusto: finché manca, la pagina mostra un riquadro con il nome atteso.
Nella didascalia di ogni passo scrivi la data dello screenshot: l'interfaccia di JLCPCB cambia spesso.

| File | Cosa mostra |
|---|---|
| `passo-1-account.png` | il modulo di registrazione (ritagliato da uno screenshot del 2026-12-08) |
| `passo-2-gerber.jpg` | i due lati della scheda dopo il caricamento dei Gerber |
| `passo-3-opzioni.jpg` | opzioni della scheda (valori proposti da JLCPCB) |
| `passo-4-assembly.jpg` | PCB Assembly attivato, Confirm Parts Placement su Yes |
| `passo-4-avviso-72-ore.jpg` | l'avviso delle 72 ore |
| `passo-4-pcb.jpg` | la pagina PCB con il pulsante Next |
| `passo-5-bom-cpl.jpg` | i pulsanti Add BOM File e Add CPL File |
| `passo-6-componenti.jpg` | 23 componenti confermati |
| `passo-7-anteprima.jpg` | anteprima Component Placements |
| `passo-8-riepilogo.jpg` | Quote & Order: costi, Product Description, Save to cart |
| `passo-9-pagamento.png` | **manca**: spedizione e pagamento |
| `aiuto-esaurito.jpg` | la riga di C7 con "20 shortfall" (simulata con il vecchio codice C396760) |
| `aiuto-ricerca-precompilata.jpg` | Search Parts con il testo precompilato e un X7R come primo risultato |
| `aiuto-sostituisci.jpg` | Search Parts con C541577 cercato |
| `aiuto-anteprima.png` | U2 e U1 ingranditi nell'anteprima |

Gli screenshot `.jpg` sono stati fatti il 2026-12-08 con Claude in Chrome, sul preventivo, senza ordinare, e ritagliati sulla parte utile.

Formato consigliato: PNG o WebP, larghezza massima circa 1400 px. Prima di salvarli togli dagli screenshot email, indirizzo e dati personali.
