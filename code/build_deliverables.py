"""Compile the LaTeX deliverables and build a deterministic source archive.

Run from the repository root after ``python code/run_all.py``:

    python code/build_deliverables.py

The script compiles report/main.tex and slides/Team_O.tex twice, copies the
resulting PDFs to deliverables/, archives the complete reproduction source and
current evidence, then verifies every archived file and PDF copy byte-for-byte.
"""
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DELIVERABLES = ROOT / "deliverables"
ARCHIVE = DELIVERABLES / "Team O - Code.zip"
PDF_COPIES = {
    ROOT / "report" / "main.pdf": DELIVERABLES / "Team O - Final Report.pdf",
    ROOT / "slides" / "Team_O.pdf": DELIVERABLES / "Team O - Slides.pdf",
}


def compile_latex(directory, filename):
    command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", filename]
    for pass_number in (1, 2):
        completed = subprocess.run(command, cwd=directory, check=False)
        if completed.returncode:
            raise RuntimeError(
                f"LaTeX failed in {directory} on pass {pass_number}: {filename}")


def archive_inputs():
    files = []
    for directory in ("code", "experiments", "tests", "docs"):
        files.extend((ROOT / directory).rglob("*.py" if directory != "docs" else "*.md"))
    for directory in ("report/tables",):
        files.extend((ROOT / directory).rglob("*.tex"))
    for name in ("report/main.tex", "slides/Team_O.tex"):
        files.append(ROOT / name)
    for pattern in ("*.png", "*.json"):
        files.extend((ROOT / "figures").glob(pattern))
    for name in ("README.md", "requirements.txt", "run_all.py", "Q&A_prep.md",
                 "VIVA_slide_by_slide.md", "SUBMISSION_CHECKLIST.md"):
        files.append(ROOT / name)
    files.extend((ROOT / "video").rglob("*.md"))
    return sorted(set(p for p in files if p.is_file()),
                  key=lambda p: p.relative_to(ROOT).as_posix())


def build_archive():
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as output:
        for path in archive_inputs():
            relative = path.relative_to(ROOT).as_posix()
            info = zipfile.ZipInfo(relative, date_time=(2026, 12, 7, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            output.writestr(info, path.read_bytes())


def verify():
    for source, copy in PDF_COPIES.items():
        if source.read_bytes() != copy.read_bytes():
            raise RuntimeError(f"PDF copy is stale: {copy}")
    with zipfile.ZipFile(ARCHIVE) as archive:
        expected = archive_inputs()
        expected_names = [p.relative_to(ROOT).as_posix() for p in expected]
        if archive.namelist() != expected_names:
            raise RuntimeError("Code archive file list differs from the source manifest")
        for path, relative in zip(expected, expected_names):
            if archive.read(relative) != path.read_bytes():
                raise RuntimeError(f"Code archive member is stale: {relative}")
        if archive.testzip() is not None:
            raise RuntimeError("Code archive CRC validation failed")
        required = {"code/heat.py", "code/run_all.py", "run_all.py",
                    "experiments/exp07_falsification.py", "experiments/make_tables.py",
                    "tests/test_smoke.py", "tests/test_consistency.py",
                    "docs/ai_log.md", "docs/ics_zihan_xu.md",
                    "docs/ics_beixue_liang.md", "docs/ics_yumo_li.md",
                    "docs/problem_definition_sheet.md", "report/main.tex",
                    "slides/Team_O.tex", "figures/results.json"}
        missing = required.difference(archive.namelist())
        if missing:
            raise RuntimeError(f"Code archive is missing required files: {sorted(missing)}")
        print(f"Verified {len(expected_names)} archived source/evidence files.")
    for source, copy in PDF_COPIES.items():
        print(f"Verified PDF copy: {copy.relative_to(ROOT)}")


def main():
    DELIVERABLES.mkdir(exist_ok=True)
    compile_latex(ROOT / "report", "main.tex")
    compile_latex(ROOT / "slides", "Team_O.tex")
    for source, copy in PDF_COPIES.items():
        shutil.copyfile(source, copy)
    build_archive()
    verify()
    print(f"Deliverables ready: {DELIVERABLES}")


if __name__ == "__main__":
    main()
