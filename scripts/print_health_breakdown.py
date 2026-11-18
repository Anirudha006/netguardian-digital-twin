import os
import sys
import tempfile
import json

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "backend"))

tmp_fd, tmp_db_path = tempfile.mkstemp(prefix="ng_health_breakdown_", suffix=".db")
os.close(tmp_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{tmp_db_path}"

from app.database import SessionLocal, Base, engine, ensure_migrations
from app.utils.seed_data import seed_database
from app.simulation.scenario_manager import demo_manager
from app.services.health_calculator import calculate_network_health
from app.models.user import User

def main():
    Base.metadata.create_all(bind=engine)
    ensure_migrations()
    db = SessionLocal()
    seed_database(db, force_reset=True)
    admin_user = db.query(User).filter(User.username == "admin").first()
    demo_manager.reset_demo(db, admin_user=admin_user)

    for s in range(1, 13):
        res = demo_manager.execute_step(s, db, user=admin_user)
        if s in [3, 4, 5, 11, 12]:
            h_data = calculate_network_health(db)
            print(f"=== STEP {s}: {res['title']} ===")
            print(f"Overall Health Score: {h_data['health_score']}% ({h_data['health_status']})")
            print(f"Raw Deductions Sum : {h_data['raw_deductions']} pts (Clamped: {h_data['is_clamped']})")
            print("Penalty Breakdown per Category:")
            for item in h_data.get("breakdown", []):
                print(f"  - {item['category']:25}: -{item['penalty']:.1f} pts")
            print("Penalty Lines (Factors contributing to penalty):")
            if h_data.get("factors"):
                for factor in h_data["factors"]:
                    print(f"  - {factor['label']:30}: {factor['value']} pts")
            else:
                print("  - None (Zero deductions applied)")
            print("Underlying Penalties Map:")
            for p_k, p_v in h_data.get("penalties", {}).items():
                print(f"  - {p_k:25}: -{p_v:.1f} pts")
            print("Active Threats in System:")
            if h_data.get("active_threats"):
                for t in h_data["active_threats"]:
                    print(f"  - [{t.get('severity')}] {t.get('title')} ({t.get('device_name')})")
            else:
                print("  - None")
            print("-" * 65)
            
    db.close()
    engine.dispose()
    try:
        os.remove(tmp_db_path)
    except Exception:
        pass

if __name__ == "__main__":
    main()
