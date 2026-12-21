"""Beginner-friendly Chemistry starter script: molar mass and Ideal Gas Law."""

# Standard atomic weights (g/mol) for a small set of common elements
ATOMIC_MASS_G_PER_MOL = {
    "H": 1.008,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
}

# Universal gas constant in (L * atm) / (mol * K)
R_L_ATM_PER_MOL_K = 0.082057366


def molar_mass(composition: dict[str, int]) -> float:
    """Compute molar mass (g/mol) from an element-to-count dictionary."""
    total = 0.0
    for element, count in composition.items():
        if element not in ATOMIC_MASS_G_PER_MOL:
            raise ValueError(f"Unknown element: {element}")
        total += ATOMIC_MASS_G_PER_MOL[element] * count
    return total


def ideal_gas_volume_l(moles: float, temperature_k: float, pressure_atm: float) -> float:
    """Calculate volume (L) using PV = nRT -> V = nRT / P."""
    return (moles * R_L_ATM_PER_MOL_K * temperature_k) / pressure_atm


def main() -> None:
    # Example 1: Molar mass of water (H2O) and carbon dioxide (CO2)
    water_mass = molar_mass({"H": 2, "O": 1})
    co2_mass = molar_mass({"C": 1, "O": 2})

    # Number of moles in a 10.0 g sample of CO2
    sample_mass_g = 10.0
    co2_moles = sample_mass_g / co2_mass

    # Example 2: Volume of that CO2 gas at 25 C (298.15 K) and 1.0 atm
    temp_k = 298.15
    pressure_atm = 1.0
    volume_l = ideal_gas_volume_l(co2_moles, temp_k, pressure_atm)

    print("=== Molar Mass & Stoichiometry ===")
    print(f"H2O molar mass   : {water_mass:.3f} g/mol")
    print(f"CO2 molar mass   : {co2_mass:.3f} g/mol")
    print(f"CO2 moles (10 g) : {co2_moles:.4f} mol")

    print("\n=== Ideal Gas Law (PV = nRT) ===")
    print(f"Temperature      : {temp_k:.2f} K")
    print(f"Pressure         : {pressure_atm:.2f} atm")
    print(f"Estimated volume : {volume_l:.3f} L")


if __name__ == "__main__":
    main()
