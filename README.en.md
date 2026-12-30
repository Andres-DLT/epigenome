# EpiGenome

[Open the live site](https://andres-dlt.github.io/epigenome/) · [Documentación en español](README.md) · [Portfolio](https://andres-dlt.github.io/?lang=en)

Explore the references behind a literature review and trace a search result to its source.

## Try it

Search for SFRP1 or TMEFF2. Follow a PMID to PubMed and compare the paper title with the record in the catalog. Inspect the study context before interpreting a match.

## How it works

The searchable catalog keeps bibliographic identifiers alongside the records. Checking that identifiers are distinct helps prevent duplicate references from inflating the count. A title mention alone cannot establish a clinical association.

## Verify locally

Run `python fase16.py` from the repository root to check 10,000 distinct numeric PMIDs and title counts. For the search interface, run `node --test "pruebas/*.test.mjs"` with Node 22.

## Read the source

- [`metodo.md`](metodo.md)
- [`catalogo.csv`](catalogo.csv)
- [`busqueda.js`](busqueda.js)
- [`fase16.py`](fase16.py)
