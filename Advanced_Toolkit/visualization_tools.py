"""Scientific plotting utilities using Matplotlib and NumPy.

Uses the non-interactive 'Agg' backend so plots save cleanly to PNG files
without requiring a GUI window.
"""

from pathlib import Path
import matplotlib

# Select non-interactive backend BEFORE importing pyplot
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def simulate_damped_oscillator(
    t: np.ndarray, amplitude: float = 1.0, damping: float = 0.25, omega: float = 4.0
) -> tuple[np.ndarray, np.ndarray]:
    """Compute position x(t) and velocity v(t) for an underdamped oscillator."""
    envelope = amplitude * np.exp(-damping * t)
    position = envelope * np.cos(omega * t)
    velocity = -damping * position - omega * envelope * np.sin(omega * t)
    return position, velocity


def create_scientific_figure(output_path: Path) -> Path:
    """Create a 2-panel scientific figure and save it as a PNG file."""
    t = np.linspace(0.0, 10.0, 500)
    x, v = simulate_damped_oscillator(t)
    upper_env = np.exp(-0.25 * t)
    lower_env = -upper_env

    # Create a side-by-side layout with crisp styling
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=150)

    # Panel 1: Time-domain displacement with exponential decay envelope
    ax1.plot(t, x, color="#1f77b4", linewidth=2.0, label="Displacement x(t)")
    ax1.plot(t, upper_env, color="#d62728", linestyle="--", linewidth=1.2, label="Decay envelope")
    ax1.plot(t, lower_env, color="#d62728", linestyle="--", linewidth=1.2)
    ax1.set_title("Damped Harmonic Oscillator")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("Displacement (m)")
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="upper right", fontsize=9)

    # Panel 2: Phase-space portrait (velocity vs. displacement)
    ax2.plot(x, v, color="#2ca02c", linewidth=1.8)
    ax2.scatter([x[0]], [v[0]], color="#ff7f0e", zorder=5, label="Start (t = 0 s)")
    ax2.scatter([x[-1]], [v[-1]], color="#9467bd", zorder=5, label="End (t = 10 s)")
    ax2.set_title("Phase-Space Portrait")
    ax2.set_xlabel("Displacement x (m)")
    ax2.set_ylabel("Velocity v (m/s)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="best", fontsize=9)

    fig.suptitle("Advanced Toolkit — Sample Scientific Visualization", fontsize=13)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)
    return output_path


def main() -> None:
    out_file = Path(__file__).resolve().parent / "sample_scientific_plot.png"
    saved_path = create_scientific_figure(out_file)
    print("=== Scientific Visualization Generated ===")
    print(f"Saved plot to : {saved_path}")
    print(f"File size     : {saved_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
