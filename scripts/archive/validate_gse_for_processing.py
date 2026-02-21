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


def is_10x_srr(srr_id):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={srr_id}&retmode=text"
    text = requests.get(url).text.lower()

    if "10x chromium" in text:
        return True
    if "10x genomics" in text:
        return True

    return False


def main(gse_id):

    print(f"\n🔎 Validating {gse_id}")

    srps = extract_srp_from_geo(gse_id)

    if not srps:
        print("❌ No SRP found → Cannot process")
        return

    srp = srps[0]
    print(f"✅ SRP Found: {srp}")

    srrs = get_srr_from_srp(srp)

    if not srrs:
        print("❌ No SRR found → Cannot process")
        return

    print(f"✅ Found {len(srrs)} SRR runs")

    # Check first SRR for 10x
    if is_10x_srr(srrs[0]):
        print("✅ Confirmed 10x dataset")
        print("\n📥 Ready-to-download commands:\n")
        for srr in srrs:
            print(f"prefetch {srr}")
            print(f"fasterq-dump {srr} --split-files --threads 8\n")
    else:
        print("❌ Not a 10x dataset → Reject")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python validate_gse_for_processing.py GSEXXXX")
        sys.exit(1)

    main(sys.argv[1])