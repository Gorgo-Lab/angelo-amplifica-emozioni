#!/usr/bin/env python3
"""genera i file della nostra release in local/.

uso:
    python3 scripts/build.py

genera:
- local/cpl/cpl.csv: la CPL ufficiale di upstream/cpl/ con le rotazioni di local/cpl/correzioni.csv,
  nello stesso formato dell'export EasyEDA che JLCPCB accetta già. senza correzioni è identica byte per byte all'originale.
- local/bom/bom-jlcpcb.csv: le quattro colonne JLCPCB di local/bom/bom.csv, senza alternative e note.

prima di generare esegue i controlli di check.py: se trova errori non genera niente.
solo libreria standard.
"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True  # niente __pycache__ in scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402


def main():
    # i file generati non si controllano qui: sono proprio quelli che stiamo per rigenerare
    if check.main(["check.py"], check_generated=False) != 0:
        print("\nbuild interrotto: correggi prima gli errori di check.py")
        return 1

    cpl_path = check.find_cpl(check.Report())
    content, applied = check.generate_cpl(cpl_path)
    check.GENERATED_CPL.write_bytes(content)

    print(f"\nCPL generata: {check.GENERATED_CPL.relative_to(check.ROOT)}")
    for line in applied:
        print(f"  corretto {line}")
    if not applied:
        print("  nessuna correzione: identica all'originale")

    check.GENERATED_BOM.write_bytes(check.generate_bom())
    print(f"BOM generata: {check.GENERATED_BOM.relative_to(check.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
