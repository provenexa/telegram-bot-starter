"""Turns a photo of a bill into a draft row.
The AI only COPIES what is printed. Plain code picks the total, adds the tax and checks the sums."""
import base64, io, json, re, urllib.request
from datetime import datetime
from PIL import Image, ImageOps
CATS = ["Stationery", "Food and tea", "Fuel and travel", "Repairs", "Phone and internet", "Other"]
SCHEMA = {"type": "object", "properties": {
    "shop": {"type": "string"}, "date": {"type": "string"},
    "lines": {"type": "array", "maxItems": 25, "items": {"type": "object", "properties": {"label": {"type": "string"}, "amount": {"type": "string"}}, "required": ["label", "amount"]}},
    "what_was_bought": {"type": "string"}, "category": {"type": "string", "enum": CATS}}, "required": ["shop", "date", "lines", "what_was_bought", "category"]}
PROMPT = ("This is a photo of a shop bill. Copy exactly what is printed, do not calculate. shop = seller's name at the top, name only, no address. "
          "date = the bill date as printed. lines = every printed line that has an amount, from top to bottom, including items, sub total, CGST, SGST, total, cash and balance. "
          "label = the words on that line, amount = the number at the end of that line. what_was_bought = the main items in a few words. "
          "category = the kind of spend: servicing or fixing a machine is Repairs; petrol or taxi is Fuel and travel.")

def num(s):
    m = re.findall(r"\d[\d,]*(?:\.\d+)?", s or ""); return float(m[-1].replace(",", "")) if m else None

def day(s):
    s = re.sub(r"[^\w/\-. ]", " ", s or "").strip()
    for part in (s, s.split(" ")[0]):
        for f in ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d/%m/%y", "%d-%m-%y", "%d %b %Y", "%d %B %Y", "%d-%b-%Y", "%d-%b-%y"):
            try: return datetime.strptime(part, f).strftime("%d %b %Y")
            except ValueError: pass
    return ""

WORDS = [("Repairs", r"repair|servic|refill|fix"), ("Fuel and travel", r"petrol|diesel|fuel|taxi|cab|toll"), ("Stationery", r"paper|pen\b|file|ink|print|station"),
         ("Food and tea", r"tea|sugar|milk|coffee|food|lunch|dinner|snack|restaurant|vada|thali|roti"), ("Phone and internet", r"recharge|mobile|internet|broadband")]

def kind(d):
    t = (d["shop"] + " " + d["what_was_bought"] + " " + " ".join(x["label"] for x in d["lines"][:8])).lower()
    return next((c for c, w in WORDS if re.search(w, t)), d["category"])

def pick(d):
    L = [(x["label"].lower(), num(x["amount"])) for x in d["lines"]]; L = [(a, v) for a, v in L if v and v < 1_000_000]  # meter readings and bill numbers are not money
    no = re.compile(r"sub|cash|balance|change|tender|received|round|taxable|qty|rate"); tax = re.compile(r"gst|\bvat\b|\btax\b")
    total = None
    for want in (r"grand|net pay|amount pay|bill amount|total pay", r"total|\bamount\b|\bamt\b|\bsale\b"):
        c = [v for a, v in L if re.search(want, a) and not no.search(a) and not tax.search(a)]
        if c: total = c[-1]; break
    seen, gst = set(), 0
    for a, v in L:
        if tax.search(a) and "total" not in a and "taxable" not in a and a not in seen and (total is None or v < total * .3): seen.add(a); gst += v
    items = []
    for a, v in L:
        if re.search(r"total|gst|\btax|cash|balance|round|net pay|payable|received", a): break
        items.append(v)
    agree = bool(total and items and min(abs(sum(items) + gst - total), abs(sum(items) - total)) <= 1)
    return {"shop": re.split(r"\n|,| survey| shop no", d["shop"], flags=re.I)[0].strip().title()[:40], "date": day(d["date"]), "total": total, "gst": round(gst, 2) or None,
            "what": d["what_was_bought"][:60], "category": kind(d), "agree": agree}

def look(raw, model="gemma3:4b"):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB"); im.thumbnail((1400, 1400)); b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    q = {"model": model, "stream": False, "keep_alive": "30m", "format": SCHEMA, "options": {"temperature": 0, "num_predict": 900, "num_ctx": 4096},
         "messages": [{"role": "user", "content": PROMPT, "images": [base64.b64encode(b.getvalue()).decode()]}]}
    r = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(q).encode(), {"Content-Type": "application/json"})
    d = json.loads(json.load(urllib.request.urlopen(r, timeout=300))["message"]["content"]); return pick(d), d

if __name__ == "__main__":
    import sys, time
    for p in sys.argv[1:]:
        t = time.time()
        try: a, d = look(open(p, "rb").read()); print(p.split("/")[-1][:40], a, round(time.time() - t, 1), "s\n    ", [(x["label"], x["amount"]) for x in d["lines"]], d["date"])
        except Exception as e: print(p[-40:], "FAILED", type(e).__name__, e)
