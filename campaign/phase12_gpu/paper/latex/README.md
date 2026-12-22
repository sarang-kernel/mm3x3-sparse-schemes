# The LaTeX paper (release 1.4.1 version)

**The submission version (16 December 2026, two authors) is in `paper/` at the top of the repository.** This folder keeps the version of 15 December 2026 that release 1.4.1 contains, and the tools that generate the bibliography and figures of both.

This folder holds the short paper "Sparse rank-23 schemes for 3×3 matrix multiplication: certificates around a scheme of support 138" (Sarang Vehale, 12 December 2026, revised 15 December 2026, 14 pages), written on the plain `article` class with `natbib` and `plainnat` so that it can be moved to any publisher's template. The campaign report `../PAPER.md` (version 1.4.1) is the full account; the paper cites its sections as "report, Section n".

`main.tex` is the source and `main.pdf` the compiled paper. `refs.bib` is generated, with the reference section of the report, from the verified master list `refs_master.py` by `python gen_refs.py refs_master.py REFS_SECTION.md refs.bib`; each entry of the master list records the record against which it was checked (Crossref, arXiv, Zenodo, publisher page or GitHub). `figures/fig_strata.pdf` and `figures/fig_filter.pdf` are drawn by `python make_figures.py ../../../phase21_cert/results/strata21_20261212T070629Z.json ../../../phase21_cert/results/s38_final2.json figures` (NumPy and Matplotlib). The folder `cite_check/` holds the records of the reference check of 12 December 2026: the arXiv records (`cite_arxiv.json`), the Zenodo records (`cite_doi.json`) and the Crossref search results (`cite_crossref.json`, summarised in `cite_crossref_table.txt`).

To compile, run `pdflatex main`, `bibtex main` and `pdflatex main` twice in this folder. The paper was compiled with pdfTeX and BibTeX of TeX Live 2026 and needs only standard packages (geometry, amsmath, amssymb, amsthm, graphicx, booktabs, array, natbib, microtype, caption, hyperref, url, lmodern).

The folder `review` holds the record of the two rounds of review of 15 December 2026 (`review/REVIEW_latex.md`) and what was changed after each.
