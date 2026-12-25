"""Run historical generators in a disposable sibling directory with their original inputs."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from retina_english import extract


def replay(phase, option):
    arguments = {
        ("phase4", "--cache"): [],
        ("phase5", "--fetch"): ["--obter"],
        ("phase5", "--cache"): [],
        ("phase5_ext", "--fetch"): ["--obter"],
        ("phase5_ext", "--cache"): ["--cache"],
    }
    if (phase, option) not in arguments:
        raise SystemExit("Unsupported phase or replay mode")
    with tempfile.TemporaryDirectory(dir=ROOT.parent, prefix="rp-replay-") as temp:
        folder = Path(temp)
        extract(folder)
        # Phase 5 uses git diff to detect any changes in regenerated results.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "PYTHONPATH"}
        env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
        env["PYTHON_FASE5"] = sys.executable

        def run(*args):
            subprocess.run(args, cwd=folder, check=True, env=env)

        if phase == "phase5":
            run("git", "init", "-q")
            run("git", "add", "resultados/fase5", "resultados/fase4", "manifests/fase4")
        if phase == "phase4":
            # Run the updated link audit on the English edition. The old script
            # predates the scoped Origins, follow-up and ERG source inventories.
            subprocess.run([sys.executable, "scripts/verify_phase2.py"], cwd=ROOT, check=True)
            validator = folder / "scripts/verificar_fase2.py"
            source = validator.read_text()
            target = "        assert set(re.findall(r'pubmed"
            if source.count(target) != 1:
                raise ValueError("Unrecognized Phase 2 check")
            scope = """        allowed = active
        if file.is_relative_to(BASE/'docs/origins'):
            allowed = active | distinct(rows(BASE/'manifests/origins/fontes.csv'),'pmid')
        elif file.is_relative_to(BASE/'docs/fase5/continuidade'):
            allowed = active | {r['id'][4:] for r in rows(BASE/'docs/fase5/continuidade/FONTES.csv') if r['id'].startswith('PMID')}
        elif file == BASE/'docs/matrix/ERG.md':
            allowed = active | {'35511377','37738060'}
"""
            validator.write_text(source.replace(target, scope + target).replace("<=active,file", "<=allowed,file"))
        run("bash", f"scripts/{phase.replace('phase', 'fase')}/reproduzir.sh", *arguments[phase, option])


if __name__ == "__main__":
    replay(*sys.argv[1:])
