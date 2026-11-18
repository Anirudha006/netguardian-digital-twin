import os
import sys
import subprocess
import time
import requests

def main():
    temp_dir = os.path.join(os.environ.get('TEMP', 'C:\\Temp'), 'netguardian_fresh_clone_test')
    env = os.environ.copy()
    env['PYTHONPATH'] = os.path.join(temp_dir, 'backend')
    be_cmd = [sys.executable, '-m', 'uvicorn', 'app.main:app', '--app-dir', 'backend', '--host', '127.0.0.1', '--port', '18092']
    be_proc = subprocess.Popen(be_cmd, cwd=temp_dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    for _ in range(15):
        time.sleep(1)
        try:
            if requests.get('http://127.0.0.1:18092/').status_code == 200:
                break
        except:
            pass

    try:
        s = requests.Session()
        r_login = s.post('http://127.0.0.1:18092/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
        tok = r_login.json()['access_token']
        csrf = s.cookies.get('ng_csrf', '')
        headers = {'Authorization': f'Bearer {tok}', 'X-CSRF-Token': csrf}

        s.post('http://127.0.0.1:18092/api/simulation/demo/reset', headers=headers)
        print("Demo reset to baseline.")
        for step in range(1, 13):
            r = s.post('http://127.0.0.1:18092/api/simulation/demo/step', json={'step_number': step}, headers=headers)
            d = r.json()
            title = d.get('title')
            page = d.get('target_page')
            print(f"Step {step:02d}: status={r.status_code}, title='{title}', target_page='{page}'")

        r_rst = s.post('http://127.0.0.1:18092/api/simulation/demo/reset', headers=headers)
        print("Reset:", r_rst.status_code, r_rst.json().get('message'))
    finally:
        be_proc.terminate()
        try:
            be_proc.wait(timeout=2)
        except:
            be_proc.kill()

if __name__ == '__main__':
    main()
