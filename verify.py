"""Check the SAT witness and require external drat-trim for both UNSAT claims."""
import argparse
import os
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAIR = ["v_BRAF_P", "v_MTORC1_P"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_cnf(folder):
    header, *rows = (folder / "problem.cnf").read_text().splitlines()
    p, fmt, n, count = header.split()
    n = int(n)
    require((p, fmt) == ("p", "cnf") and len(rows) == int(count), "bad header")
    clauses = []
    for row in rows:
        lits = list(map(int, row.split()))
        require(lits[-1] == 0 and all(0 < abs(x) <= n for x in lits[:-1]), "bad row")
        clauses.append(lits[:-1])
    return n, clauses


def witness(folder):
    n, clauses = read_cnf(folder)
    bits = (folder / "model.bits").read_text().strip()
    require(len(bits) == n and set(bits) <= set("01"), "invalid assignment")
    true = {i if b == "1" else -i for i, b in enumerate(bits, 1)}
    require(all(true.intersection(c) for c in clauses), "false clause")
    selectors = json.loads((folder / "problem.map.json").read_text())["selectors"]
    chosen = [[k for k, v in s.items() if v in true] for s in selectors]
    require(chosen == [[x] for x in PAIR], "wrong pair")
    print("SAT    proposal", *PAIR, len(clauses), "clauses checked")


def audit_sources(archive):
    from encoding import rebuild
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as tmp:
        models = {}
        for key, digest in json.loads((ROOT / "model-hashes.json").read_text()).items():
            name, = [s for s in z.namelist() if f"/[id-{key}]" in s and s.endswith("/model.bnet")]
            raw = z.read(name)
            require(hashlib.sha256(raw).hexdigest() == digest, "wrong BBM version")
            models[key] = Path(tmp) / (key + ".bnet")
            models[key].write_bytes(raw)
        rebuild(models, ROOT)


def check_proofs(executable):
    for key in ("268", "269"):
        folder = ROOT / key
        print(f"Checking {key} with {executable}", flush=True)
        result = subprocess.run(
            [str(executable), str(folder / "problem.cnf"), str(folder / "proof.drat")],
            capture_output=True, text=True, timeout=60,
        )
        print(result.stdout, end="")
        if result.stderr:
            print(result.stderr)
        require(result.returncode == 0 and "s VERIFIED" in result.stdout.splitlines(),
                f"drat-trim did not verify {key}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="pinned BBM ZIP")
    parser.add_argument("--drat", help="use an existing drat-trim executable")
    args = parser.parse_args()
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    witness(ROOT / "proposal")
    if args.drat:
        check_proofs(args.drat)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / ("drat-trim.exe" if os.name == "nt" else "drat-trim")
            source = ROOT / "third_party" / "drat-trim" / "drat-trim.c"
            print("Building upstream drat-trim with gcc", flush=True)
            flags = ["-Dgetc_unlocked=getc"] if os.name == "nt" else ["-D_POSIX_C_SOURCE=200809L"]
            subprocess.run(["gcc", str(source), *flags, "-std=c99", "-O2", "-o", str(binary)],
                           check=True, timeout=120)
            check_proofs(binary)
    if args.source:
        audit_sources(args.source)
    print("PASS  SAT witness checked by Python | UNSAT 268 and 269 verified by drat-trim")


if __name__ == "__main__":
    main()
