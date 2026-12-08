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
    Le colonne `Alt1`, `Alt2`… sono le alternative che il sito propone a chi trova un componente esaurito.
  - `local/bom/bom-jlcpcb.csv` è la BOM da caricare (solo le quattro colonne JLCPCB): è GENERATA da `python3 scripts/build.py`, come `cpl.csv`.
  - `local/cpl/correzioni.csv` — rotazioni da correggere rispetto alla CPL ufficiale, ognuna legata al codice LCSC con cui è stata verificata
    nell'anteprima JLCPCB. `local/cpl/cpl.csv` è la CPL da caricare: è GENERATA da `python3 scripts/build.py`, non modificarla a mano
    (`check.py` dà errore se non è aggiornata).
  - `local/stl/` — scatola con il tag. Conserva anche il file sorgente del modello, non solo l'STL.
- `orders/AAAA-MM-GG.md` — un file per ogni ordine reale.
- `webpage/` — sorgente della guida all'ordine pubblicata su GitHub Pages (angelo.gorgolab.it): HTML statico scritto a mano,
  CSS e poco JS, nessuna toolchain Node. Non contiene file di release: `scripts/site.py` ci aggiunge BOM, CPL e Gerber.
  Si pubblica **solo facendo il merge di `main` nel branch `website`**: la CI genera e pubblica a ogni push su `website`.
  Non fare commit direttamente su `website`. Guida all'ordine, non presentazione del progetto: per quella si rimanda al sito ufficiale.
- Errori trovati nei file ufficiali: **non si correggono in upstream/**. Si aggirano in `local/` e si documentano in `docs/decisioni.md`.
- La struttura per chi non è tecnico resta questa: `upstream/` (i file originali) e `local/` (la nostra release). Non aggiungere altre cartelle di primo livello per i file da pubblicare.
  `webpage/` è l'unica eccezione, perché è il sorgente del sito e non contiene file di release (vedi decisioni.md).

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
Messaggi in italiano, formato `tipo(ambito): sintesi`, con ambito `upstream`, `bom`, `cpl`, `stl`, `orders`, `docs`, `scripts` o `webpage`.
Nel corpo scrivi problema, causa e soluzione. Esempio:
```
fix(bom): J1,J2 duplicati nel designator

La BOM esportata da JLCPCB riportava "J2,J1,J2,J1" (riga MIC INT).
Rischio: quantità 4 o errore di matching. Corretto in "J1,J2".
```
Se un'alternativa ha funzionato in un ordine, citalo (`orders/AAAA-MM-GG.md`) nel commit che la promuove a primaria.

## Cose da fare
Stanno in `TODO.md`: appunti informali, si cancella una voce quando è risolta.
Se una voce porta a una decisione, il motivo va in `docs/decisioni.md`.
