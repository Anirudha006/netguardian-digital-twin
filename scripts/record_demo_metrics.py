import os
import sys
import json
import tempfile

# Add backend directory to sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "backend"))

# Use isolated temporary database so root netguardian.db is NEVER touched
tmp_fd, tmp_db_path = tempfile.mkstemp(prefix="ng_demo_metrics_", suffix=".db")
os.close(tmp_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{tmp_db_path}"

from app.database import SessionLocal, Base, engine, ensure_migrations
from app.utils.seed_data import seed_database
from app.simulation.scenario_manager import demo_manager
from app.services.health_calculator import calculate_network_health
from app.digital_twin.twin_engine import digital_twin
from app.models.user import User

def main():
    Base.metadata.create_all(bind=engine)
    ensure_migrations()
    db = SessionLocal()
    seed_database(db, force_reset=True)
    admin_user = db.query(User).filter(User.username == "admin").first()

    # Step 0: Initial Reset
    reset_res = demo_manager.reset_demo(db, admin_user=admin_user)
    initial_health = calculate_network_health(db)["score"]

    records = {
        "reset_before": {
            "result": reset_res,
            "network_health": initial_health,
            "path_risk": 0.0,
            "reached_targets": 0
        },
        "steps": []
    }

    print("=" * 80)
    print(f"{'Step':6} | {'Title':30} | {'Health':8} | {'Path Risk':10} | {'Reached':8} | {'Action'}")
    print("=" * 80)
    print(f"{'Reset':6} | {'Baseline Clean Posture':30} | {initial_health:7.1f}% | {0.0:10.1f} | {0:8} | Pristine state")

    for step in range(1, 13):
        res = demo_manager.execute_step(step, db, user=admin_user)
        h = calculate_network_health(db)["score"]
        
        # Path risk & reached targets calculation
        if step in [9, 10]:
            sim_data = digital_twin.simulate_what_if_compromise(source_device_name=demo_manager.rogue_device_name, db=db, scenario="WHAT_IF_COMPROMISE")
            path_risk = sim_data.get("simulated_risk_score", 0.0)
            reached = len(sim_data.get("critical_assets_at_risk", []))
        elif step in [11, 12]:
            path_risk = 0.0
            reached = 0
        else:
            path_risk = 0.0
            reached = 0

        step_record = {
            "step_number": step,
            "title": res["title"],
            "action": res.get("action"),
            "affected_device": res.get("affected_device"),
            "health_score": h,
            "path_risk": path_risk,
            "reached_targets": reached,
            "raw_response": res
        }
        records["steps"].append(step_record)
        print(f"Step {step:<2} | {res['title'][:30]:30} | {h:7.1f}% | {path_risk:10.1f} | {reached:8} | {res.get('action')}")

    # Final Reset
    final_reset = demo_manager.reset_demo(db, admin_user=admin_user)
    final_health = calculate_network_health(db)["score"]
    records["reset_after"] = {
        "result": final_reset,
        "network_health": final_health,
        "path_risk": 0.0,
        "reached_targets": 0
    }
    print(f"{'Reset':6} | {'Restored Baseline':30} | {final_health:7.1f}% | {0.0:10.1f} | {0:8} | Demo reset")
    print("=" * 80)

    out_file = os.path.join(ROOT_DIR, "docs", "demo_metrics.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    print(f"\nSaved raw JSON metrics to: {out_file}")
    db.close()
    try:
        if os.path.exists(tmp_db_path):
            os.remove(tmp_db_path)
    except Exception:
        pass

if __name__ == "__main__":
    main()
