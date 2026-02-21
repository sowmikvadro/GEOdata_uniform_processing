import requests
import sys


def is_10x_srr(srr_id):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={srr_id}&retmode=text"
    text = requests.get(url).text.lower()

    if "10x chromium" in text:
        return True

    if "10x genomics" in text:
        return True

    return False


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python detect_10x_from_sra.py SRRXXXX")
        sys.exit(1)

    srr = sys.argv[1]

    if is_10x_srr(srr):
        print("✅ Confirmed 10x dataset")
    else:
        print("❌ Not confirmed as 10x")