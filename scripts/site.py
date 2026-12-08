#!/usr/bin/env python3
"""costruisce il sito della guida all'ordine (webpage/) in una cartella pronta per GitHub Pages.

uso:
    python3 scripts/site.py                 # usa l'ultimo tag v*-lab.*
    python3 scripts/site.py --ref v3.0-lab.1
    python3 scripts/site.py --out _site     # cartella di uscita (default: _site)

anteprima in locale:
    python3 scripts/site.py && python3 -m http.server -d _site

cosa fa:
- copia webpage/ nella cartella di uscita (tranne README.md);
- prende dal tag i file da caricare su JLCPCB: Gerber (upstream/gerber/, non modificato),
  local/bom/bom-jlcpcb.csv e local/cpl/cpl.csv, e li mette in files/ con la versione nel nome;
- sostituisce nei .html i segnaposto {{...}}: versione, data, nomi dei file, alternative della BOM.

i file vengono SEMPRE dal tag, mai dalla cartella di lavoro: su main può esserci una BOM a metà verifica.
se non esiste ancora nessun tag v*-lab.* usa HEAD e mostra in cima alla pagina un avviso di anteprima.
solo libreria standard.
"""

import argparse
import csv
import html
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEBPAGE = ROOT / "webpage"
TAG_PATTERN = "v*-lab.*"
SKIP = {"README.md", ".gitkeep"}


def git(*args, binary=False):
    out = subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True)
    return out.stdout if binary else out.stdout.decode("utf-8").strip()


def latest_tag():
    tags = git("tag", "--list", TAG_PATTERN, "--sort=-v:refname").splitlines()
    return tags[0] if tags else None


def show(ref, path):
    return git("show", f"{ref}:{path}", binary=True)


def gerber_path(ref):
    files = [f for f in git("ls-tree", "--name-only", f"{ref}:upstream/gerber/").splitlines() if f.endswith(".zip")]
    if len(files) != 1:
        sys.exit(f"in upstream/gerber/ di {ref} serve esattamente uno zip, trovati {len(files)}")
    return f"upstream/gerber/{files[0]}"


def alternatives(ref):
    """righe di bom.csv utili alla ricerca delle alternative nella pagina di aiuto."""
    text = show(ref, "local/bom/bom.csv").decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    alt_columns = [c for c in reader.fieldnames if c.startswith("Alt") and c[3:].isdigit()]
    rows = []
    for row in reader:
        rows.append({
            "designatori": [d.strip() for d in row["Designator"].split(",") if d.strip()],
            "valore": row["Comment"].strip(),
            "codice": row["JLCPCB Part #"].strip(),
            "alternative": [row[c].strip() for c in alt_columns if (row[c] or "").strip()],
            "regola": (row.get("Regola sostituzione") or "").strip(),
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ref", help="tag o commit da cui prendere i file (default: ultimo tag v*-lab.*)")
    parser.add_argument("--out", default="_site", help="cartella di uscita (default: _site)")
    args = parser.parse_args()

    ref = args.ref or latest_tag()
    preview = ref is None
    if preview:
        ref = "HEAD"
        print(f"AVVISO  nessun tag {TAG_PATTERN}: uso HEAD e la pagina mostra l'avviso di anteprima")
    version = ref if not preview else f"anteprima {git('rev-parse', '--short', 'HEAD')}"
    slug = ref if not preview else "anteprima"
    date = git("log", "-1", "--format=%cs", ref)

    out = Path(args.out).resolve()
    if out == ROOT or ROOT.is_relative_to(out):
        sys.exit(f"cartella di uscita non valida: {out}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(WEBPAGE, out, ignore=lambda d, names: [n for n in names if n in SKIP])

    files = {
        "FILE_GERBER": (gerber_path(ref), f"angelo-{slug}-gerber.zip"),
        "FILE_BOM": ("local/bom/bom-jlcpcb.csv", f"angelo-{slug}-bom.csv"),
        "FILE_CPL": ("local/cpl/cpl.csv", f"angelo-{slug}-cpl.csv"),
    }
    (out / "files").mkdir()
    for source, name in files.values():
        (out / "files" / name).write_bytes(show(ref, source))

    banner = ""
    if preview:
        banner = ('<p class="anteprima">Anteprima: questi file non sono ancora una release del Gorgo Lab. '
                  "Non usarli per un ordine.</p>")
    # "</" nel JSON chiuderebbe il tag <script>: si evita con l'escape
    alt_json = json.dumps(alternatives(ref), ensure_ascii=False).replace("</", "<\\/")
    tokens = {
        "VERSIONE": html.escape(version),
        "DATA": date,
        "AVVISO_ANTEPRIMA": banner,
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

    print(f"sito generato in {out} da {ref} ({date})")
    for _, name in files.values():
        print(f"  files/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
