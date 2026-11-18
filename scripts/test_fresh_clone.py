import os
import sys
import subprocess
import time
import requests

def main():
    temp_dir = os.path.join(os.environ.get('TEMP', 'C:\\Temp'), 'netguardian_fresh_clone_test')
    print(f"Working in temp_dir: {temp_dir}")

    # 1. Seed Database
    print("\n--- 1. SEEDING DATABASE ---")
    env = os.environ.copy()
    env['PYTHONPATH'] = os.path.join(temp_dir, 'backend')
    seed_code = (
        "from app.database import Base, engine, SessionLocal; "
        "from app.utils.seed_data import seed_database; "
        "Base.metadata.create_all(bind=engine); "
        "db = SessionLocal(); "
        "seed_database(db); "
        "db.close(); "
        "print('SEED_SUCCESS')"
    )
    res = subprocess.run([sys.executable, "-c", seed_code], cwd=temp_dir, env=env, capture_output=True, text=True)
    print("Seed stdout:", res.stdout.strip())
    if res.stderr:
        print("Seed stderr:", res.stderr.strip())

    # 2. Build Frontend
    print("\n--- 2. FRONTEND BUILD ---")
    res_bld = subprocess.run(["npm.cmd", "--prefix", "frontend", "run", "build"], cwd=temp_dir, capture_output=True, text=True)
    print("Build returncode:", res_bld.returncode)
    lines_bld = res_bld.stdout.strip().splitlines()
    for l in lines_bld[-8:]:
        print("  ", l)

    # 3. Start ephemeral backend server on port 18090
    print("\n--- 3. STARTING BACKEND (Port 18090) ---")
    be_cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", "127.0.0.1", "--port", "18090"]
    be_proc = subprocess.Popen(be_cmd, cwd=temp_dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for backend to be ready
    ready = False
    for attempt in range(15):
        time.sleep(1)
        try:
            r_root = requests.get("http://127.0.0.1:18090/", timeout=1)
            if r_root.status_code == 200:
                print(f"Backend root probe (attempt {attempt+1}):", r_root.status_code, r_root.json())
                ready = True
                break
        except Exception:
            pass

    if not ready:
        be_proc.terminate()
        raise RuntimeError("Backend server failed to respond within 15 seconds")

    try:
        # 4. Login as admin
        print("\n--- 4. LOGIN AS ADMIN ---")
        s = requests.Session()
        r_login = s.post("http://127.0.0.1:18090/api/auth/login", json={"username": "admin", "password": "admin123"})
        print("Login status:", r_login.status_code)
        token = r_login.json()["access_token"]
        csrf = s.cookies.get("ng_csrf", "")
        headers = {"Authorization": f"Bearer {token}", "X-CSRF-Token": csrf}

        # 5. Run Demo Steps 1 to 12
        print("\n--- 5. RUN DEMO STEPS 1-12 ---")
        for step in range(1, 13):
            r_step = s.post(f"http://127.0.0.1:18090/api/simulation/demo/step/{step}", headers=headers)
            d = r_step.json()
            title = d.get("step_title", "")
            print(f"Step {step:02d}: status={r_step.status_code}, title='{title}'")

        # 6. Reset Demo
        print("\n--- 6. RESET DEMO ---")
        r_rst = s.post("http://127.0.0.1:18090/api/simulation/demo/reset", headers=headers)
        print("Reset status:", r_rst.status_code, r_rst.json().get("message", ""))

    finally:
        be_proc.terminate()
        try:
            be_proc.wait(timeout=2)
        except Exception:
            be_proc.kill()
        print("Backend server terminated.")

    # 7. Run full pytest suite in temp clone
    print("\n--- 7. RUN FULL PYTEST SUITE IN TEMP CLONE ---")
    test_cmd = [sys.executable, "-m", "pytest", "-v", "--tb=short"]
    t_start = time.time()
    res_test = subprocess.run(test_cmd, cwd=temp_dir, env=env, capture_output=True, text=True)
    t_elapsed = time.time() - t_start
    print(f"Pytest completed in {t_elapsed:.2f}s with returncode {res_test.returncode}")
    lines = res_test.stdout.splitlines()
    print("First 15 lines of pytest:")
    for l in lines[:15]:
        print("  ", l)
    print("Last 20 lines of pytest:")
    for l in lines[-20:]:
        print("  ", l)

if __name__ == "__main__":
    main()
