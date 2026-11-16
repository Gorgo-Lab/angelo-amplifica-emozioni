# ANGELO — adozione del Gorgo Lab: istruzioni per Claude Code

Questo repository è l'adozione da parte del Gorgo Lab del progetto open source ANGELO
(amplificatore audio TL072 + LM386, autore Luciano Fumagalli, licenza CC-BY-SA 4.0).
**Non è un fork.** Il progetto evolve solo sul sito ufficiale. Qui teniamo i file ufficiali
non modificati e aggiungiamo il nostro packaging: BOM di acquisto con alternative, scatola con
il tag Gorgo Lab, storico degli ordini. L'obiettivo è che chi non è tecnico possa ordinare
la scheda usando una Release già pronta.

Prima di qualsiasi modifica leggi `docs/decisioni.md` (contesto e decisioni già prese) e `upstream/VERSION.md`.

## Struttura e proprietà dei file
- `upstream/` — copia INTEGRALE e NON MODIFICATA dei file ufficiali. **Non modificarla mai.**
  Si aggiorna solo con un import dal sito o dal Drive ufficiale: commit dedicato
  `chore(upstream): import vX.Y del AAAA-MM-GG`, tag `upstream-vX.Y`, e aggiornamento di `upstream/VERSION.md`.
- `local/` — solo nostre aggiunte. Ogni file derivato deve dichiarare su quale versione upstream si basa.
  - `local/bom/bom.csv` è la fonte di verità per gli acquisti. UTF-8, separatore virgola.
    Le prime quattro colonne sono quelle richieste da JLCPCB: Comment, Designator, Footprint, JLCPCB Part #.
  - `local/stl/` — scatola con il tag. Conserva anche il file sorgente del modello, non solo l'STL.
- `orders/AAAA-MM-GG.md` — un file per ogni ordine reale.
- Errori trovati nei file ufficiali: **non si correggono in upstream/**. Si aggirano in `local/` e si documentano in `docs/decisioni.md`.
- `dist/` (quando esisterà) è GENERATO dagli script: non modificarlo a mano.

## Versioni
Le nostre release si chiamano `v<upstream>-lab.<n>`, per esempio `v3.0-lab.1`.
Se cambia solo `local/`, incrementa `<n>`. Dopo un nuovo import upstream, riparti da `-lab.1`
e riverifica BOM e STL guardando il diff dell'import.

## Regole per modificare la BOM di acquisto
1. Ogni codice LCSC nuovo (primario o alternativa) va verificato sulla pagina JLCPCB/LCSC:
   il valore mostrato deve coincidere con `Comment`. Il campo "Manufacturer Part" dell'export EasyEDA NON è affidabile.
2. Un'alternativa deve avere lo stesso package/footprint, la stessa tolleranza o migliore,
   la stessa tensione nominale o superiore e lo stesso dielettrico. C7 deve essere solo C0G/NP0.
3. Gli elettrolitici devono avere lo stesso diametro (il footprint dipende da quello); l'altezza può variare di pochi decimi.
4. I transistor (S9012/S9013 SOT-23): verifica che la piedinatura B-E-C coincida, perché tra produttori può cambiare.
5. Aggiorna la colonna `Verificato il` (AAAA-MM-GG) per ogni riga che verifichi.
6. Preferisci i componenti Basic, che non hanno feeder fee, a parità di specifiche.
7. Nessun designatore duplicato. I designatori della BOM devono coincidere con quelli della CPL (34), e i footprint pure.
   Lo schematico V2.0 non corrisponde alla scheda V3.0 (vedi decisioni.md). Dopo ogni modifica esegui `python3 scripts/check.py`.
8. Prima di decisioni non reversibili o architetturali, chiedi all'utente.

## Convenzioni dei commit
Messaggi in italiano, formato `tipo(ambito): sintesi`, con ambito `upstream`, `bom`, `stl`, `orders`, `docs` o `scripts`.
Nel corpo scrivi problema, causa e soluzione. Esempio:
```
fix(bom): J1,J2 duplicati nel designator

La BOM esportata da JLCPCB riportava "J2,J1,J2,J1" (riga MIC INT).
Rischio: quantità 4 o errore di matching. Corretto in "J1,J2".
```
Se un'alternativa ha funzionato in un ordine, citalo (`orders/AAAA-MM-GG.md`) nel commit che la promuove a primaria.

## Backlog iniziale
- [x] Importare in `upstream/` dal Drive ufficiale (tag `upstream-v3.0`). Lo schematico V3.0 non c'è nel Drive.
- [x] `scripts/check.py`: duplicati, designatori e footprint BOM = CPL, colonne obbligatorie, codici `C\d+`, date.
- [ ] `check.py --strict` per la release: gli avvisi (codici non verificati) diventano errori.
- [ ] `scripts/build.py`: `local/bom/bom.csv` → `dist/` (CSV con le colonne JLCPCB, più un .xlsx con le istruzioni per l'utente).
- [x] Verificare C73142 (C1, 330nF) e C2907329 (R1, 470Ω).
- [x] Verificare C2963046 (100µF), C466628 (S9012), C2688220 (S9013) e C115423 (100Ω).
- [ ] Valutare con l'utente la sostituzione dei passivi Extended con i Basic equivalenti (vedi decisioni.md).
- [ ] `local/stl/`: scatola con il tag Gorgo Lab, con attribuzione all'autore.
- [ ] `docs/come-ordinare.md`: guida con screenshot per utenti non tecnici.
- [ ] Prima release `v3.0-lab.1`.
