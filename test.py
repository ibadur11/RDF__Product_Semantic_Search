import pandas as pd
from search import build_graph, search
g = build_graph()
d = pd.read_csv("products.csv")
phone = d.category.isin(["Smartphone", "FoldablePhone"])
# expected counts come from pandas, independently of SPARQL
TESTS = [("products", len(d)), ("phone", phone.sum()), ("mobile device", len(d)),
    ("foldable", (d.category == "FoldablePhone").sum()), ("tablet", (d.category == "Tablet").sum()),
    ("samsung", (d.brand == "Samsung").sum()), ("apple tablet", ((d.brand == "Apple") & (d.category == "Tablet")).sum()),
    ("phone under 100k", (phone & (d.price <= 100000)).sum()), ("mobile above 200k", (phone & (d.price >= 200000)).sum()),
    ("8gb ram", (d.ram == 8).sum()), ("256gb phone", (phone & (d.storage == 256)).sum()),
    ("5000mah", (d.battery >= 5000).sum()), ("2025 phone", (phone & (d.year == 2025)).sum()),
    ("samsung 12gb ram under 300k", ((d.brand == "Samsung") & (d.ram == 12) & (d.price <= 300000)).sum()),
    ("spaceship", 0)]
passed = 0
for q, expected in TESTS:
    n = len(search(g, q)[0]); ok = n == expected; passed += ok
    print("PASS" if ok else "FAIL", q, n, expected)
print(f"{passed}/{len(TESTS)} passed")
