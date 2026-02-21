import requests
import re
import sys


def get_srr_from_srp(srp_id):
    search_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=sra&term={srp_id}&retmode=json"
    search_resp = requests.get(search_url).json()

    id_list = search_resp["esearchresult"]["idlist"]

    srr_list = []

    for sra_id in id_list:
        fetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={sra_id}&retmode=text"
        fetch_resp = requests.get(fetch_url).text

        matches = re.findall(r"SRR\d{6,9}", fetch_resp)
        srr_list.extend(matches)

    return list(set(srr_list))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python extract_srr_from_srp.py SRPXXXX")
        sys.exit(1)

    srp_id = sys.argv[1]

    srrs = get_srr_from_srp(srp_id)

    if srrs:
        print(f"🎯 Found {len(srrs)} SRR accessions:\n")
        for s in srrs:
            print(s)
    else:
        print("❌ No SRR found")