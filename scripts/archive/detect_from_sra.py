import requests
import re
import sys


def get_srr_list(gse_id):
    search_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=sra&term={gse_id}&retmode=json"
    search_resp = requests.get(search_url).json()
    id_list = search_resp["esearchresult"]["idlist"]

    srr_list = []

    for sra_id in id_list:
        fetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={sra_id}&retmode=text"
        fetch_resp = requests.get(fetch_url).text
        matches = re.findall(r"SRR\d+", fetch_resp)
        srr_list.extend(matches)

    return list(set(srr_list))


def inspect_sra_metadata(srr):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={srr}&retmode=text"
    text = requests.get(url).text.lower()

    if "single cell" in text:
        return True

    if "10x" in text or "chromium" in text:
        return True

    return False


def main(gse_id):
    print("Fetching SRR list...")
    srr_list = get_srr_list(gse_id)

    if not srr_list:
        print("No SRR found")
        return

    print(f"Found {len(srr_list)} SRR")

    for srr in srr_list[:3]:  # check first 3
        print(f"Inspecting {srr}...")
        if inspect_sra_metadata(srr):
            print("✅ Likely single-cell / 10x dataset")
            return

    print("❌ No evidence of 10x / single-cell found")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python detect_from_sra.py GSEXXXX")
        sys.exit(1)

    main(sys.argv[1])