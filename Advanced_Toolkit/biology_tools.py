"""Basic biological data analysis utilities using the Python standard library."""

from collections import Counter

# Standard DNA complement mapping for reverse complement generation
COMPLEMENT_TABLE = str.maketrans("ACGT", "TGCA")

# Subset of the standard genetic code for translating simple DNA/mRNA codons
CODON_TABLE = {
    "AUG": "M",  # Start (Methionine)
    "GCU": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "GGU": "G", "GGC": "G", "GGA": "G", "GGG": "G",
    "UUA": "L", "UUG": "L", "CUU": "L", "CUC": "L", "CUA": "L", "CUG": "L",
    "AUU": "I", "AUC": "I", "AUA": "I",
    "GUU": "V", "GUC": "V", "GUA": "V", "GUG": "V",
    "AAA": "K", "AAG": "K",
    "GAU": "D", "GAC": "D",
    "GAA": "E", "GAG": "E",
    "CCA": "P", "CCC": "P", "CCG": "P", "CCU": "P",
    "UAA": "*", "UAG": "*", "UGA": "*",  # Stop codons
}


def clean_dna(sequence: str) -> str:
    """Uppercase, strip whitespace, and validate DNA characters (A, C, G, T)."""
    seq = sequence.strip().upper()
    invalid = set(seq) - {"A", "C", "G", "T"}
    if invalid:
        raise ValueError(f"Invalid nucleotide(s) found: {sorted(invalid)}")
    return seq


def summarize_sequence(sequence: str) -> dict[str, object]:
    """Compute length, base counts, GC%, and basic Wallace melting temp estimate."""
    seq = clean_dna(sequence)
    counts = dict(Counter(seq))
    a_count = counts.get("A", 0)
    t_count = counts.get("T", 0)
    g_count = counts.get("G", 0)
    c_count = counts.get("C", 0)

    gc_percent = ((g_count + c_count) / len(seq) * 100.0) if seq else 0.0
    # Wallace rule Tm approximation (intended for short primers ~14-20 bp)
    tm_wallace_c = 2 * (a_count + t_count) + 4 * (g_count + c_count)

    return {
        "length_bp": len(seq),
        "counts": {"A": a_count, "C": c_count, "G": g_count, "T": t_count},
        "gc_percent": gc_percent,
        "tm_estimate_c": tm_wallace_c,
    }


def reverse_complement(sequence: str) -> str:
    """Return the 5'->3' reverse complement of a DNA strand."""
    return clean_dna(sequence).translate(COMPLEMENT_TABLE)[::-1]


def transcribe_and_translate(sequence: str) -> tuple[str, str]:
    """Transcribe coding DNA to mRNA and translate complete codons via CODON_TABLE."""
    mrna = clean_dna(sequence).replace("T", "U")
    amino_acids = []
    # Step through mRNA three bases (one codon) at a time
    for i in range(0, len(mrna) - (len(mrna) % 3), 3):
        codon = mrna[i : i + 3]
        amino_acids.append(CODON_TABLE.get(codon, "?"))
    return mrna, "".join(amino_acids)


def main() -> None:
    sample_sequences = {
        "Primer_A": "ATGGCCTAA",
        "Gene_Fragment_1": "ATGGCCATTGTCGAAAGGGTAG",
        "Control_Seq": "GCGCGTATATGCGC",
    }

    print("=== Biological Sequence Batch Summary ===")
    for name, raw_seq in sample_sequences.items():
        stats = summarize_sequence(raw_seq)
        print(
            f"{name:<16} | len={stats['length_bp']:2d} bp | "
            f"GC={stats['gc_percent']:5.1f}% | Tm(approx)={stats['tm_estimate_c']:2d} C | "
            f"counts={stats['counts']}"
        )

    # Detailed demo on Gene_Fragment_1
    seq = sample_sequences["Gene_Fragment_1"]
    mrna, peptide = transcribe_and_translate(seq)
    print("\n=== Detailed Sequence Analysis: Gene_Fragment_1 ===")
    print(f"DNA (5'->3')       : {seq}")
    print(f"Reverse complement : {reverse_complement(seq)}")
    print(f"mRNA transcript    : {mrna}")
    print(f"Translated peptide : {peptide}  ('?' = codon outside small demo table)")


if __name__ == "__main__":
    main()
