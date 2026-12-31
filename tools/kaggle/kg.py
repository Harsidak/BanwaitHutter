"""Run experiments on Kaggle: upload the repository as a dataset, run a notebook on it, fetch results.

python tools/kaggle/kg.py dataset -m "what changed"        # upload the committed repository
python tools/kaggle/kg.py run 001-name [--gpu t4|p100|none]  # push and start the runner notebook
python tools/kaggle/kg.py go 001-name -m "what changed"     # dataset, wait until ready, run
python tools/kaggle/kg.py status 001-name
python tools/kaggle/kg.py pull 001-name                     # results go to runs/001-name/

Only committed files are uploaded (git archive HEAD), so every run maps to a commit.
Files that are not in git, such as binaries or weights, can be added with --extra DIR;
they appear in the notebook under extra/.

The Kaggle username comes from your Kaggle CLI login. It is never written into the repository.
Set BH_KAGGLE_DATASET to use a dataset slug other than "banwaithutter".
"""
import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BUILD = HERE / ".build"  # git-ignored
RUNS = ROOT / "runs"  # git-ignored
DATASET_SLUG = os.environ.get("BH_KAGGLE_DATASET", "banwaithutter")
ACCELERATORS = {"t4": "NvidiaTeslaT4", "p100": "NvidiaTeslaP100", "none": None}


def kaggle(*args, capture=False):
    command = ["kaggle", *args]
    print("+", " ".join(command))
    if capture:
        result = subprocess.run(command, capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr
    return subprocess.run(command).returncode, ""


def username():
    if os.environ.get("KAGGLE_USERNAME"):
        return os.environ["KAGGLE_USERNAME"]
    config = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle")) / "kaggle.json"
    if config.is_file():
        return json.loads(config.read_text())["username"]
    code, out = kaggle("config", "view", capture=True)
    for line in out.splitlines():
        if line.strip().startswith("- username:"):
            return line.split(":", 1)[1].strip()
    sys.exit("Cannot find your Kaggle username. Log in with the Kaggle CLI or set KAGGLE_USERNAME.")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def fresh(path):
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def kernel_slug(experiment):
    # Kaggle derives the slug from the title: lower case, letters, digits and dashes.
    clean = "".join(c if c.isalnum() else "-" for c in experiment.lower()).strip("-")
    return f"bh-{clean}"


def build_dataset(user, extra):
    commit = git("rev-parse", "HEAD").decode().strip()
    if git("status", "--porcelain").strip():
        print("WARNING: uncommitted changes are NOT uploaded. Only commit", commit[:10], "is.")
    folder = fresh(BUILD / "dataset")

    # One archive, so Kaggle keeps the folder layout exactly. The notebook extracts it.
    with tarfile.open(folder / "repo.tar.gz", "w:gz") as tar:
        with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD"))) as source:
            for member in source.getmembers():
                tar.addfile(member, source.extractfile(member) if member.isfile() else None)
        if extra:
            tar.add(extra, arcname="extra")
        info = tarfile.TarInfo("COMMIT")
        info.size = len(commit) + 1
        tar.addfile(info, io.BytesIO((commit + "\n").encode()))
    (folder / "COMMIT").write_text(commit + "\n")
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "id": f"{user}/{DATASET_SLUG}",
        "title": DATASET_SLUG,
        "licenses": [{"name": "apache-2.0"}],
    }, indent=2))
    size = (folder / "repo.tar.gz").stat().st_size
    print(f"dataset folder: {folder}  (commit {commit[:10]}, {size:,} bytes)")
    return folder


def upload_dataset(args):
    user = username()
    folder = build_dataset(user, args.extra)
    if args.dry_run:
        return
    code, out = kaggle("datasets", "version", "-p", str(folder), "-m", args.message, capture=True)
    print(out)
    if code != 0:
        if "not found" in out.lower() or "404" in out:
            print("Dataset does not exist yet, creating it (private).")
            code, _ = kaggle("datasets", "create", "-p", str(folder))
        if code != 0:
            sys.exit("Dataset upload failed.")
    wait_for_dataset(user)


def wait_for_dataset(user, limit=900):
    start = time.time()
    while time.time() - start < limit:
        _, out = kaggle("datasets", "status", f"{user}/{DATASET_SLUG}", capture=True)
        status = out.strip().lower()
        if "ready" in status:
            print("dataset ready")
            return
        if "error" in status:
            sys.exit(f"Dataset processing failed: {out.strip()}")
        time.sleep(15)
    sys.exit("Dataset still not ready after 15 minutes. Check it on Kaggle, then use `run`.")


def push_kernel(args):
    user = username()
    if not (ROOT / "experiments" / args.experiment).is_dir():
        sys.exit(f"No folder experiments/{args.experiment}")
    slug = kernel_slug(args.experiment)
    folder = fresh(BUILD / slug)

    notebook = (HERE / "runner.ipynb").read_text(encoding="utf-8")
    if "__EXPERIMENT__" not in notebook:
        sys.exit("runner.ipynb has lost its __EXPERIMENT__ placeholder.")
    (folder / "runner.ipynb").write_text(
        notebook.replace("__EXPERIMENT__", args.experiment), encoding="utf-8")

    accelerator = ACCELERATORS[args.gpu]
    (folder / "kernel-metadata.json").write_text(json.dumps({
        "id": f"{user}/{slug}",
        "title": slug,
        "code_file": "runner.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": accelerator is not None,
        "enable_internet": True,  # pip installs and the enwik9 download
        "dataset_sources": [f"{user}/{DATASET_SLUG}"],
        "competition_sources": [],
        "kernel_sources": [],
    }, indent=2))
    print(f"kernel folder: {folder}")
    if args.dry_run:
        return
    command = ["kernels", "push", "-p", str(folder)]
    if accelerator:
        command += ["--accelerator", accelerator]
    if args.timeout:
        command += ["--timeout", str(args.timeout)]
    code, _ = kaggle(*command)
    if code != 0:
        sys.exit("Push failed.")
    print(f"Started. Check with: python tools/kaggle/kg.py status {args.experiment}")


def status(args):
    code, _ = kaggle("kernels", "status", f"{username()}/{kernel_slug(args.experiment)}")
    return code


def pull(args):
    target = fresh(RUNS / args.experiment)
    code, _ = kaggle("kernels", "output", f"{username()}/{kernel_slug(args.experiment)}",
                     "-p", str(target))
    summary = target / "out" / "summary.json"
    if summary.is_file():
        print(summary.read_text())
    print(f"results in {target}")
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def add_dataset_options(p):
        p.add_argument("-m", "--message", required=True, help="version note")
        p.add_argument("--extra", type=Path, help="folder of files not in git to include, as extra/")

    def add_run_options(p):
        p.add_argument("experiment", help="folder name under experiments/, such as 001-dense")
        p.add_argument("--gpu", choices=ACCELERATORS, default="t4")
        p.add_argument("--timeout", type=int, help="stop the run after this many seconds")

    for name, options in [("dataset", [add_dataset_options]), ("run", [add_run_options]),
                          ("go", [add_run_options, add_dataset_options])]:
        p = sub.add_parser(name)
        for add in options:
            add(p)
        p.add_argument("--dry-run", action="store_true", help="build the folders, upload nothing")
    for name in ("status", "pull"):
        sub.add_parser(name).add_argument("experiment")

    args = parser.parse_args()
    if args.command == "dataset":
        upload_dataset(args)
    elif args.command == "run":
        push_kernel(args)
    elif args.command == "go":
        upload_dataset(args)
        push_kernel(args)
    elif args.command == "status":
        return status(args)
    elif args.command == "pull":
        return pull(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
