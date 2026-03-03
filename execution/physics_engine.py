import numpy as np
from scipy.constants import pi, speed_of_sound
import math

class AcousticEngine:
    def __init__(self, freq=40000, rho=1.225, c=343):
        """
        Initialize the physics engine.
        freq: Frequency in Hz (default 40kHz)
        rho: Density of the medium (kg/m^3)
        c: Speed of sound in the medium (m/s)
        """
        self.freq = freq
        self.omega = 2 * pi * freq
        self.k = self.omega / c
        self.rho = rho
        self.c = c
        
    def calculate_pressure(self, x, y, transducers):
        """
        Calculate complex pressure at (x, y) from a set of transducers.
        transducers: List of dicts {'pos': (x, y), 'phase': phi, 'amp': A}
        """
        p_total = 0j
        for t in transducers:
            tx, ty = t['pos']
            r = np.sqrt((x - tx)**2 + (y - ty)**2 + 0.01**2) # 10mm offset for 2D plane
            # Rayleigh Integral simplified for point source
            # p = i * rho * c * k / (2*pi) * (Q * exp(-ikr) / r)
            # We'll use a normalized version for the simulator
            phase_shift = self.k * r + t['phase']
            contribution = (t['amp'] / r) * np.exp(1j * phase_shift)
            p_total += contribution
        return p_total

    def calculate_potential(self, x, y, transducers):
        """
        Calculates the Gorkov potential at (x, y).
        Simplified version for real-time simulation.
        """
        # Finite difference gradient for potential calculation
        h = 1e-4
        p = self.calculate_pressure(x, y, transducers)
        px = self.calculate_pressure(x + h, y, transducers)
        py = self.calculate_pressure(x, y + h, transducers)
        
        grad_p_sq = (np.abs(px - p)/h)**2 + (np.abs(py - p)/h)**2
        p_sq = np.abs(p)**2
        
        # Gorkov Potential U = K1*<p^2> - K2*<|grad p|^2>
        # For a small sphere in air:
        # U = V * ( (1/2)*f1*kappa*<p^2> - (3/4)*f2*rho*<v^2> )
        # Here we return a relative value for the control loop
        return 0.5 * p_sq - 0.75 * grad_p_sq / (self.omega**2)

if __name__ == "__main__":
    # Test
    engine = AcousticEngine()
    transducers = [
        {'pos': (0, 0), 'phase': 0, 'amp': 1},
        {'pos': (0.01, 0), 'phase': pi, 'amp': 1}
    ]
    print(f"Potential at center: {engine.calculate_potential(0.005, 0, transducers)}")
