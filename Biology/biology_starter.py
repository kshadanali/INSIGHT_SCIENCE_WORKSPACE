"""Beginner-friendly Biology starter script: basic DNA sequence analysis."""

COMPLEMENT_MAP = str.maketrans("ACGT", "TGCA")


def validate_dna(sequence: str) -> str:
    """Normalize a DNA sequence to uppercase and verify it contains only A, C, G, T."""
    cleaned = sequence.strip().upper()
    invalid_bases = set(cleaned) - {"A", "C", "G", "T"}
    if invalid_bases:
        raise ValueError(f"Invalid DNA bases found: {sorted(invalid_bases)}")
    return cleaned


def gc_content(sequence: str) -> float:
    """Return the percentage of G and C bases in a validated DNA sequence."""
    if not sequence:
        return 0.0
    gc_count = sequence.count("G") + sequence.count("C")
    return (gc_count / len(sequence)) * 100.0


def reverse_complement(sequence: str) -> str:
    """Return the reverse complement of a DNA sequence (5' -> 3')."""
    return sequence.translate(COMPLEMENT_MAP)[::-1]


def transcribe_to_mrna(sequence: str) -> str:
    """Transcribe a coding DNA strand to mRNA by replacing T with U."""
    return sequence.replace("T", "U")


def main() -> None:
    raw_sequence = "atggccattgtaatgggccgctgaaagggtgcccgatag"
    dna = validate_dna(raw_sequence)

    # Count occurrences of each nucleotide
    counts = {base: dna.count(base) for base in ("A", "C", "G", "T")}

    print("=== DNA Sequence Analysis ===")
    print(f"Length             : {len(dna)} bp")
    print(f"Sequence (5'->3')  : {dna}")
    print(f"Base counts        : {counts}")
    print(f"GC content         : {gc_content(dna):.2f}%")
    print(f"mRNA transcript    : {transcribe_to_mrna(dna)}")
    print(f"Reverse complement : {reverse_complement(dna)}")


if __name__ == "__main__":
    main()
