# webpage/ — guida all'ordine (angelo.gorgolab.it)

Sorgente del sito, servito da GitHub Pages. Il perché delle scelte è in `docs/decisioni.md`.
Questo file non viene pubblicato.

- `index.html` — la checklist passo passo
- `aiuto.html` — se qualcosa va storto: alternative ai componenti esauriti, anteprima, contatti
- `app.js`, `style.css` — checklist salvata nel browser, ricerca delle alternative, stile provvisorio
- `img/` — screenshot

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
| `passo-1-account.png` | registrazione su JLCPCB |
| `passo-2-gerber.png` | pulsante Add gerber file e anteprima della scheda |
| `passo-3-opzioni.png` | opzioni della scheda, con i campi da controllare evidenziati |
| `passo-4-assembly.png` | sezione PCB Assembly attivata |
| `passo-5-bom-cpl.png` | caricamento di BOM e CPL |
| `passo-6-componenti.png` | elenco dei componenti abbinati |
| `passo-7-anteprima.png` | anteprima corretta con i componenti |
| `passo-8-carrello.png` | riepilogo e Save to cart |
| `passo-9-pagamento.png` | spedizione e pagamento |
| `aiuto-sostituisci.png` | ricerca di un codice alternativo nella riga di un componente |
| `aiuto-anteprima.png` | puntino del pin 1 su U1 e U2 |

Formato consigliato: PNG o WebP, larghezza massima circa 1400 px. Prima di salvarli togli dagli screenshot email, indirizzo e dati personali.
