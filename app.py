import streamlit as st
from search import build_graph, search

st.title("RDF Product Semantic Search")
st.caption("RDF + RDFS class hierarchy + SPARQL (2023–2025 mobiles and tablets, launch prices in PKR)")
g = st.cache_resource(build_graph)()
query = st.text_input("Search", "samsung phone under 150k")
if query:
    rows, q = search(g, query)
    st.write(f"{len(rows)} result(s)")
    if rows:
        st.dataframe(rows, hide_index=True, height=min(38 + 35 * len(rows), 600))
    with st.expander("Generated SPARQL query"):
        st.code(q, language="sparql")
