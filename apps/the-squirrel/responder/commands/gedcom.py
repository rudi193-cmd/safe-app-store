import os
from pathlib import Path
from datetime import datetime
from responder.formatter import result_block
from gedcom.exporter import export
from gedcom.importer import import_ged
import sap.core.gate as _gate

def _with_living(args: list) -> bool:
    """`… with living`: the keeper asks for the living's details too."""
    return [a.lower() for a in args] == ["with", "living"]


def _living_note(with_living: bool) -> str:
    return (" (the living's details included)" if with_living else
            " (the living keep only their names: `with living` takes all)")


def cmd_export_gedcom(conn, args: list) -> str:
    # PII leaves the box here — gate on export, not just read. The trust
    # table denies this outright to the jeles (LLM) actor.
    _gate.authorized("export")
    date_str = datetime.now().strftime("%Y%m%d")
    export_dir = Path(os.environ.get("SQUIRREL_EXPORT_DIR", Path.home() / "Desktop"))
    export_dir.mkdir(parents=True, exist_ok=True)
    out_path = export_dir / f"squirrel_export_{date_str}.ged"
    with_living = _with_living(args)
    count = export(conn, out_path, with_living)
    return result_block("export gedcom", f"✓ {count} persons exported{_living_note(with_living)}\n`{out_path}`")

def cmd_export_all(conn, args: list) -> str:
    # Everything the tree keeps leaves here, not only the bones: gated as an
    # export inside export_all, so Jeles is denied it as with gedcom.
    from export_all import export_all
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    export_dir = Path(os.environ.get("SQUIRREL_EXPORT_DIR", Path.home() / "Desktop"))
    out = export_dir / f"squirrel_export_{stamp}"
    journal = Path(os.environ.get("SQUIRREL_JOURNAL", "Squirrel.md"))
    try:
        said = export_all(conn, out, journal, _with_living(args))
    except FileExistsError as e:
        return result_block("export all", str(e))
    lines = "\n".join(f"- {n} {what}" for what, n in said.items())
    return result_block("export all", f"✓ exported\n{lines}\n`{out}`")


def cmd_export_known(conn, args: list) -> str:
    # The tree's names leave here, for the keeper's consent-register: who
    # an elder's story may be about. Gated as an export, so Jeles is denied.
    import known
    import db.persons as persons_db

    _gate.authorized("export")
    stamp = datetime.now().strftime("%Y%m%d")
    export_dir = Path(os.environ.get("SQUIRREL_EXPORT_DIR", Path.home() / "Desktop"))
    export_dir.mkdir(parents=True, exist_ok=True)
    out = export_dir / f"squirrel_known_{stamp}.txt"
    n = known.write(persons_db.search_persons(conn, ""), out, stamp)
    return result_block("export known", f"✓ {n} people listed\n`{out}`\n"
                        "Give it to the box's consent-register, then seal each listing:\n"
                        f"`consent_register.py known --box BOX --from {out} --said-by \"the tree\"`")


def cmd_import_gedcom(conn, args: list) -> str:
    if not args:
        return result_block("import gedcom", "Usage: `@squirrel: import gedcom /path/to/file.ged`")
    path = Path(" ".join(args)).expanduser()
    if not path.exists():
        return result_block("import gedcom", f"File not found: `{path}`")
    if not path.is_file():
        # B-010: a directory passes exists(); say so instead of surfacing a raw
        # [Errno 21] from import_ged.
        return result_block("import gedcom", f"Not a readable file: `{path}` "
                            "(a directory or special file, not a .ged)")
    count = import_ged(conn, path)
    return result_block("import gedcom",
        f"✓ {count} persons imported as fragments\nRun `@squirrel: bind fragment all` to promote matches.")
