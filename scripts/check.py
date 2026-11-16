#!/usr/bin/env python3
"""controllo di coerenza della BOM di acquisto rispetto alla CPL ufficiale.

uso:
    python3 scripts/check.py                  # controlla local/bom/bom.csv
    python3 scripts/check.py altra_bom.csv    # per esempio la BOM riscaricata da JLCPCB

esce con codice 1 se trova errori. gli avvisi non bloccano.
solo libreria standard, così gira ovunque ci sia python 3.
"""

import csv
import datetime
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BOM = ROOT / "local" / "bom" / "bom.csv"
CPL_DIR = ROOT / "upstream" / "cpl"

REQUIRED_COLUMNS = ["Comment", "Designator", "Footprint", "JLCPCB Part #"]
LCSC_CODE = re.compile(r"^C\d+$")
DATE_COLUMN = "Verificato il"
VERIFY_COLUMN = "Verifica"
# testi della colonna Verifica che indicano un codice non ancora confermato
UNVERIFIED_MARKERS = ("DA CONTROLLARE", "NON VERIFICATO")


def read_table(path):
    """legge un CSV UTF-8 o UTF-16 (gli export EasyEDA sono UTF-16LE con tab)."""
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig")
    first_line = text.split("\n", 1)[0]
    delimiter = "\t" if first_line.count("\t") > first_line.count(",") else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    return reader.fieldnames or [], list(reader)


def split_designators(field):
    return [d.strip() for d in field.split(",")]


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def find_cpl(report):
    files = sorted(CPL_DIR.glob("*.csv"))
    if len(files) != 1:
        report.error(f"in {CPL_DIR.relative_to(ROOT)} serve esattamente una CPL, trovate {len(files)}")
        return None
    return files[0]


def load_cpl(path, report):
    """restituisce {designatore: footprint} e segnala i duplicati nella CPL."""
    _, rows = read_table(path)
    footprints = {}
    for row in rows:
        des = row["Designator"].strip()
        if des in footprints:
            report.error(f"CPL: designatore {des} duplicato")
        footprints[des] = row["Footprint"].strip()
    return footprints


def check_bom(path, cpl, report):
    fieldnames, rows = read_table(path)
    name = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path

    if fieldnames[: len(REQUIRED_COLUMNS)] != REQUIRED_COLUMNS:
        report.error(
            f"{name}: le prime colonne devono essere {REQUIRED_COLUMNS}, trovate {fieldnames[:len(REQUIRED_COLUMNS)]}"
        )
        missing = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
        if missing:
            return  # senza queste colonne gli altri controlli non hanno senso

    alt_columns = [c for c in fieldnames if re.fullmatch(r"Alt\d+", c)]
    seen = {}  # designatore -> riga in cui compare la prima volta
    today = datetime.date.today()

    # la riga 1 è l'intestazione, quindi i dati partono dalla 2 (come in un foglio di calcolo)
    for line, row in enumerate(rows, start=2):
        where = f"{name}:{line}"
        designators = split_designators(row["Designator"])

        if any(d == "" for d in designators):
            report.error(f"{where}: designatore vuoto in {row['Designator']!r}")
        for des in designators:
            if not des:
                continue
            if des in seen:
                if seen[des] == line:
                    report.error(f"{where}: {des} ripetuto nella stessa riga ({row['Designator']!r})")
                else:
                    report.error(f"{where}: {des} già presente alla riga {seen[des]}")
            else:
                seen[des] = line

            expected = cpl.get(des)
            if expected is not None and row["Footprint"].strip() != expected:
                report.error(
                    f"{where}: footprint di {des} {row['Footprint']!r} diverso dalla CPL ({expected!r})"
                )

        code = row["JLCPCB Part #"].strip()
        if not LCSC_CODE.match(code):
            report.error(f"{where}: codice JLCPCB {code!r} non nel formato C<numero>")
        for col in alt_columns:
            alt = (row.get(col) or "").strip()
            if alt and not LCSC_CODE.match(alt):
                report.error(f"{where}: {col} {alt!r} non nel formato C<numero>")
            if alt and alt == code:
                report.warn(f"{where}: {col} uguale al codice primario ({code})")

        if DATE_COLUMN in row:
            value = (row[DATE_COLUMN] or "").strip()
            try:
                date = datetime.date.fromisoformat(value)
                if date > today:
                    report.error(f"{where}: {DATE_COLUMN} {value} è nel futuro")
            except ValueError:
                report.error(f"{where}: {DATE_COLUMN} {value!r} non nel formato AAAA-MM-GG")

        status = (row.get(VERIFY_COLUMN) or "").upper()
        if any(marker in status for marker in UNVERIFIED_MARKERS):
            report.warn(f"{where}: {row['Designator']} con codice non verificato ({code})")

    bom_set = set(seen)
    cpl_set = set(cpl)
    if only_bom := sorted(bom_set - cpl_set):
        report.error(f"{name}: designatori non presenti nella CPL: {', '.join(only_bom)}")
    if only_cpl := sorted(cpl_set - bom_set):
        report.error(f"{name}: designatori della CPL mancanti nella BOM: {', '.join(only_cpl)}")


def main(argv):
    report = Report()
    boms = [Path(a).resolve() for a in argv[1:]] or [DEFAULT_BOM]

    cpl_path = find_cpl(report)
    cpl = load_cpl(cpl_path, report) if cpl_path else {}

    for bom in boms:
        if not bom.exists():
            report.error(f"{bom}: file non trovato")
            continue
        check_bom(bom, cpl, report)

    for w in report.warnings:
        print(f"AVVISO  {w}")
    for e in report.errors:
        print(f"ERRORE  {e}")

    if report.errors:
        print(f"\n{len(report.errors)} errori, {len(report.warnings)} avvisi")
        return 1
    print(f"OK: {len(cpl)} designatori coerenti con la CPL, {len(report.warnings)} avvisi")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
