# Gut microbiome stability in celiac disease

Microbial Omics, Project 3. Maintained by me, [@chaosintoorder](https://github.com/chaosintoorder)

Do bacterial species associated with SusC and SusD/RagB show different changes in relative abundance over one year in patients starting a gluten-free diet and healthy volunteers following their usual diet?

## Credit to Project 2

This project builds on [Celiac Disease: Impact of a Gluten-Free Diet on the Gut Microbiome](https://github.com/megachispa/celiac-metagenomics), published on GitHub by [@megachispa](https://github.com/megachispa). The Project 2 team selected the original 30 MARCO samples and established the read processing and taxonomic profiling workflow using fastp, Kraken 2 and Bracken.

The [Project 2 report](https://github.com/megachispa/celiac-metagenomics/blob/c75bcdf7d1cc5db8e83155509ef755c928f49199/Celiac_Metagenomics_Report_Barabanova_Florin.pdf) and the [reference version of the repository](https://github.com/megachispa/celiac-metagenomics/tree/c75bcdf7d1cc5db8e83155509ef755c928f49199) document the starting point for this analysis.

## What Project 3 adds

- The [sample manifest](metadata/MARCO_Project3_40.tsv) adds a follow-up visit for each of the 10 healthy volunteers. The study design now includes two visits for each of 10 patients and 10 controls. The 30 original runs match the [Project 2 sample list](https://github.com/megachispa/celiac-metagenomics/blob/c75bcdf7d1cc5db8e83155509ef755c928f49199/metadata/pilot_samples.tsv) by run, BioSample, participant, visit and FASTQ checksums. The originally blank condition field for the 10 baseline controls is labelled `healthy control` here. The batch labels 07 and 08 are proposed processing groups for the additional samples.
- The [metaproteomic screen](scripts/screen_sus.py) uses a separate cohort to identify candidate species with peptide evidence for both SusC and SusD/RagB.
- The planned MARCO analysis compares within-person community changes and changes in candidate species abundance between the two groups. The paired metagenomic analysis is pending.

## Reproduce the candidate screen

Download these three workbooks from [PRIDE PXD069517](https://www.ebi.ac.uk/pride/archive/projects/PXD069517) into a local directory named `data/PXD069517/`.

- `MGDB_peptides_intensities_tax-funct_annotations.xlsx`
- `sample_code_legend.xlsx`
- `Patients_metadata.xlsx`

From the repository root, run the following commands in a Python environment.

```bash
python -m pip install pandas openpyxl
python scripts/screen_sus.py data/PXD069517 --out tables/PXD069517_Sus_screen.tsv
```

The exploratory screen counts distinct high-confidence peptide sequences with positive intensity, a species assignment and a single target KEGG annotation. It excludes peptides marked as shared. For a species to qualify in one sample, at least two peptides must support each of K21573 (SusC) and K21572 (SusD/RagB).

Five species met this criterion in at least 14 of 28 participants. Four met it in at least 7 of 14 participants in each clinical subgroup. The [summary table](tables/PXD069517_Sus_screen.tsv) includes all 47 species with qualifying peptide annotations. These counts describe the Italian metaproteomic cohort. Protein expression in the MARCO participants remains unknown.

## Data sources

- Costigan et al. (2025). [One Year of Gluten-Free Diet Impacts Gut Function and Microbiome in Celiac Disease](https://doi.org/10.1016/j.cgh.2024.11.006). [BioProject PRJNA1023737](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1023737).
- Abbondio et al. (2026). [A human fecal metaproteomic dataset from celiac disease patients on gluten-free diet with or without poly-autoimmunity](https://doi.org/10.1016/j.dib.2026.112501). [ProteomeXchange PXD069517](https://www.ebi.ac.uk/pride/archive/projects/PXD069517).
