#!/usr/bin/env python3
"""costruisce il sito della guida all'ordine (webpage/) in una cartella pronta per GitHub Pages.

uso:
    python3 scripts/site.py                 # cartella di uscita _site
    python3 scripts/site.py --out altro

anteprima in locale:
    python3 scripts/site.py && python3 -m http.server -d _site

cosa fa:
- copia webpage/ nella cartella di uscita (tranne README.md e .gitkeep);
- copia in files/ i file da caricare su JLCPCB, con la versione nel nome: Gerber (upstream/gerber/, non modificato),
  local/bom/bom-jlcpcb.csv e local/cpl/cpl.csv;
- sostituisce nei .html i segnaposto {{...}}: versione, data, nomi dei file, alternative della BOM.

i file sono quelli della cartella di lavoro. in CI è il branch website: si pubblica facendo il merge di main in website
(vedi docs/decisioni.md). la versione è il tag v*-lab.* se il commit ne ha uno, altrimenti data e commit.
solo libreria standard.
"""

import argparse
import csv
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEBPAGE = ROOT / "webpage"
SKIP = {"README.md", ".gitkeep"}


def git(*args):
    out = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def version():
    """(versione da mostrare, data del commit)."""
    date = git("log", "-1", "--format=%cs")
    tag = git("describe", "--tags", "--exact-match", "--match", "v*-lab.*", "HEAD")
    return tag or f"{date}-{git('rev-parse', '--short', 'HEAD')}", date


def gerber_path():
    files = sorted((ROOT / "upstream" / "gerber").glob("*.zip"))
    if len(files) != 1:
        sys.exit(f"in upstream/gerber/ serve esattamente uno zip, trovati {len(files)}")
    return files[0]


def alternatives():
    """righe di bom.csv utili alla ricerca delle alternative nella pagina di aiuto."""
    with open(ROOT / "local" / "bom" / "bom.csv", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        alt_columns = [c for c in reader.fieldnames if c.startswith("Alt") and c[3:].isdigit()]
        return [{
            "designatori": [d.strip() for d in row["Designator"].split(",") if d.strip()],
            "valore": row["Comment"].strip(),
            "codice": row["JLCPCB Part #"].strip(),
            "alternative": [row[c].strip() for c in alt_columns if (row[c] or "").strip()],
        } for row in reader]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", default="_site", help="cartella di uscita (default: _site)")
    args = parser.parse_args()

    out = Path(args.out).resolve()
    if out == ROOT or ROOT.is_relative_to(out):
        sys.exit(f"cartella di uscita non valida: {out}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(WEBPAGE, out, ignore=lambda d, names: [n for n in names if n in SKIP])

    ver, date = version()
    files = {
        "FILE_GERBER": (gerber_path(), f"angelo-{ver}-gerber.zip"),
        "FILE_BOM": (ROOT / "local" / "bom" / "bom-jlcpcb.csv", f"angelo-{ver}-bom.csv"),
        "FILE_CPL": (ROOT / "local" / "cpl" / "cpl.csv", f"angelo-{ver}-cpl.csv"),
    }
    (out / "files").mkdir()
    for source, name in files.values():
        shutil.copyfile(source, out / "files" / name)

    # "</" nel JSON chiuderebbe il tag <script>: si evita con l'escape
    alt_json = json.dumps(alternatives(), ensure_ascii=False).replace("</", "<\\/")
    tokens = {
        "VERSIONE": html.escape(ver),
        "DATA": date,
        "ALTERNATIVE_JSON": alt_json,
        **{key: f"files/{name}" for key, (_, name) in files.items()},
    }

    for page in out.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        for key, value in tokens.items():
            text = text.replace("{{" + key + "}}", value)
        if "{{" in text:
            left = text[text.index("{{"): text.index("{{") + 40]
            sys.exit(f"{page.relative_to(out)}: segnaposto non sostituito: {left!r}")
        page.write_text(text, encoding="utf-8")

    print(f"sito generato in {out}, versione {ver}")
    for _, name in files.values():
        print(f"  files/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
