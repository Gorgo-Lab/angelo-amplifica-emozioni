# Versione ufficiale adottata

Fonte: https://angelo-amplifica-emozioni.jimdosite.com/ · File ufficiali: https://drive.google.com/drive/folders/1n9cpKRff9xY9v7kV2mCF5TEvL14Rmp0n

Licenza: CC BY-SA 4.0, certificazione OSHWA UID IT000017 (fonte: `manuale/Manuale ANGELO_2026.pub`).

| File | Versione | Data | Importato il | Note |
|---|---|---|---|---|
| Schematico | V2.0 | 2024-09-28 | 2026-11-16 | ⚠️ non coincide con la V3.0: mancano DL1, SK1 e SK2. Nel Drive non c'è uno schematico V3.0 |
| BOM (export EasyEDA) | V3.0 | 2025-01-21 | 2026-11-16 | UTF-16LE, separatore tab |
| Pick & place (CPL) | V3.0 | 2025-01-21 | 2026-11-16 | UTF-16LE, separatore tab. Solo lato TOP |
| Gerber | V3.0 | 2025-01-21 | 2026-11-16 | Zip originale, non estratto |
| STL scatola | sotto V2p, sopra V2o | — | 2026-11-16 | STL binari. Il modello sorgente non è disponibile |
| Manuale | 2026 | — | 2026-11-16 | Formato Microsoft Publisher (.pub) |
| Documenti di progetto | — | 2026-02-10 | 2026-11-16 | "ANGELO si evolve" e "Oltre il silenzio" (PDF) |

## SHA-256

Per controllare: `cd upstream && sha256sum -c` incollando le righe qui sotto.

```
994320db1851b8c133cd362d3c56d8e017d578b877903fc088023cc0009275d2  ./schematic/Schematic_ANGELO-SMD_CHEAP-V2.0_2024-09-28.pdf
4d909d4effa2758062b3f8d6fdaa428bbe9e6f239b994147ed98323823c5a0b8  ./bom/BOM_ANGELO-SMD_CHEAP-V3.0_2025-01-21.csv
cf35be39bba46e88577a33e311bdeb38cc64dbfabd0b52a724aea92db2b23d75  ./cpl/PickAndPlace_PCB-ANGELO_SMD_CHEAP-V3.0_2025-01-21.csv
6e82a0495283487e0f545b16a9026df395fc01f7768796a37faf702ab42d794d  ./gerber/Gerber_ANGELO-SMD_CHEAP-V3.0_PCB-ANGELO_SMD_CHEAP-V3.0_2025-01-21.zip
a4358766890745f3c3d238b981565a650a4f7fd5a2f6bc6c7e280c38722b03cf  ./stl/AngeloSottoV2p.stl
c69e6b5add7eb78fb07cae62f44d1d44f9f7104d8c08f430407bb2af08a30c54  ./stl/SoprAngeloV2o.stl
6c18994a9e020edb5d7e5e7753d6b526f055e349c90fafd22e24cd6d166a279c  ./manuale/Manuale ANGELO_2026.pub
a7d775ff0e9b5ef2d492a1376a29b451d698e3c993fa9eb744597c3151ea6105  ./manuale/ANGELO si evolve  più Libero, più Sociale, più Maker.pdf
5d2d57c331eda4d7a82b90d0850a363849e37ad83901812ba34a3675025fb183  ./manuale/Oltre il silenzio.pdf
```

Regola: i file di questa cartella non si modificano mai. Si aggiornano solo con un nuovo import,
con un commit dedicato e un tag `upstream-vX.Y`.
