"""Run the workflow's real nfpm installer on Linux (requires Go and PyYAML).

Usage: python3 scripts/verify-nfpm-cache.py --output /absolute/owned/scratch
All Go downloads/builds and test outputs stay in that directory.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile

import yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    workflow_path = Path(__file__).resolve().parents[1] / ".github/workflows/build.yml"
    workflow = yaml.safe_load(workflow_path.read_text())
    job = workflow["jobs"]["build-linux"]
    steps = {step["name"]: step for step in job["steps"]}
    env = os.environ | {key: str(value) for key, value in job["env"].items()}
    env.update(
        GOPATH=str(root / "gopath"),
        GOMODCACHE=str(root / "modules"),
        GOCACHE=str(root / "build-cache"),
        GOBIN=str(root / "bin"),
        RUNNER_TEMP=str(root),
        GITHUB_PATH=str(root / "github-path"),
        GITHUB_ENV=str(root / "github-env"),
        GITHUB_OUTPUT=str(root / "github-output"),
        NFPM_REAL_GO=shutil.which("go"),
        NFPM_INSTALL_LOG=str(root / "installs"),
    )
    wrapper = root / "wrapper"
    wrapper.mkdir()
    (wrapper / "go").write_text(
        '#!/bin/bash\nset -euo pipefail\n'
        'if [[ "${1:-}" == install ]]; then\n'
        '  echo "$*" >> "$NFPM_INSTALL_LOG"\n'
        '  if [[ "${NFPM_FAIL_INSTALL:-}" == 1 ]]; then exit 42; fi\n'
        '  if [[ "${NFPM_BAD_INSTALL:-}" == 1 ]]; then\n'
        '    cp /bin/true "$GOBIN/nfpm"; exit 0\n'
        '  fi\n'
        'fi\nexec "$NFPM_REAL_GO" "$@"\n'
    )
    (wrapper / "go").chmod(0o755)
    env["PATH"] = str(wrapper) + os.pathsep + env["PATH"]
    results = []

    def run_step(name, overrides=None):
        return subprocess.run(
            ["bash", "-e", "-o", "pipefail", "-c", steps[name]["run"]],
            env=env | (overrides or {}), cwd=root,
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )

    def install_count():
        log = root / "installs"
        return len(log.read_text().splitlines()) if log.exists() else 0

    def check(name, installs, overrides=None, success=True):
        before = install_count()
        path_file = Path(env["GITHUB_PATH"])
        before_paths = path_file.read_text() if path_file.exists() else ""
        result = run_step("Install nfpm", overrides)
        (root / f"{name}.log").write_text(result.stdout)
        assert (result.returncode == 0) == success, (name, result.stdout)
        assert install_count() - before == installs, (name, "unexpected source build count")
        after_paths = path_file.read_text() if path_file.exists() else ""
        if success:
            assert after_paths.splitlines()[-1] == (env | (overrides or {}))["GOBIN"]
        else:
            assert after_paths == before_paths, (name, "failed tool added to PATH")
        results.append({"case": name, "pass": True, "source_builds": installs})
        print(f"PASS {name}: {installs} source build(s)", flush=True)

    def input_hash(overrides=None):
        Path(env["GITHUB_OUTPUT"]).write_text("")
        result = run_step("Identify nfpm build inputs", overrides)
        assert result.returncode == 0, result.stdout
        return Path(env["GITHUB_OUTPUT"]).read_text().strip()

    original_hash = input_hash()
    assert original_hash != input_hash({"GOAMD64": "v3"})
    assert original_hash != input_hash({"GOFLAGS": "-trimpath"})
    assert original_hash != input_hash({"CGO_ENABLED": "1"})
    assert original_hash != input_hash({"GOTOOLCHAIN": "go1.27.4"})
    results.append({"case": "compile-input-key-invalidation", "pass": True})

    check("cold-miss", 1)
    binary = Path(env["GOBIN"]) / "nfpm"
    checksum = binary.with_name("nfpm.sha256")
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    archive = root / "cache.tar"
    with tarfile.open(archive, "w") as cache:
        cache.add(binary, arcname="nfpm")
        cache.add(checksum, arcname="nfpm.sha256")
    restored = root / "restored"
    restored.mkdir()
    with tarfile.open(archive) as cache:
        cache.extractall(restored, filter="data")
    env["GOBIN"] = str(restored)
    binary = restored / "nfpm"
    checksum = restored / "nfpm.sha256"
    check("warm-restored-offline", 0, {"GOPROXY": "off", "NFPM_FAIL_INSTALL": "1"})
    assert hashlib.sha256(binary.read_bytes()).hexdigest() == digest

    corrupt = binary.with_name("corrupt-nfpm")
    corrupt.write_bytes(binary.read_bytes() + b"corrupt cache")
    corrupt.chmod(0o755)
    corrupt.replace(binary)
    check("corrupt-binary", 1)
    checksum.unlink()
    check("missing-checksum", 1)
    binary.unlink()
    check("missing-binary", 1)
    binary.chmod(0o644)
    check("missing-execute-permission", 1)
    shutil.copyfile("/bin/true", restored / "wrong-command")
    (restored / "wrong-command").chmod(0o755)
    (restored / "wrong-command").replace(binary)
    checksum.write_text(hashlib.sha256(binary.read_bytes()).hexdigest() + "  nfpm\n")
    check("wrong-metadata-with-valid-checksum", 1)

    # A valid binary/checksum of the wrong pinned module must not be reused.
    check("version-change", 1, {"NFPM_VERSION": "v2.49.1"})
    check("wrong-version-restored", 1)
    check("toolchain-change", 1, {"GOTOOLCHAIN": "go1.27.4"})
    check("wrong-toolchain-restored", 1)
    check("warm-after-recovery", 0, {"GOPROXY": "off", "NFPM_FAIL_INSTALL": "1"})
    metadata = subprocess.check_output(
        [env["NFPM_REAL_GO"], "version", "-m", str(binary)], env=env, text=True
    )
    (root / "nfpm-build-metadata.txt").write_text(metadata)

    check("failed-source-install", 1, {
        "GOBIN": str(root / "failed"), "NFPM_FAIL_INSTALL": "1",
    }, success=False)
    check("invalid-source-output", 1, {
        "GOBIN": str(root / "invalid"), "NFPM_BAD_INSTALL": "1",
    }, success=False)
    (root / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
