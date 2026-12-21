# Biology

Workspace folder for life sciences tasks, sequence analysis, biological modeling, bioinformatics notes, and experimental data analysis.

## What Belongs Here

- DNA, RNA, and protein sequence utilities
- Population growth and ecological modeling
- Bioinformatics workflows and annotation notes
- Biological assay calculations and data exploration

## Starter File

- [`biology_starter.py`](./biology_starter.py) — Uses the Python standard library to validate a DNA sequence, count nucleotides, compute GC content, transcribe DNA to mRNA, and generate the reverse complement.

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe Biology\biology_starter.py
```

## Sample Project Idea

**FASTA Sequence QC Report:** Write a tool that reads a multi-record FASTA file, validates each sequence, computes length, GC content, and ambiguous base (`N`) percentages, and outputs a summary table suitable for inclusion in a lab report.

## Suggested Organization

Create one subfolder per project (for example, `Biology/gc_content_qc/`), keep source sequence files in `../Data_Files/`, and store finished summaries in `../Reports/`.
