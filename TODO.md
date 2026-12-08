# TODO

Appunti sparsi. Si cancella man mano che si risolve.

## Verso la prima release v3.0-lab.1
- correzioni di rotazione in `local/cpl/correzioni.csv`: serve sapere da un'anteprima JLCPCB designatore, rotazione finale e codice LCSC (vedi decisioni.md)
- `scripts/build.py`: oggi genera solo `local/cpl/cpl.csv`. Manca l'export della BOM per l'utente (CSV con le colonne JLCPCB, più un .xlsx con le istruzioni), da mettere in `local/`
- `check.py --strict`: gli avvisi (codici non verificati) diventano errori, da usare prima della release
- `local/stl/`: scatola con il tag Gorgo Lab, con attribuzione all'autore (tenere anche il sorgente del modello)
- `docs/come-ordinare.md`: guida con screenshot per chi non è tecnico
- il manuale ufficiale è un .pub (Publisher): cercare un PDF sul sito, altrimenti rimandare al sito

## Passivi Extended → Basic
Ogni codice Extended costa una feeder fee (~3 $ a codice). Candidati (da verificare sulla pagina JLCPCB prima di cambiare):
- R3 e R4/R9/R10 (10K): tutte su C17414, che è Basic. Così diventano anche un codice unico invece di due
- C4/C6/C11/C13 (100nF): C83055 → C49678
- C2 (10nF): C52278 → C1710
- R6 (100Ω): C115423 → C17408
- R1 (470Ω): C2907329 → C17710

Dubbi:
- i codici in BOM sono quelli dell'autore: cambiarli vuol dire montare componenti diversi da quelli delle sue schede (in pratica per resistenze/condensatori è indifferente, ma va detto)
- conviene farlo prima del primo ordine o dopo, quando sappiamo che la scheda funziona così com'è?
