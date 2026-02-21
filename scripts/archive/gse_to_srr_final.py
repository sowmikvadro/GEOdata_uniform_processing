import requests
import re
import sys


def extract_srp_from_geo(gse_id):
    url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gse_id}"
    html = requests.get(url).text
    matches = re.findall(r"SRP\d+", html)
    return list(set(matches))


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

    return sorted(list(set(srr_list)))


def main(gse_id):

    print(f"\n🔎 Processing {gse_id}")

    srps = extract_srp_from_geo(gse_id)

    if not srps:
        print("❌ No SRP found")
        return

    print("✅ SRP Found:", srps[0])

    srrs = get_srr_from_srp(srps[0])

    if not srrs:
        print("❌ No SRR found")
        return

    print(f"\n🎯 Found {len(srrs)} SRR accessions:\n")
    for srr in srrs:
        print(srr)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python gse_to_srr_final.py GSEXXXX")
        sys.exit(1)

    main(sys.argv[1])