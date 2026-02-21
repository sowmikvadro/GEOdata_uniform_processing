import GEOparse
import requests
import re
import sys


def extract_srp_from_geo(gse_id):
    url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gse_id}"
    html = requests.get(url).text
    matches = re.findall(r"SRP\d+", html)
    return list(set(matches))


def get_srr_metadata(srr_id):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={srr_id}&retmode=text"
    return requests.get(url).text


def extract_srr_from_srp(srp_id):
    search_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=sra&term={srp_id}&retmode=json"
    search_resp = requests.get(search_url).json()
    id_list = search_resp["esearchresult"]["idlist"]

    srr_list = []

    for sra_id in id_list:
        fetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={sra_id}&retmode=text"
        fetch_resp = requests.get(fetch_url).text
        matches = re.findall(r"SRR\d{6,9}", fetch_resp)
        srr_list.extend(matches)

    return sorted(list(set(srr_list)))


def map_gsm_to_srr(gse_id):
    gse = GEOparse.get_GEO(geo=gse_id, destdir="../tests")

    srps = extract_srp_from_geo(gse_id)
    if not srps:
        print("No SRP found")
        return

    srr_list = extract_srr_from_srp(srps[0])

    mapping = {}

    for srr in srr_list:
        metadata = get_srr_metadata(srr)

        # Extract GSM accession from SRA metadata
        gsm_match = re.search(r"GSM\d+", metadata)
        if gsm_match:
            gsm_id = gsm_match.group()
            mapping.setdefault(gsm_id, []).append(srr)

    return mapping


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python gsm_srr_mapping.py GSEXXXX")
        sys.exit(1)

    gse_id = sys.argv[1]
    mapping = map_gsm_to_srr(gse_id)

    print("\n📊 GSM ↔ SRR Mapping:\n")
    for gsm, srrs in mapping.items():
        print(gsm, "→", ", ".join(srrs))