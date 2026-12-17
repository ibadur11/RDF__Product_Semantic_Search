import csv, re
from rdflib import Graph, Namespace, Literal, RDF, RDFS
from rdflib.namespace import SKOS

EX = Namespace("http://example.org/shop/")
# class: (parent, synonyms)
CLASSES = {
 "MobileDevice": ("Product", ["mobile device","device"]),
 "Smartphone": ("MobileDevice", ["smartphone","phone","mobile"]),
 "FoldablePhone": ("Smartphone", ["foldable phone","foldable","folding phone","flip phone"]),
 "Tablet": ("MobileDevice", ["tablet","tab","pad"]),
}
STOP = set("a an the show me find i want need for with in of and or all cheap cheapest best products product items item price rs pkr from launched".split())

def build_graph(path="products.csv"):
    g = Graph()
    g.bind("ex", EX); g.bind("skos", SKOS)
    for c, (parent, syns) in CLASSES.items():
        g.add((EX[c], RDF.type, RDFS.Class))
        g.add((EX[c], RDFS.subClassOf, EX[parent]))
        for s in syns:
            g.add((EX[c], SKOS.altLabel, Literal(s)))
    with open(path) as f:
        for r in csv.DictReader(f):
            p = EX[r["id"]]
            g.add((p, RDF.type, EX[r["category"]]))
            g.add((p, RDFS.label, Literal(r["name"])))
            g.add((p, EX.brand, Literal(r["brand"])))
            g.add((p, EX.price, Literal(int(float(r["price"])))))
            for key in ("ram", "battery", "year", "storage"):
                if r[key]:
                    g.add((p, EX[key], Literal(int(float(r[key])))))
    return g

def parse(g, query):
    q = " " + query.lower().replace(",", "") + " "
    found = {"class": "Product", "brand": None, "min": None, "max": None,
             "ram": None, "storage": None, "battery": None, "year": None}
    def take(pattern):
        nonlocal q
        m = re.search(pattern, q)
        if m:
            q = q[:m.start()] + " " + q[m.end():]
        return m
    if m := take(r"(\d+)\s*gb\s*ram"):
        found["ram"] = int(m[1])
    if m := take(r"\b(64|128|256|512)\s*gb\b"):
        found["storage"] = int(m[1])
    if m := take(r"(\d{4})\s*mah\+?"):
        found["battery"] = int(m[1])
    if m := take(r"\b(202[4-6])\b"):
        found["year"] = int(m[1])
    for key, words in (("max", "under|below|less than"), ("min", "over|above|more than")):
        if m := take(rf"(?:{words})\s*(?:rs\.?|pkr)?\s*(\d+)\s*(k)?\b"):
            found[key] = int(m[1]) * (1000 if m[2] else 1)
    labels = [(str(label), str(cls)[len(EX):]) for cls, label in g.subject_objects(SKOS.altLabel)]
    for label, cls in sorted(labels, key=lambda x: -len(x[0])):
        if take(rf"\b{label}(?:es|s)?\b"):
            found["class"] = cls
            break
    for key in ("brand",):
        for value in sorted({str(v) for v in g.objects(None, EX[key])}):
            if take(rf"\b{value.lower()}\b"):
                found[key] = value
    found["words"] = [w for w in re.findall(r"[a-z0-9]+", q) if w not in STOP]
    return found

def sparql(f):
    where = [f"?p a ?c . ?c rdfs:subClassOf* ex:{f['class']} .",
             "?p rdfs:label ?name ; ex:brand ?brand ; ex:price ?price ; ex:ram ?ram ; ex:battery ?battery ; ex:year ?year .",
             "OPTIONAL { ?p ex:storage ?storage }"]
    if f["brand"]:
        where.append(f'FILTER(?brand = "{f["brand"]}")')
    for key, var, op in (("max", "price", "<="), ("min", "price", ">="), ("ram", "ram", "="),
                         ("storage", "storage", "="), ("battery", "battery", ">="), ("year", "year", "=")):
        if f[key] is not None:
            where.append(f"FILTER(?{var} {op} {f[key]})")
    for w in f["words"]:  # letters and digits only, so safe to insert
        where.append(f'FILTER(CONTAINS(LCASE(?name), "{w}"))')
    return ("SELECT ?name ?c ?brand ?price ?ram ?storage ?battery ?year WHERE {\n  " +
            "\n  ".join(where) + "\n} ORDER BY ?price")

def search(g, query):
    q = sparql(parse(g, query))
    rows = [{"name": str(r.name), "category": str(r.c)[len(EX):], "brand": str(r.brand),
             "price": int(r.price), "ram": int(r.ram), "storage": int(r.storage) if r.storage else None,
             "battery": int(r.battery), "year": int(r.year)}
            for r in g.query(q, initNs={"ex": EX, "rdfs": RDFS})]
    return rows, q

if __name__ == "__main__":
    g = build_graph()
    g.serialize("products.ttl", format="turtle")
    while text := input("Search (Enter to quit): ").strip():
        for row in search(g, text)[0]:
            print(row)
