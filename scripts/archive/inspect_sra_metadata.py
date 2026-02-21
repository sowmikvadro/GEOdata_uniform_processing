import requests
import sys

def inspect_sra(srr_id):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={srr_id}&retmode=text"
    text = requests.get(url).text

    print("\n===== SRA METADATA (FIRST PART) =====\n")
    print(text[:3000])   # first 3000 characters


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python inspect_sra_metadata.py SRRXXXX")
        sys.exit(1)

    inspect_sra(sys.argv[1])