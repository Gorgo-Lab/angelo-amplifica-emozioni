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

**L'export EasyEDA non è affidabile.** In diverse righe il "Manufacturer Part" non corrisponde al codice LCSC
(C1 indica 2.2µF invece di 330n, R1 47Ω invece di 470, C2 22nF, R3 6.8kΩ, C7 100nF).
Per questo si usano solo codici LCSC verificati sulla pagina del componente.

## Ottimizzazione costi (non ancora applicata, decide l'utente)
Diversi passivi sono Extended anche se esiste un Basic equivalente (ogni codice Extended costa una feeder fee):
R3 e R4/R9/R10 → tutte C17414; 100nF → C49678; 10nF → C1710; 100Ω → C17408; 470Ω → C17710.

## Organizzazione del repo
- **Adozione, non fork:** facciamo packaging, come nelle distribuzioni software. Le novità del progetto arrivano solo dal sito ufficiale.
  Scartato il fork perché non vogliamo proporre modifiche al progetto.
- **`upstream/` è separato da `local/`.** Scartato modificare direttamente i file ufficiali (per esempio mettere il tag sullo STL originale):
  al prossimo aggiornamento dell'autore non si saprebbe più cosa è suo e cosa è nostro. In `upstream/` c'è tutto il materiale ufficiale, così ogni release è riproducibile.
- **La BOM di riferimento è in CSV** perché è testo e se ne vedono le differenze in git. Scartati: xlsx (binario), YAML/JSON (JLCPCB non li accetta),
  Google Sheets (lo storico non collega la modifica al motivo).
- **Gli utenti ricevono un .xlsx generato**, distribuito con una Release, e non toccano mai il CSV: Excel in italiano usa `;` e rovina Ω e µ.
- **Niente datasheet nel repo:** si scaricano dalla pagina JLCPCB/LCSC del codice.
- **JLCPCB non permette di condividere un ordine tra account.** Valutati Seeed Fusion (link monouso valido 7 giorni) e PCBWay Shared Projects.
- **La scatola con il tag è un'opera derivata:** va distribuita in CC BY-SA 4.0 con attribuzione all'autore.
