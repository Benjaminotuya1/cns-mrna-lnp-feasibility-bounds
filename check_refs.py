import re, io, json, sys, time
import docx

MS = r"Submission_JPKPD\01_Manuscript_CNS_mRNA_LNP_v3.docx"
d = docx.Document(MS)
paras = [p.text for p in d.paragraphs]
cut = next(i for i, t in enumerate(paras) if t.strip().lower() == "references")
body = "\n".join(paras[:cut])
refs = [t.strip() for t in paras[cut:] if re.match(r"^\d{1,2}\.\s", t.strip())]

order = []
for m in re.finditer(r"\[([0-9,\u2013\-\s]+)\]", body):
    for part in re.split(r",", m.group(1)):
        part = part.strip()
        nums = []
        if re.match(r"^\d+$", part):
            nums = [int(part)]
        elif re.match(r"^\d+\s*[\u2013-]\s*\d+$", part):
            a, b = re.split(r"[\u2013-]", part)
            nums = list(range(int(a), int(b) + 1))
        for n in nums:
            if n not in order:
                order.append(n)
print("appearance order:", order)
print("in citation order?", order == sorted(order))

# DOI existence check
import urllib.request
dois = []
for r in refs:
    m = re.search(r"doi:\s*(10\.[^\s]+)", r)
    dois.append(m.group(1).rstrip(".") if m else None)
print("refs without DOI:", [i + 1 for i, x in enumerate(dois) if not x])

ok, bad = [], []
for i, doi in enumerate(dois, 1):
    if not doi:
        bad.append((i, "no doi"))
        continue
    url = "https://doi.org/api/handles/" + doi
    try:
        with urllib.request.urlopen(url, timeout=20) as fh:
            data = json.loads(fh.read().decode())
        if data.get("responseCode") == 1:
            ok.append(i)
        else:
            bad.append((i, data.get("responseCode")))
    except Exception as e:
        bad.append((i, type(e).__name__))
print("resolved:", len(ok))
print("failed:", bad)
