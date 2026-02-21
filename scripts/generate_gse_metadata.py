import json
import re
import sys
from datetime import datetime

import GEOparse
import requests



# HTTP helper
def fetch_text(url: str, timeout: int = 30) -> str:
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.text

# GEO HTML ID extraction
def extract_ids_from_geo_html(gse_id: str) -> dict:
    url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gse_id}"
    html = fetch_text(url)

    projects = sorted(set(re.findall(r"(SRP\d+|ERP\d+|DRP\d+)", html)))
    experiments = sorted(set(re.findall(r"(SRX\d+|ERX\d+|DRX\d+)", html)))
    bioprojects = sorted(set(re.findall(r"(PRJNA\d+|PRJEB\d+|PRJDB\d+)", html)))

    return {
        "projects": projects,
        "experiments": experiments,
        "bioprojects": bioprojects,
    }


# SRA term → SRR extraction
def extract_srrs_from_term(term: str) -> list[str]:
    search_url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        f"?db=sra&term={term}&retmode=json"
    )
    j = requests.get(search_url, timeout=30).json()
    id_list = j.get("esearchresult", {}).get("idlist", [])

    srrs = []

    for sra_internal_id in id_list:
        fetch_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=sra&id={sra_internal_id}&retmode=text"
        )
        txt = fetch_text(fetch_url)
        srrs.extend(re.findall(r"SRR\d{6,9}", txt))

    return sorted(set(srrs))


def sra_text_for_srr(srr_id: str) -> str:
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        f"?db=sra&id={srr_id}&retmode=text"
    )
    return fetch_text(url)

# STRICT 10x detection
def detect_10x_from_sra_text(sra_text: str) -> dict:
    t = sra_text.lower()

    evidence = []

    # Must mention chromium OR 10x genomics
    if "10x chromium" in t:
        evidence.append("10x chromium")

    if "10x genomics" in t:
        evidence.append("10x genomics")

    # Must be paired-end RNA-seq
    paired = "<paired/>" in t or "library_layout><paired" in t
    rna_seq = "rna-seq" in t

    if not paired:
        return {
            "is_10x": False,
            "reason": "Not paired-end sequencing",
            "evidence": evidence,
        }

    if not rna_seq:
        return {
            "is_10x": False,
            "reason": "Not RNA-Seq library strategy",
            "evidence": evidence,
        }

    if evidence:
        return {
            "is_10x": True,
            "reason": "10x keywords found in SRA metadata",
            "evidence": evidence,
        }

    return {
        "is_10x": False,
        "reason": "No 10x/Chromium keywords detected",
        "evidence": evidence,
    }


# Species detection
def detect_species_from_geo(gse: GEOparse.GSE) -> str:
    text_parts = []

    for k in ["title", "summary", "overall_design"]:
        text_parts.extend(gse.metadata.get(k, []))

    for _, gsm in gse.gsms.items():
        text_parts.extend(gsm.metadata.get("organism_ch1", []))

    t = " ".join(text_parts).lower()

    human = "homo sapiens" in t or "human" in t
    mouse = "mus musculus" in t or "mouse" in t

    if human and mouse:
        return "mixed"
    if human:
        return "human"
    if mouse:
        return "mouse"
    return "unknown"

# GSM ↔ SRR mapping
def map_gsm_to_srr(gse: GEOparse.GSE, srr_list: list[str]) -> dict:
    mapping = {}

    for srr in srr_list:
        txt = sra_text_for_srr(srr)
        m = re.search(r"GSM\d+", txt)
        if m:
            gsm = m.group(0)
            mapping.setdefault(gsm, []).append(srr)

    for gsm in mapping:
        mapping[gsm] = sorted(set(mapping[gsm]))

    return mapping

# MAIN
def generate_metadata(gse_id: str, out_dir: str = "../configs") -> str:

    gse = GEOparse.get_GEO(geo=gse_id, destdir="../tests")

    ids = extract_ids_from_geo_html(gse_id)

    srp_id = None
    srrs = []

    if ids["projects"]:
        srp_id = ids["projects"][0]
        srrs = extract_srrs_from_term(srp_id)

    if not srrs and ids["experiments"]:
        for exp in ids["experiments"]:
            srrs.extend(extract_srrs_from_term(exp))
        srrs = sorted(set(srrs))

    if not srrs and ids["bioprojects"]:
        for bp in ids["bioprojects"]:
            srrs.extend(extract_srrs_from_term(bp))
        srrs = sorted(set(srrs))

    if not srrs:
        srrs = extract_srrs_from_term(gse_id)

    if not srrs:
        raise RuntimeError("No SRR found. Raw data likely unavailable.")

    # STRICT 10x validation
    first_srr_text = sra_text_for_srr(srrs[0])
    tenx_info = detect_10x_from_sra_text(first_srr_text)

    gsm_to_srr = map_gsm_to_srr(gse, srrs)
    species = detect_species_from_geo(gse)

    status = "APPROVED_FOR_PROCESSING" if tenx_info["is_10x"] else "REJECTED"
    if status == "REJECTED":
        print(f"\n  {gse_id} → REJECTED")
        print(f"Reason: {tenx_info['reason']}")
    else:
        print(f"\n {gse_id} → APPROVED FOR PROCESSING")

    out = {
        "dataset_id": gse_id,
        "srp_id": srp_id,
        "geo_html_ids": ids,
        "technology": tenx_info,
        "species": species,
        "gsm_list": sorted(list(gse.gsms.keys())),
        "srr_list": srrs,
        "samples": gsm_to_srr,
        "status": status,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
    }

    out_path = f"{out_dir}/{gse_id}.json"

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    return out_path


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python generate_gse_metadata.py GSEXXXX")
        sys.exit(1)

    gse_id = sys.argv[1]
    path = generate_metadata(gse_id)
    print(f"Saved: {path}")