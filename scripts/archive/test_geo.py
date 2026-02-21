import GEOparse

print("Connecting to GEO...")

gse_id = "GSE115404"   # test dataset (public 10x dataset)

gse = GEOparse.get_GEO(geo=gse_id, destdir="../tests")

print("Title:", gse.metadata.get("title"))
print("Number of samples (GSM):", len(gse.gsms))
print("Platform:", list(gse.gpls.keys()))

print("Success ✅")