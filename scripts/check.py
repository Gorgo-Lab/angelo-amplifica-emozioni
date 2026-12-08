#!/usr/bin/env python3
"""controllo di coerenza della BOM di acquisto e delle correzioni CPL rispetto alla CPL ufficiale.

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
CORRECTIONS = ROOT / "local" / "cpl" / "correzioni.csv"
GENERATED_CPL = ROOT / "local" / "cpl" / "cpl.csv"
GENERATED_BOM = ROOT / "local" / "bom" / "bom-jlcpcb.csv"
CORRECTION_COLUMNS = ["Designator", "JLCPCB Part #", "Rotazione upstream", "Rotazione corretta", "Motivo", "Verificato il"]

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
    """restituisce {designatore: riga della CPL} e segnala i duplicati nella CPL."""
    _, rows = read_table(path)
    cpl = {}
    for row in rows:
        des = row["Designator"].strip()
        if des in cpl:
            report.error(f"CPL: designatore {des} duplicato")
        cpl[des] = row
    return cpl


def check_date(value, where, report):
    try:
        date = datetime.date.fromisoformat(value)
        if date > datetime.date.today():
            report.error(f"{where}: {DATE_COLUMN} {value} è nel futuro")
    except ValueError:
        report.error(f"{where}: {DATE_COLUMN} {value!r} non nel formato AAAA-MM-GG")


def check_bom(path, cpl, report):
    """controlla la BOM e restituisce {designatore: codice JLCPCB primario}."""
    fieldnames, rows = read_table(path)
    name = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path

    if fieldnames[: len(REQUIRED_COLUMNS)] != REQUIRED_COLUMNS:
        report.error(
            f"{name}: le prime colonne devono essere {REQUIRED_COLUMNS}, trovate {fieldnames[:len(REQUIRED_COLUMNS)]}"
        )
        missing = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
        if missing:
            return {}  # senza queste colonne gli altri controlli non hanno senso

    alt_columns = [c for c in fieldnames if re.fullmatch(r"Alt\d+", c)]
    seen = {}  # designatore -> riga in cui compare la prima volta
    codes = {}  # designatore -> codice JLCPCB primario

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

            expected = cpl[des]["Footprint"].strip() if des in cpl else None
            if expected is not None and row["Footprint"].strip() != expected:
                report.error(
                    f"{where}: footprint di {des} {row['Footprint']!r} diverso dalla CPL ({expected!r})"
                )

        code = row["JLCPCB Part #"].strip()
        for des in designators:
            if des:
                codes.setdefault(des, code)
        if not LCSC_CODE.match(code):
            report.error(f"{where}: codice JLCPCB {code!r} non nel formato C<numero>")
        for col in alt_columns:
            alt = (row.get(col) or "").strip()
            if alt and not LCSC_CODE.match(alt):
                report.error(f"{where}: {col} {alt!r} non nel formato C<numero>")
            if alt and alt == code:
                report.warn(f"{where}: {col} uguale al codice primario ({code})")

        if DATE_COLUMN in row:
            check_date((row[DATE_COLUMN] or "").strip(), where, report)

        status = (row.get(VERIFY_COLUMN) or "").upper()
        if any(marker in status for marker in UNVERIFIED_MARKERS):
            report.warn(f"{where}: {row['Designator']} con codice non verificato ({code})")

    bom_set = set(seen)
    cpl_set = set(cpl)
    if only_bom := sorted(bom_set - cpl_set):
        report.error(f"{name}: designatori non presenti nella CPL: {', '.join(only_bom)}")
    if only_cpl := sorted(cpl_set - bom_set):
        report.error(f"{name}: designatori della CPL mancanti nella BOM: {', '.join(only_cpl)}")
    return codes


def parse_rotation(value, where, column, report):
    try:
        rot = float(value)
    except ValueError:
        report.error(f"{where}: {column} {value!r} non è un numero")
        return None
    if not 0 <= rot < 360:
        report.error(f"{where}: {column} {value} fuori dall'intervallo 0-359")
        return None
    return rot


def check_corrections(cpl, codes, report):
    """le correzioni valgono per una versione della CPL e per un codice LCSC: se uno dei due cambia, vanno riverificate."""
    if not CORRECTIONS.exists():
        return 0
    name = CORRECTIONS.relative_to(ROOT)
    fieldnames, rows = read_table(CORRECTIONS)
    if fieldnames != CORRECTION_COLUMNS:
        report.error(f"{name}: le colonne devono essere {CORRECTION_COLUMNS}, trovate {fieldnames}")
        return 0

    seen = set()
    for line, row in enumerate(rows, start=2):
        where = f"{name}:{line}"
        des = row["Designator"].strip()
        if des in seen:
            report.error(f"{where}: {des} ha già una correzione")
        seen.add(des)
        if des not in cpl:
            report.error(f"{where}: {des} non è nella CPL")
            continue

        code = row["JLCPCB Part #"].strip()
        if des in codes and code != codes[des]:
            report.error(
                f"{where}: la correzione di {des} è stata verificata con {code}, ma la BOM usa {codes[des]}: "
                "riverificare la rotazione nell'anteprima JLCPCB e aggiornare la riga"
            )

        upstream = parse_rotation(row["Rotazione upstream"].strip(), where, "Rotazione upstream", report)
        corrected = parse_rotation(row["Rotazione corretta"].strip(), where, "Rotazione corretta", report)
        actual = parse_rotation(cpl[des]["Rotation"].strip(), f"CPL {des}", "Rotation", report)
        if upstream is not None and actual is not None and upstream != actual:
            report.error(
                f"{where}: {des} nella CPL upstream ha rotazione {cpl[des]['Rotation'].strip()}, non {row['Rotazione upstream'].strip()}: "
                "la CPL è cambiata, riverificare la correzione"
            )
        if upstream is not None and corrected is not None and upstream == corrected:
            report.error(f"{where}: la rotazione corretta di {des} è uguale a quella upstream")

        if not row["Motivo"].strip():
            report.error(f"{where}: manca il motivo della correzione di {des}")
        check_date(row["Verificato il"].strip(), where, report)
    return len(rows)


def format_rotation(value):
    rot = float(value)
    return str(int(rot)) if rot.is_integer() else str(rot)


def generate_cpl(cpl_path):
    """CPL ufficiale con le rotazioni di correzioni.csv, nello stesso formato dell'export EasyEDA
    (UTF-16LE, tab, intestazione senza virgolette, dati tra virgolette). restituisce (bytes, correzioni applicate)."""
    text = cpl_path.read_bytes().decode("utf-16")
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter="\t"))
    header, data = rows[0], rows[1:]
    des_col = header.index("Designator")
    rot_col = header.index("Rotation")

    corrections = {}
    if CORRECTIONS.exists():
        _, corr_rows = read_table(CORRECTIONS)
        corrections = {r["Designator"].strip(): r["Rotazione corretta"].strip() for r in corr_rows}

    applied = []
    for row in data:
        des = row[des_col]
        if des in corrections:
            old = row[rot_col]
            row[rot_col] = format_rotation(corrections[des])
            applied.append(f"{des}: {old} -> {row[rot_col]}")

    out = io.StringIO(newline="")
    out.write("\t".join(header) + "\n")
    csv.writer(out, delimiter="\t", quoting=csv.QUOTE_ALL, lineterminator="\n").writerows(data)
    return b"\xff\xfe" + out.getvalue().encode("utf-16-le"), applied


def generate_bom():
    """BOM da caricare su JLCPCB: solo le quattro colonne richieste, UTF-8 senza BOM, separatore virgola.
    le altre colonne di bom.csv (alternative, regole, verifiche) servono a noi e al sito, non a JLCPCB."""
    _, rows = read_table(DEFAULT_BOM)
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(REQUIRED_COLUMNS)
    for row in rows:
        writer.writerow([row[c].strip() for c in REQUIRED_COLUMNS])
    return out.getvalue().encode("utf-8")


def check_generated_files(cpl_path, report):
    """i file generati in local/ devono corrispondere alle loro fonti."""
    for path, content, sources in (
        (GENERATED_CPL, generate_cpl(cpl_path)[0], "upstream e correzioni.csv"),
        (GENERATED_BOM, generate_bom(), "bom.csv"),
    ):
        name = path.relative_to(ROOT)
        if not path.exists():
            report.error(f"{name} mancante: esegui python3 scripts/build.py")
        elif path.read_bytes() != content:
            report.error(f"{name} non aggiornata rispetto a {sources}: esegui python3 scripts/build.py")


def main(argv, check_generated=True):
    report = Report()
    boms = [Path(a).resolve() for a in argv[1:]] or [DEFAULT_BOM]

    cpl_path = find_cpl(report)
    cpl = load_cpl(cpl_path, report) if cpl_path else {}

    codes = {}
    for bom in boms:
        if not bom.exists():
            report.error(f"{bom}: file non trovato")
            continue
        result = check_bom(bom, cpl, report)
        if bom == DEFAULT_BOM:
            codes = result
    n_corrections = check_corrections(cpl, codes, report)
    if check_generated and cpl_path and not report.errors:
        check_generated_files(cpl_path, report)

    for w in report.warnings:
        print(f"AVVISO  {w}")
    for e in report.errors:
        print(f"ERRORE  {e}")

    if report.errors:
        print(f"\n{len(report.errors)} errori, {len(report.warnings)} avvisi")
        return 1
    print(f"OK: {len(cpl)} designatori coerenti con la CPL, {n_corrections} correzioni CPL, {len(report.warnings)} avvisi")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
