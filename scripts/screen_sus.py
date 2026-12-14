"""Screen the deposited PXD069517 tables for taxon-resolved SusC and SusD/RagB support.

Run: python screen_sus.py /directory/with/three/xlsx/files
Dependencies: pandas and openpyxl. The output is a species-level summary.
Source: https://www.ebi.ac.uk/pride/archive/projects/PXD069517
"""

import argparse
import re
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


SUS_D = "K21572"
SUS_C = "K21573"
PEPTIDES = "MGDB_peptides_intensities_tax-funct_annotations.xlsx"
TARGET = re.compile(r"(?<![A-Za-z0-9])K2157[23](?![A-Za-z0-9])")


def load_groups(directory):
    legend = pd.read_excel(directory / "sample_code_legend.xlsx")
    patients = pd.read_excel(
        directory / "Patients_metadata.xlsx", sheet_name="Anthropometric & clinical data"
    )
    merged = legend.merge(patients, on="Patient code", how="outer", validate="one_to_one")
    if len(merged) != 28 or merged[["Proteome Discoverer code", "Comorbidity"]].isna().any().any():
        raise ValueError("Expected 28 matched samples with complete group metadata")
    groups = merged.set_index("Proteome Discoverer code")["Comorbidity"]
    groups = groups.str.strip().str.lower().ne("none")
    if set(groups.index) != {f"F{i}" for i in range(1, 29)} or groups.sum() != 14:
        raise ValueError("Unexpected sample codes or group sizes")
    return groups.rename(index=lambda code: f"Abundance {code}")


def read_targets(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["Sheet1"].values
        header = next(rows)
        ko_index = header.index("KEGG_ko")
        selected = []
        total = 0
        for row in rows:
            total += 1
            if TARGET.search(str(row[ko_index])):
                selected.append(row)
    finally:
        book.close()
    data = pd.DataFrame(selected, columns=header)
    if data["Sequence"].isna().any() or data["Sequence"].duplicated().any():
        raise ValueError("Check peptide sequence duplicates before counting")
    print(f"Peptide rows: {total}. With at least one target KO: {len(data)}.")
    return data


def summarize(data, groups):
    # Exclude shared peptides and cells with multiple or incomplete KO assignments.
    # The species comes from the peptide taxonomy, not the representative protein name.
    keep = (
        data["Confidence"].eq("High")
        & data["Quan Info"].fillna("").ne("Shared")
        & data["KEGG_ko"].isin([SUS_D, SUS_C])
        & data[groups.index].gt(0).any(axis=1)
    )
    usable = data.loc[keep].dropna(subset=["species"]).copy()
    print(f"Strict rows: {keep.sum()}. With species labels: {len(usable)}.")
    if usable.empty:
        raise ValueError("No peptides have species-level support")
    # Leucine and isoleucine are indistinguishable here. Count each sequence once.
    usable["peptide"] = usable["Sequence"].str.upper().str.replace("I", "L", regex=False)
    if usable["peptide"].duplicated().any():
        raise ValueError("Ambiguous I/L-equivalent sequences require review")
    positive = usable[groups.index].gt(0)
    counts = positive.groupby([usable["species"], usable["KEGG_ko"]]).sum()
    species = pd.Index(sorted(usable["species"].unique()), name="species")
    c = counts.xs(SUS_C, level=1).reindex(species, fill_value=0)
    d = counts.xs(SUS_D, level=1).reindex(species, fill_value=0)
    one_each = (c >= 1) & (d >= 1)
    two_each = (c >= 2) & (d >= 2)
    result = pd.DataFrame(index=species)
    result["samples_ge1_peptide_each_KO_of_28"] = one_each.sum(axis=1)
    result["samples_ge2_peptides_each_KO_of_28"] = two_each.sum(axis=1)
    result["CD_only_ge2_each_of_14"] = two_each.loc[:, ~groups].sum(axis=1)
    result["CD_plus_autoimmunity_ge2_each_of_14"] = two_each.loc[:, groups].sum(axis=1)
    result["candidate_ge14_of_28"] = result["samples_ge2_peptides_each_KO_of_28"] >= 14
    result["sensitivity_ge7_in_each_group"] = (
        (result["CD_only_ge2_each_of_14"] >= 7)
        & (result["CD_plus_autoimmunity_ge2_each_of_14"] >= 7)
    )
    return result.sort_values("samples_ge2_peptides_each_KO_of_28", ascending=False, kind="stable")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--out", type=Path, default=Path("PXD069517_Sus_screen.tsv"))
    args = parser.parse_args()
    groups = load_groups(args.directory)
    result = summarize(read_targets(args.directory / PEPTIDES), groups)
    result.to_csv(args.out, sep="\t")
    print(result.loc[result["candidate_ge14_of_28"]].to_string())


if __name__ == "__main__":
    main()
