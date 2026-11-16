# Decisioni e contesto (sessione del 2026-11-16)

Riassunto della sessione in cui è stata preparata la prima BOM ordinabile. Ogni voce riporta la decisione, il motivo e le alternative scartate.

## Scheda
- Schematico: `upstream/schematic/Schematic_ANGELO-SMD_CHEAP-V2.0_2024-09-28.pdf` (V2.0). L'export BOM EasyEDA è la **V3.0**
  (`upstream/bom/BOM_ANGELO-SMD_CHEAP-V3.0_2025-01-21.csv`). Le due revisioni differiscono: confrontando i designatori, nello schematico V2.0 mancano DL1 (LED ON) e SK1/SK2 (jack PJ-3655-SMT), che invece ci sono
  in BOM, CPL e Gerber V3.0. Nello schematico, S1/S2 corrispondono all'interruttore di R7 e U1.1/U1.2 sono le due sezioni di U1.
  Nel Drive ufficiale non c'è uno schematico V3.0 (import del 2026-11-16).
- Alimentazione: la batteria (J2, +VBAT) passa dall'interruttore di R7 e diventa +VCC. U1.2 con Q1/Q2 crea la massa virtuale a metà tensione (R9/R10).
  L'LM386 (U2) è alimentato tra +VCC e la massa virtuale, quindi riceve metà della tensione della batteria.
  Con una batteria da 9V sono circa 4.5V, vicino al minimo dell'LM386MX-1 (4V). È una scelta dell'autore e non è stata modificata.
- R7 non è un semplice potenziometro: è un **potenziometro da 50K con interruttore** (S1/S2 sono ganged, cioè accoppiati all'albero),
  footprint `5PIN RV097NS`, con 3 pin del potenziometro e 2 dell'interruttore.
- R5 (50K) è una resistenza fissa. Non va confusa con R7.

## Sostituzioni fatte per lo stock
| Rif. | Originale | Sostituto | Motivo |
|---|---|---|---|
| C7 4.7nF | C396760 (Walsin NP0 16V) | C77063 (Murata GRM2165C1H472JA01D, C0G 50V ±5%) | Esaurito. C0G = NP0, una tensione più alta va bene, lo spessore è 0.6 mm. Scartati: X7R (instabile in un filtro), ±10% |
| C8,C12 10µF | C249449 (Lelon) | C970654 (DMBJ 16V 105°C D4×5.4) | Esaurito. Stesso diametro, prestazioni migliori |
| R7 | nessun codice ("No Part Selected") | C18213428 (CTR R09710NS-FB15A7.0-B503-00Y) | Verificato sul datasheet (scaricabile dalla pagina JLCPCB del componente): interruttore rotativo SPST 12V 1A, 5 fori ø1, B lineare, albero 15 mm ø6 |

Candidati per R7 scartati:
- Alps RK09L/RK09D: senza interruttore.
- Alps RK0971221Z05 (C336003): **doppio (stereo)**, quindi 8 pin, e da 10kΩ. Inoltre è NRFND.

Ripiego per R7 se esaurito: escluderlo dall'assemblaggio e montare a mano un RV097NS 50K generico.

## Correzioni alla BOM JLCPCB
- J1,J2 erano duplicati ("J2,J1,J2,J1"): corretti in "J1,J2".

## Problemi noti dell'export EasyEDA
Il campo "Manufacturer Part" non corrisponde al codice LCSC in diverse righe:
- C1: MPN EMK212BJ225KG (2.2µF) ma Comment 330n. **Codice C73142 non verificato.**
- R1: MPN RC0805JR-0747RL (47Ω) ma Comment 470. **Codice C2907329 non verificato.**
- C2: MPN 22nF, ma il codice C52278 è verificato come 10nF (corretto).
- R3: MPN 6.8kΩ, ma il codice C17414 è verificato come 10kΩ (corretto).
- C7: MPN 100nF (errato); il codice originale era corretto.
Regola: fidarsi solo dei codici LCSC verificati sulla pagina del componente.

## Ottimizzazione costi (non ancora applicata, decide l'utente)
Diversi passivi sono Extended anche se esiste un Basic equivalente (ogni codice Extended costa una feeder fee):
R3 e R4/R9/R10 → tutte C17414; 100nF → C49678; 10nF → C1710; 100Ω → C17408; 470Ω → C17710.

## Organizzazione del repo
- **Non è un fork**: è l'adozione del Gorgo Lab, cioè un packaging come nelle distribuzioni software.
  Le novità del progetto arrivano solo dal sito ufficiale. Noi aggiungiamo BOM di acquisto, scatola con tag e storico ordini.
  Scartato il fork: non vogliamo proporre modifiche al progetto (eventualmente lo faremo altrove).
- Separazione `upstream/` (file ufficiali integrali e non modificati) / `local/` (nostre aggiunte).
  Scartato modificare direttamente i file ufficiali (per esempio il tag sullo STL originale): al prossimo
  aggiornamento dell'autore non si saprebbe più cosa è suo e cosa è nostro.
- Incluso tutto il materiale ufficiale (anche STL e manuale), così ogni release è riproducibile.
  Il manuale aggiornato resta comunque sul sito ufficiale.
- Versioni: tag `upstream-vX.Y` per ogni import, release `vX.Y-lab.N` per le nostre revisioni.
- Fonte di verità della BOM in CSV, perché è testo e quindi diffabile. JLCPCB accetta .csv/.xls/.xlsx.
  Scartati: xlsx come fonte (binario, non diffabile), YAML/JSON (JLCPCB non li accetta, illeggibili per l'utente), Google Sheets (lo storico non collega modifica e motivo).
- Gli utenti non toccano mai il CSV (Excel in italiano usa `;` e ha problemi di codifica con Ω e µ): ricevono un .xlsx generato, distribuito con una Release.
- Niente datasheet nel repo: si scaricano dalla pagina JLCPCB/LCSC del codice.
- Valutati anche Seeed Fusion (condivisione dell'ordine con link monouso valido 7 giorni) e PCBWay Shared Projects:
  JLCPCB non permette di condividere ordini tra account.
- La scatola con il tag è un'opera derivata: va distribuita in CC-BY-SA con attribuzione all'autore.
