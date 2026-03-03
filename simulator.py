import sys
import os
import time
import random
import numpy as np
from execution.physics_engine import AcousticEngine
from execution.pid_controller import AcousticPID
from execution.safety_governor import SafetyGovernor
from execution.render_ui import generate_dashboard

class StentSimulator:
    def __init__(self):
        # Layer 3 Components
        self.engine = AcousticEngine()
        # Tune PID: Higher Ki to eliminate steady-state error faster
        self.pid = AcousticPID(kp=2.5, ki=1.2, kd=0.5)
        self.governor = SafetyGovernor()
        
        # Simulation State
        self.target_pos = 0.005 # 5mm center
        self.current_pos = 0.004 # Start with 1mm offset
        self.last_error = 0.001
        self.velocity = 0
        
        # Constraints
        self.dt = 0.02 
        
        # Real-time data
        self.history = []
        self.is_running = True
        self.status = "SAFE"
        self.error_val = 0
        self.stress_level = 0
        
    def run_step(self):
        # 1. Physics: Simulate particle motion
        noise = random.uniform(-0.00002, 0.00002) # Further reduced noise for surgical grade
        
        # 2. Control: PID Phase Shift Adjustment
        delayed_pos = self.history[-1] if len(self.history) >= 1 else self.current_pos
        adjustment, current_error = self.pid.calculate_phase_adjustment(
            delayed_pos, self.target_pos, self.last_error, dt=self.dt
        )
        self.last_error = current_error
        
        # 3. Safety: Check Governor
        current_p_mpa = 0.00001 * (1.0 + abs(adjustment)) 
        radius_m = 0.001
        deformation_pct = 0.05 + abs(adjustment) * 0.05 
        
        is_safe, action, stress = self.governor.evaluate_safety(
            current_p_mpa, 0.04, radius_m, deformation_pct
        )
        
        self.status = "SAFE" if is_safe else "CRITICAL"
        if not is_safe and "WARNING" in action:
            self.status = "WARNING"
            
        self.stress_level = stress
        
        if not is_safe and "CRITICAL" in action:
            print(f"{action} SHUTTING DOWN.")
            self.status = "CRITICAL"
            self.is_running = False
            return
            
        # 4. Apply Adjustment (Simulated Physics)
        # Increased force scaling to overcome damping near target
        force = (adjustment * 0.8) + noise
        damping = 0.80 # Slightly more damping for stability at high Ki
        self.velocity = (self.velocity + force * self.dt) * damping
        self.current_pos += self.velocity * self.dt
        
        self.error_val = abs(self.current_pos - self.target_pos)
        self.history.append(self.current_pos)
        
        # Self-Annealing
        if self.current_pos < 0.001 or self.current_pos > 0.009: # Tighter bounds
            self.pid.self_anneal(out_of_bounds=True)
            self.current_pos = self.target_pos
            self.velocity = 0
        else:
            self.pid.self_anneal(out_of_bounds=False)

    def start_simulation(self, iterations=100):
        print("Starting Surgical Precision Levitation Simulation...")
        for i in range(iterations):
            if not self.is_running:
                break
                
            self.run_step()
            
            if i % 5 == 0:
                print(f"Step {i}: Pos={self.current_pos:.4f}m, Error={self.error_val*1000:.3f}mm, Status={self.status}")
                generate_dashboard(self.status, self.error_val * 1000, self.stress_level)
            
            time.sleep(0.05) # Slow down for visibility
            
        # Final UI update
        generate_dashboard(self.status, self.error_val * 1000, self.stress_level)
        print("Simulation Finished.")

if __name__ == "__main__":
    sim = StentSimulator()
    sim.start_simulation(iterations=2000)
