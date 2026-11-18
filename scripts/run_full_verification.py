import hashlib
import subprocess
import os
import sys

def get_hash(path):
    if not os.path.exists(path):
        return "NOT_FOUND"
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().upper()

def main():
    root_db = "netguardian.db"
    be_db = os.path.join("backend", "netguardian.db")
    out_file = os.path.join("docs", "test_output_phase10.txt")

    h1_root = get_hash(root_db)
    h1_be = get_hash(be_db)

    print(f"BEFORE: root={h1_root} backend={h1_be}")

    with open(out_file, "w", encoding="utf-8") as out:
        out.write(f"BEFORE: root={h1_root} backend={h1_be}\n")

    cmd = [sys.executable, "-m", "pytest", "-v", "--tb=short", "--cov=app", "--cov-report=term-missing"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")

    with open(out_file, "a", encoding="utf-8") as out:
        out.write(proc.stdout)

    h2_root = get_hash(root_db)
    h2_be = get_hash(be_db)

    unchanged_root = (h1_root == h2_root)
    unchanged_be = (h1_be == h2_be)

    after_msg = f"\nAFTER: root={h2_root} backend={h2_be}\nROOT_UNCHANGED={unchanged_root} BACKEND_UNCHANGED={unchanged_be}\n"
    print(after_msg)

    with open(out_file, "a", encoding="utf-8") as out:
        out.write(after_msg)

    print(f"Process exited with returncode {proc.returncode}")
    sys.exit(proc.returncode)

if __name__ == "__main__":
    main()
