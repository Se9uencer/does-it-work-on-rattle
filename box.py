"""Runs a shell script with Rattle inside Docker: no network, no privileges, files in and out through pipes."""
import os, shutil, subprocess, sys
DOCKER = shutil.which("docker") or "/Applications/Docker.app/Contents/Resources/bin/docker"
IMAGE = os.environ.get("IMAGE", "debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c")
RATTLE = os.environ.get("RATTLE") or (os.path.abspath("rattle-toolchain") if os.path.exists("rattle-toolchain/ready") else sys.exit("Run get_rattle.py first."))
def run(script, data):
    r = subprocess.run([DOCKER, "run", "--rm", "-i", "--init", "--network", "none", "--platform", "linux/amd64", "--user", "65534", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--memory", os.environ.get("MEMORY", "14g"), "--oom-score-adj", "1000", "--tmpfs", "/tmp:exec,mode=1777", "-e", "HOME=/tmp", "-v", RATTLE + ":/rattle:ro", "--entrypoint", "/bin/bash", IMAGE, "-c", script], input=data, capture_output=True)
    if r.returncode: sys.exit("Docker or Rattle failed:\n" + r.stderr.decode(errors="replace")[-2000:])
    return r.stdout
