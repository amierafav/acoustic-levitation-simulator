from simulator import StentSimulator
import random

def test_safety_override():
    print("Testing Safety Override...")
    sim = StentSimulator()
    # Force a high deformation by modifying the run_step logic or input
    # Let's monkeypatch run_step to inject high deformation
    original_run_step = sim.run_step
    
    def forced_deformation_step():
        # Inject high adjustment to trigger deformation warning in governor
        noise = random.uniform(-0.0001, 0.0001)
        adjustment = 5.0 # High adjustment
        
        current_p_mpa = 0.00001 * (1.0 + abs(adjustment)) 
        radius_m = 0.001
        deformation_pct = 0.35 # TRIGGER: > 0.30
        
        is_safe, action, stress = sim.governor.evaluate_safety(
            current_p_mpa, 0.04, radius_m, deformation_pct
        )
        
        sim.status = "SAFE" if is_safe else "CRITICAL"
        if not is_safe and "WARNING" in action:
            sim.status = "WARNING" # The user's code returns WARNING for deformation
            
        sim.stress_level = stress
        print(f"FORCED STEP: Safe={is_safe}, Action={action}, Status={sim.status}")
        
        if not is_safe and "CRITICAL" in action:
            print(f"{action} SHUTTING DOWN.")
            sim.is_running = False
            
    sim.run_step = forced_deformation_step
    sim.start_simulation(iterations=10)
    print("Safety Override Test Finished.")

if __name__ == "__main__":
    test_safety_override()
