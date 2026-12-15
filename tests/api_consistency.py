import requests

BASE = "http://127.0.0.1:5000/api_v2/germline"

for set_id, ver in [("9606.IGH_VDJ", "9"), ("9606.IGKappa_VJ", "4")]:
    data = requests.get(f"{BASE}/set/{set_id}/{ver}", timeout=30).json()
    json_v = {
        a["label"]
        for a in data["GermlineSet"][0]["allele_descriptions"]
        if a["sequence_type"] == "V"
    }

    fasta_v = set()
    for line in requests.get(f"{BASE}/set/{set_id}/{ver}/gapped_ex", timeout=30).text.splitlines():
        if line.startswith(">"):
            label = line[1:].split()[0]
            if label[3] == "V":  # keep IGHV / IGKV / IGLV only
                fasta_v.add(label)

    missing = sorted(fasta_v - json_v)
    print(f"{set_id} v{ver}: {len(missing)} missing from allele_descriptions: {missing}")
