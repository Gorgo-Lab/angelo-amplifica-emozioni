# Decisioni e contesto

Il perché delle scelte che non si capisce dai file. Per ogni voce: decisione, motivo, alternative scartate.
Si aggiorna quando si prende una decisione nuova. Lo storico delle modifiche è in `git log`.

## Scheda
- **Lo schematico non corrisponde alla scheda.** Upstream ha solo lo schematico V2.0, mentre BOM, CPL e Gerber sono V3.0.
  Nello schematico V2.0 mancano DL1 (LED ON) e SK1/SK2 (jack PJ-3655-SMT). Nello schematico, S1/S2 corrispondono all'interruttore di R7
  e U1.1/U1.2 sono le due sezioni di U1. Per questo `check.py` confronta solo BOM e CPL.
- **Alimentazione:** la batteria (J2) passa dall'interruttore di R7. U1.2 con Q1/Q2 crea la massa virtuale a metà tensione (R9/R10).
  L'LM386 (U2) lavora quindi a metà della tensione di batteria: con 9V sono circa 4.5V, vicino al suo minimo di 4V.
  È una scelta dell'autore, ma conta quando si sceglie la batteria o si cerca la causa di una distorsione.
- **R7 è un potenziometro 50K con interruttore** (S1/S2 sono accoppiati all'albero) e ha 5 pin. Non va confuso con R5, che è una resistenza fissa da 50K.

## Componenti
| Rif. | Scelta | Motivo / scartati |
|---|---|---|
| C7 4.7nF | C77063 (Murata C0G 50V ±5%) al posto di C396760, esaurito | **Solo C0G/NP0**: è in un filtro, e un X7R varia con la tensione e la temperatura. Scartati anche quelli ±10% |
| C8,C12 10µF | C970654 (DMBJ 16V 105°C D4×5.4) al posto di C249449, esaurito | Stesso diametro, quindi lo stesso footprint |
| R7 | C18213428 (CTR R09710NS, interruttore SPST, B lineare, albero 15 mm ø6) | Upstream non indica nessun codice. Verificato sul datasheet della pagina JLCPCB. Scartati: Alps RK09L/RK09D (senza interruttore) e RK0971221Z05/C336003 (stereo a 8 pin, 10kΩ, NRFND) |

Ripiego per R7 se è esaurito: escluderlo dall'assemblaggio e montare a mano un RV097NS 50K generico.

**Rotazioni nella CPL: correzioni in `local/cpl/correzioni.csv`.** Su JLCPCB U2 (LM386, C23573) appare ruotato di 90°
rispetto al footprint e finora andava corretto a mano a ogni ordine. Per U1 (TL072, C6961) l'anteprima non mostra il modello 3D: non si può verificare e
non lo correggiamo per analogia, perché è un altro codice e la libreria potrebbe orientarlo diversamente. La CPL ufficiale è coerente con i Gerber (il pin 1 di U1 e U2 sta dal lato della tacca della serigrafia):
lo scarto nasce dal modello della libreria JLCPCB per quel codice LCSC, che ha lo 0° orientato diversamente. Per questo ogni correzione indica il codice con cui è stata verificata,
e `check.py` dà errore se la BOM cambia codice o se cambia la rotazione nella CPL upstream: in entrambi i casi la correzione va riverificata nell'anteprima JLCPCB.
`scripts/build.py` genera `local/cpl/cpl.csv`, la CPL da caricare, nello stesso formato dell'originale (senza correzioni è identica byte per byte).
Sta in `local/` ed è versionata, insieme al resto della nostra release, così chi non è tecnico vede solo due cartelle: `upstream/` e `local/`. Scartata una cartella `dist/` separata.
Il rischio di un file generato in git, cioè dimenticare di rigenerarlo, è coperto da `check.py`, che dà errore se `cpl.csv` non corrisponde a upstream più le correzioni.
Scartato modificare a mano una copia della CPL: al prossimo import non si distinguerebbe più la modifica nostra da quella dell'autore. Le correzioni restano righe leggibili in `correzioni.csv`.
Quando si verifica una rotazione bisogna controllare il **puntino del pin 1**, non solo che i pin cadano sui pad: con 180° i pin combaciano ma l'integrato è montato al contrario.

**L'export EasyEDA non è affidabile.** In diverse righe il "Manufacturer Part" non corrisponde al codice LCSC
(C1 indica 2.2µF invece di 330n, R1 47Ω invece di 470, C2 22nF, R3 6.8kΩ, C7 100nF).
Per questo si usano solo codici LCSC verificati sulla pagina del componente.

## Organizzazione del repo
- **Adozione, non fork:** facciamo packaging, come nelle distribuzioni software. Le novità del progetto arrivano solo dal sito ufficiale.
  Scartato il fork perché non vogliamo proporre modifiche al progetto.
- **`upstream/` è separato da `local/`.** Scartato modificare direttamente i file ufficiali (per esempio mettere il tag sullo STL originale):
  al prossimo aggiornamento dell'autore non si saprebbe più cosa è suo e cosa è nostro. In `upstream/` c'è tutto il materiale ufficiale, così ogni release è riproducibile.
- **La BOM di riferimento è in CSV** perché è testo e se ne vedono le differenze in git. Scartati: xlsx (binario), YAML/JSON (JLCPCB non li accetta),
  Google Sheets (lo storico non collega la modifica al motivo).
- **Gli utenti caricano `local/bom/bom-jlcpcb.csv`**, generato da `build.py` con le sole quattro colonne JLCPCB. Non lo aprono: lo caricano e basta.
  Scartato un .xlsx generato: serviva solo a chi apre il file (Excel in italiano usa `;` e rovina Ω e µ), JLCPCB accetta il CSV
  e senza xlsx gli script restano solo libreria standard (niente `openpyxl`).
- **Le alternative restano nelle colonne `Alt1`, `Alt2`… di `bom.csv`** e il sito le propone a chi trova un componente esaurito:
  si cercano per designatore o per codice esaurito, e l'utente sostituisce il codice nella schermata di abbinamento di JLCPCB senza ricaricare la BOM.
  È un aiuto artigianale, non un catalogo certificato: proponiamo le alternative che conosciamo anche se non sono ancora state provate in un ordine,
  e se non vanno bene l'utente ci scrive e ne cerchiamo un'altra. Quando un'alternativa funziona in un ordine, va citata nel commit che la promuove.
  Scartate più BOM già pronte (una "Alt1", una "Alt2"…): cambierebbero anche le righe disponibili, possono aggiungere codici Extended,
  e non coprono due componenti esauriti insieme. Scartato un file separato per le alternative con una verifica per ogni codice: troppo formale per lo scopo.
- **Niente datasheet nel repo:** si scaricano dalla pagina JLCPCB/LCSC del codice.
- **JLCPCB non permette di condividere un ordine tra account.** Valutati Seeed Fusion (link monouso valido 7 giorni) e PCBWay Shared Projects.
- **La guida all'ordine è un sito statico in `webpage/`**, servito da GitHub Pages su angelo.gorgolab.it. Sostituisce l'idea di `docs/come-ordinare.md`:
  una sola fonte invece di un markdown e un sito da tenere allineati. È una checklist passo passo per l'ordine su JLCPCB, non una presentazione
  del progetto (quella sta sul sito ufficiale, a cui si rimanda). I file da caricare si scaricano dal sito, nel passo in cui servono, così chi non è tecnico
  non passa da GitHub. **Si pubblica facendo il merge di `main` nel branch `website`**: la CI esegue `check.py`, genera il sito e lo pubblica.
  Così una BOM a metà verifica su `main` non finisce online, e il merge è il gesto con cui si decide di pubblicare. Su `website` non si fanno commit diretti.
  Scartato pubblicare dall'ultimo tag `v*-lab.*`: più complicato (file presi con `git show`, avviso di anteprima finché non c'è un tag), senza vantaggi reali.
  Il progresso della checklist si salva nel browser, con un tasto per azzerarlo. Gli screenshot riportano la data: si ricontrollano a ogni nostro ordine.
  Tecnologia: HTML scritto a mano e un po' di CSS e JS. Scartati VitePress e Astro (una toolchain Node da mantenere per una o due pagine).
  Scartato `docs/guida/` (mescolerebbe documenti interni e pubblici). `webpage/` è l'unica cartella di primo livello in più rispetto a `upstream/` e `local/`,
  ammessa perché contiene il sorgente del sito e non file di release.
  `scripts/site.py` costruisce il sito con i file della cartella di lavoro. La versione mostrata è il tag `v*-lab.*` se il commit ne ha uno, altrimenti data e commit.
  Le alternative sono inserite nella pagina come JSON, così funziona anche senza server.
  Gli screenshot mancanti diventano un riquadro con il nome del file atteso: per aggiungerli basta salvare il file in `webpage/img/`.
  **L'aspetto viene da www.gorgolab.it, ma solo in parte:** colori, caratteri, bordi netti e ombre dure, ricopiati a mano in `style.css` con i file dei caratteri e il logo.
  Scartati sia il collegamento al CSS del sito ufficiale sia la copia del suo foglio di stile: legherebbero la guida ai cambiamenti di un altro sito
  e porterebbero molte regole che qui non servono. I caratteri sono serviti dal sito, come fa www.gorgolab.it, perché con Google Fonts l'IP di ogni visitatore
  andrebbe a Google. Il logo è un marchio dell'associazione e non rientra nella CC BY-SA del repository: è scritto in `webpage/README.md`.
- **Nella guida consigliamo LeadFree HASL** come finitura (JLCPCB a dicembre 2026 propone OSP) e la categoria doganale
  `Reserch\Education\DIY\Entertainment` come Product Description. Decisione dell'utente il 2026-12-08.
- **La scatola con il tag è un'opera derivata:** va distribuita in CC BY-SA 4.0 con attribuzione all'autore.
