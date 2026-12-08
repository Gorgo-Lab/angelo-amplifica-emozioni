# TODO

Appunti sparsi. Si cancella man mano che si risolve.

## Verso la prima release v3.0-lab.1
- U2 corretto in `local/cpl/correzioni.csv` (da 180 a 90): al prossimo ordine caricare `local/cpl/cpl.csv` e controllare che compaia già giusto
- U1 (C6961): rotazione non verificabile perché l'anteprima JLCPCB non ha il modello 3D. Al primo ordine attivare "Confirm Parts Placement" e controllare il pin 1 (in alto a sinistra, lato tacca)
- `check.py --strict`: gli avvisi (codici non verificati) diventano errori, da usare prima della release
- `local/stl/`: scatola con il tag Gorgo Lab, con attribuzione all'autore (tenere anche il sorgente del modello)
- `webpage/`: scheletro fatto. Da completare con l'ordine in arrivo (cercare `TODO` negli .html):
  - screenshot in `webpage/img/` (elenco dei nomi in `webpage/README.md`)
  - valori dei campi PCB e PCBA (finitura, quantità montate), descrizione prodotto, spedizione, IVA/dogana, costo indicativo
  - nomi esatti dei pulsanti per sostituire un componente nella schermata di abbinamento
  - contatto del Gorgo Lab in `aiuto.html`
- GitHub: Settings → Pages → Source "GitHub Actions", dominio angelo.gorgolab.it, Enforce HTTPS, dominio verificato a livello di organizzazione
- workflow di release: sul tag `v*-lab.*` eseguire `check.py --strict` e creare la Release con BOM, CPL e Gerber (oggi il tag ripubblica solo il sito)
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
