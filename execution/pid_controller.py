class AcousticPID:
    def __init__(self, kp=1.5, ki=0.1, kd=0.05):
        # PID Constants (These are the values the "Self-Anneal" rule will tune)
        self.kp = kp  # Proportional: Pushes back based on current distance
        self.ki = ki  # Integral: Pushes back based on accumulated past errors
        self.kd = kd  # Derivative: Dampens the push to prevent overshooting
        
        self.integral_sum = 0.0

    def calculate_phase_adjustment(self, current_pos, target_pos, last_error, dt=0.02):
        """
        Calculates the phase shift required to center the particle.
        dt is the 20ms sensor latency we injected.
        """
        # Calculate current error
        error = target_pos - current_pos
        
        # Proportional Term
        p_term = self.kp * error
        
        # Integral Term (accumulated error over time to fix steady-state drift)
        self.integral_sum += error * dt
        
        # Anti-windup: Prevent the integral from building up infinitely if stuck
        self.integral_sum = max(min(self.integral_sum, 10.0), -10.0)
        i_term = self.ki * self.integral_sum
        
        # Derivative Term (predicts future trend based on rate of change)
        # Calculates velocity of the error
        derivative = (error - last_error) / dt
        d_term = self.kd * derivative
        
        # Total Control Output (Phase Adjustment in degrees or radians)
        phase_adjustment = p_term + i_term + d_term
        
        return phase_adjustment, error

    def self_anneal(self, out_of_bounds=False):
        """
        Adjust Kp if the particle flies out of bounds (Self-Annealing).
        """
        if out_of_bounds:
            old_kp = self.kp
            self.kp *= 0.8
            print(f"Self-Anneal: Reducing Kp from {old_kp:.4f} to {self.kp:.4f}")
        else:
            if abs(self.integral_sum) < 0.01: # Use integral_sum as stability indicator
                self.kp *= 1.01
                self.kp = min(self.kp, 2.0)
