# ANGELO — l'adozione del Gorgo Lab

Adozione del progetto open source **ANGELO** di **Luciano Fumagalli** (luciopcb1960) da parte del Gorgo Lab.
Non è un fork: è il nostro packaging per costruirlo e ordinarlo facilmente.
Il progetto, e ogni sua evoluzione, vive sul sito ufficiale → https://angelo-amplifica-emozioni.jimdosite.com/

Noi scarichiamo le versioni ufficiali e aggiungiamo ciò che serve per costruirlo facilmente:
- `upstream/` — i file ufficiali, **non modificati**, della versione adottata (vedi `upstream/VERSION.md`)
- `local/bom/` — la nostra BOM di acquisto per JLCPCB (`bom.csv`, con le alternative trovate ordine dopo ordine) e quella da caricare (`bom-jlcpcb.csv`)
- `local/cpl/` — la CPL da caricare (`cpl.csv`) e le correzioni di rotazione rispetto all'originale
- `local/stl/` — la scatola con il tag Gorgo Lab (derivata dall'originale)
- `orders/` — cosa abbiamo ordinato, cosa abbiamo sostituito, com'è andata
- `docs/decisioni.md` — perché abbiamo fatto certe scelte
- `TODO.md` — cose ancora da fare o da esplorare

**Voglio solo ordinare la scheda:** segui la guida passo passo su https://angelo.gorgolab.it (in preparazione).

Versione ufficiale adottata: vedi `upstream/VERSION.md` · Nostra revisione: v3.0-lab.1 (proposta)

## Avvertenza
**ANGELO non è un dispositivo medico** e non serve a curare patologie dell'udito.
È una piattaforma hardware open source pensata per la socialità e per contrastare l'isolamento:
aiuta l'ascolto dell'ambiente e la partecipazione alle conversazioni.
Chi lo costruisce e chi lo usa partecipa a una sperimentazione condivisa.
Per i problemi di udito rivolgiti a un medico specialista. Usa ANGELO come supporto alla socialità,
non come sostituto di un apparecchio acustico, e rispettando le normative locali.
Vedi anche `upstream/manuale/Oltre il silenzio.pdf` (dell'autore).

## Licenza
Il progetto originale è rilasciato sotto [CC-BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (testo completo in `LICENSE`).
I file in `local/` sono opere derivate e sono distribuiti con la stessa licenza, con attribuzione all'autore.
