import GEOparse
import sys


def detect_10x(gse):
    """
    More robust 10x detection
    """

    keywords = ["10x", "chromium", "single cell 3", "single-cell 3", "10x genomics"]

    # 1️⃣ Check SERIES metadata
    series_text = " ".join(gse.metadata.get("title", []) +
                           gse.metadata.get("summary", []) +
                           gse.metadata.get("overall_design", [])).lower()

    for kw in keywords:
        if kw in series_text:
            return True

    # 2️⃣ Check PLATFORM title
    for gpl_name, gpl in gse.gpls.items():
        platform_text = " ".join(gpl.metadata.get("title", []) +
                                 gpl.metadata.get("technology", [])).lower()

        for kw in keywords:
            if kw in platform_text:
                return True

    # 3️⃣ Check each GSM metadata
    for gsm_name, gsm in gse.gsms.items():
        text_fields = []

        for key in ["title", "source_name_ch1", "characteristics_ch1", "description"]:
            if key in gsm.metadata:
                text_fields.extend(gsm.metadata[key])

        combined_text = " ".join(text_fields).lower()

        for kw in keywords:
            if kw in combined_text:
                return True

    return False


def main(gse_id):
    print(f"Loading {gse_id} ...")
    gse = GEOparse.get_GEO(geo=gse_id, destdir="../tests")

    is_10x = detect_10x(gse)

    if is_10x:
        print("✅ 10x technology detected")
    else:
        print("❌ 10x technology NOT detected")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python detect_technology.py GSEXXXX")
        sys.exit(1)

    main(sys.argv[1])