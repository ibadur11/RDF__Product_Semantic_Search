import pandas as pd, re
d = pd.read_csv("mobiles_raw.csv", encoding="latin1")
d = d[d["Launched Year"] >= 2023]
num = lambda s: float(re.search(r"[\d.]+", str(s).replace(",", "")).group()) if re.search(r"\d", str(s)) else None
rows = []
for _, r in d.iterrows():
    name = f'{r["Company Name"]} {r["Model Name"]}'.strip()
    low = name.lower()
    screen = num(r["Screen Size"])
    cat = ("FoldablePhone" if re.search(r"fold|flip|razr", low) else
           "Tablet" if re.search(r"\bpad|\btab\b|ipad", low) or screen >= 8 else "Smartphone")
    st = re.search(r"(\d+)\s*(GB|TB)\b", name, re.I)
    rows.append(dict(name=name, category=cat, brand=r["Company Name"].strip(), price=num(r["Launched Price (Pakistan)"]),
        ram=num(r["RAM"]), storage=int(st[1]) * (1024 if st[2].upper() == "TB" else 1) if st else None,
        battery=num(r["Battery Capacity"]), screen=screen, year=r["Launched Year"]))
out = pd.DataFrame(rows).dropna(subset=["price", "ram", "battery"]).drop_duplicates("name")
out.insert(0, "id", [f"P{i:04}" for i in range(1, len(out) + 1)])
out.to_csv("products.csv", index=False)
print(len(d), "->", len(out), out.category.value_counts().to_dict(), out.year.value_counts().to_dict(), out.brand.nunique())
