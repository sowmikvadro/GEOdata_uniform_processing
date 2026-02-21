import requests
import re
import sys


def extract_srp_from_geo(gse_id):
    url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gse_id}"
    html = requests.get(url).text

    matches = re.findall(r"SRP\d+", html)

    if matches:
        return list(set(matches))
    return []


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python extract_srp.py GSEXXXX")
        sys.exit(1)

    gse_id = sys.argv[1]
    srps = extract_srp_from_geo(gse_id)

    if srps:
        print("🎯 SRP Found:")
        for s in srps:
            print(s)
    else:
        print("❌ No SRP found")