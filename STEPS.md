# RDF Product Semantic Search: full roadmap

## Handoff prompt (paste into another tool with these files)
"Continue my KRR final project, RDF Product Semantic Search (Python, rdflib, SPARQL, Streamlit).
Follow STEPS.md. Check which steps are finished and do the next one. Do not invent results."

## Steps
1. Setup: `pip install -r requirements.txt`
2. Dataset: `python prepare_data.py` turns mobiles_raw.csv (930 records) into products.csv (483 records, 2023–2025).
3. Ontology (TBox): class hierarchy with rdfs:subClassOf, e.g. FoldablePhone < Smartphone < MobileDevice < Product.
4. Instances (ABox): each CSV row becomes RDF triples (name, brand, price, RAM, storage, battery, year). Saved as products.ttl.
5. Synonyms: skos:altLabel ("mobile" = smartphone).
6. Search: parse the query (category, brand, price, RAM, storage, battery, year, keywords), build SPARQL, run it.
7. Reasoning: `rdfs:subClassOf*` makes a search for "phone" also find foldable phones.
8. Interface: `streamlit run app.py`
9. Testing: `python test.py`; screenshot the results and the app.
10. Report (25-30 pages): Title, Introduction, Problem Statement, Objectives, Literature Review (RDF, RDFS, SPARQL, SKOS, semantic vs keyword search), Methodology, System Design and Implementation, Results and Discussion, Conclusion and Future Work, References.
11. Slides (about 10): title, problem, objectives, KRR concepts, architecture, ontology, SPARQL example, demo, results, conclusion.
12. Viva: be able to explain triple, TBox/ABox, subclass inference, SPARQL, SKOS, limitations.

## Limitations to state
Rule-based query parsing (no typo handling or machine learning), only 12 records from 2025 and none from 2026, with 2023 included to cover budget models, third-party data copy, no user ratings, small ontology.
The subclass reasoning is done by a SPARQL property path, not by an OWL reasoner.
