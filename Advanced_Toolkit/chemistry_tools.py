"""Molecular mass calculator using a clearly documented sample atomic-weight dataset.

Sample Dataset Source & Scope:
- Rounded standard atomic weights (g/mol) for 20 common elements encountered in
  introductory chemistry (based on IUPAC standard reference values, rounded to
  3 decimal places for educational clarity).
- Extend ATOMIC_WEIGHTS_SAMPLE if you need heavier or less common elements.
"""

from dataclasses import dataclass
import re

# Clearly documented sample atomic-weight table: element symbol -> g/mol
ATOMIC_WEIGHTS_SAMPLE: dict[str, float] = {
    "H": 1.008,    # Hydrogen
    "He": 4.003,   # Helium
    "C": 12.011,   # Carbon
    "N": 14.007,   # Nitrogen
    "O": 15.999,   # Oxygen
    "F": 18.998,   # Fluorine
    "Na": 22.990,  # Sodium
    "Mg": 24.305,  # Magnesium
    "Al": 26.982,  # Aluminum
    "Si": 28.085,  # Silicon
    "P": 30.974,   # Phosphorus
    "S": 32.060,   # Sulfur
    "Cl": 35.450,  # Chlorine
    "K": 39.098,   # Potassium
    "Ca": 40.078,  # Calcium
    "Fe": 55.845,  # Iron
    "Cu": 63.546,  # Copper
    "Zn": 65.380,  # Zinc
    "Br": 79.904,  # Bromine
    "I": 126.904,  # Iodine
}

# Regex matching tokens like "C", "Cl", "H2", "O12" (flat formulas without parentheses)
TOKEN_PATTERN = re.compile(r"([A-Z][a-z]?)(\d*)")


@dataclass(frozen=True)
class MassBreakdown:
    """Result container holding total molar mass and per-element counts."""

    formula: str
    counts: dict[str, int]
    molar_mass_g_mol: float


def parse_formula(formula: str) -> dict[str, int]:
    """Parse a simple chemical formula (e.g., 'C6H12O6') into element counts.

    Note: Parenthesized groups such as Ca(OH)2 are not supported in this
    beginner-friendly parser.
    """
    cleaned = formula.strip()
    if not cleaned:
        raise ValueError("Chemical formula cannot be empty.")

    counts: dict[str, int] = {}
    position = 0
    for match in TOKEN_PATTERN.finditer(cleaned):
        # Ensure there are no unexpected characters between matched tokens
        if match.start() != position:
            raise ValueError(f"Unsupported or invalid syntax in formula: '{formula}'")
        element, count_str = match.groups()
        count = int(count_str) if count_str else 1
        counts[element] = counts.get(element, 0) + count
        position = match.end()

    if position != len(cleaned):
        raise ValueError(f"Unsupported or invalid syntax in formula: '{formula}'")
    return counts


def calculate_molecular_mass(
    formula: str, atomic_weights: dict[str, float] = ATOMIC_WEIGHTS_SAMPLE
) -> MassBreakdown:
    """Calculate total molar mass (g/mol) for a chemical formula."""
    counts = parse_formula(formula)
    total_mass = 0.0
    for element, count in counts.items():
        if element not in atomic_weights:
            raise KeyError(
                f"Element '{element}' is not in the sample atomic-weight dataset."
            )
        total_mass += atomic_weights[element] * count
    return MassBreakdown(formula=formula, counts=counts, molar_mass_g_mol=total_mass)


def percent_composition(breakdown: MassBreakdown) -> dict[str, float]:
    """Return mass percentage (%) contributed by each element in a compound."""
    return {
        element: (ATOMIC_WEIGHTS_SAMPLE[element] * count / breakdown.molar_mass_g_mol) * 100.0
        for element, count in breakdown.counts.items()
    }


def main() -> None:
    sample_compounds = ["H2O", "CO2", "NaCl", "H2SO4", "C6H12O6", "C2H5OH"]

    print("=== Molecular Mass Calculator (Sample IUPAC Dataset) ===")
    print(f"Elements in sample dataset: {len(ATOMIC_WEIGHTS_SAMPLE)}")
    print("-" * 55)
    for formula in sample_compounds:
        result = calculate_molecular_mass(formula)
        print(
            f"{result.formula:<10} -> {result.molar_mass_g_mol:8.3f} g/mol  "
            f"| atoms: {result.counts}"
        )

    # Detailed breakdown example for glucose (C6H12O6)
    glucose = calculate_molecular_mass("C6H12O6")
    pct = percent_composition(glucose)
    print("\n=== Percent Composition: Glucose (C6H12O6) ===")
    for element, percentage in pct.items():
        print(f"  {element:<2}: {percentage:6.2f}%")


if __name__ == "__main__":
    main()
