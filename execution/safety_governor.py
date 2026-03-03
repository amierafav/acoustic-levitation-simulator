import math

class SafetyGovernor:
    def __init__(self):
        # Constants
        self.gamma = 0.072  # Surface tension of water/blood in N/m
        self.mi_limit = 1.9 # FDA Medical limit for Mechanical Index
        self.deformation_limit = 0.30 # 30% max squash allowed

    def evaluate_safety(self, current_pressure_mpa, frequency_mhz, radius_m, deformation_pct):
        """
        Evaluates real-time physics to prevent cavitation and fluid atomization.
        Returns a tuple: (is_safe: bool, action: str, amplitude_multiplier: float)
        """
        # 1. Calculate the physical explosion threshold (Laplace Pressure)
        # P_limit = (2 * gamma) / r
        p_limit_pa = (2 * self.gamma) / radius_m
        p_limit_mpa = p_limit_pa / 1e6 # Convert Pascals to MegaPascals
        
        # 2. Calculate Mechanical Index (MI)
        # MI = Peak Negative Pressure (MPa) / sqrt(Frequency (MHz))
        current_mi = current_pressure_mpa / math.sqrt(frequency_mhz)

        # 3. Check Safety Triggers
        if current_mi > self.mi_limit:
            return False, "CRITICAL: Cavitation Risk (MI > 1.9). Emergency Cut.", 0.0
            
        if current_pressure_mpa > p_limit_mpa:
            return False, "CRITICAL: Pressure exceeds structural P_limit. Atomization imminent.", 0.0
            
        if deformation_pct > self.deformation_limit:
            return False, f"WARNING: Aspect ratio deformation at {deformation_pct*100}%. Forced amplitude cut.", 0.5
            
        # If safe, return a "stress gauge" metric (0.0 to 1.0) so the UI can update the color
        stress_level = max(current_mi / self.mi_limit, current_pressure_mpa / p_limit_mpa)
        return True, "Safe", stress_level
