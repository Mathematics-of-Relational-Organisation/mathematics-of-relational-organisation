# Mathematics of Relational Organisation

**Serdar Yaman** · [ORCID 0009-0005-8060-5126](https://orcid.org/0009-0005-8060-5126) · Review edition · Version 1.0.0 · December 2026

**[Read the PDF](mathematics-of-relational-organisation.pdf)** · [Read online](mathematics-of-relational-organisation.md) · [Explore the eight volumes](#source-books) · [Reading guide](data/reading-guide.csv) · [Lean proofs](#lean-proofs)

What must a record preserve to predict what happens after an intervention?

Two preparations give identical probabilities for every accessible test throughout an uninterrupted exchange. Apply the same operation to both and wait a quarter of a cycle. The chance of reading zero is now **three in four** for one preparation and **one in four** for the other.

*Mathematics of Relational Organisation* is the starting point for the study. [Part One](mathematics-of-relational-organisation.md#ch1) follows this experiment to a criterion for prediction. [Part Two](mathematics-of-relational-organisation.md#ch7) is an independent guide to the eight volumes and their connections.

## Cite this work

| Record | Citation |
|---|---|
| Manuscript | Serdar Yaman (2026). *Mathematics of Relational Organisation*. Version 1.0.0. Zenodo. [10.5281/zenodo.25259702](https://doi.org/10.5281/zenodo.25259702) |
| Python companion | Serdar Yaman (2026). *Mathematics of Relational Organisation — Companion Software*. Version 1.0.0. Zenodo. [10.5281/zenodo.25259704](https://doi.org/10.5281/zenodo.25259704) |
| Lean formalisation | Serdar Yaman (2026). *The Mathematics of Relational Organisation — Lean 4 Formalisation*. Version 1.0.0. Zenodo. [10.5281/zenodo.25309815](https://doi.org/10.5281/zenodo.25309815) |

The [GitHub repository](https://github.com/Mathematics-of-Relational-Organisation/mathematics-of-relational-organisation) contains the manuscript and its numerical companion. The [citation file](CITATION.cff) identifies the paper as the preferred citation for the mathematics. Cite the [unified Lean library](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation) with the declaration name for a formal result.

## Reading routes

| Interest | Pages | What to look for |
|---|---|---|
| First encounter | 2–7 | The main findings in plain language, the source map and the experiment |
| Part One · What a Record Leaves Open | 6–54 | From a return and a recording device to a complete predictive record for a controlled exchange |
| The core argument | 31–47 | Two associated shell states, recovery with fixed and adaptive tests, replacement and a repeat test |
| A checkable prediction | 52–54 | Three settings predict a fourth. The error calculation shows when the forecasts stay apart. |
| Part Two · A Guide to the Framework | 55–79 | Vocabulary, six connections, individual routes into the eight books and a comparison of two receivers |
| [Verification](mathematics-of-relational-organisation.md#audit) and [acknowledgements](mathematics-of-relational-organisation.md#credits) | 80–81 | Linked Lean statements, the scope of the checks and authorship |
| [Research method](mathematics-of-relational-organisation.md#method) | 82 | How observations lead to questions about what a receiver can register and how a record forms |
| References | 83–84 | The eight source books and related work on interventions and phase retrieval |

The two parts can be read independently. Each chapter and section has a PDF bookmark. The contents, book map, source result names and references have internal links. The [reading guide](data/reading-guide.csv) includes the printed source pages. [sources.json](data/sources.json) identifies the exact paper and software records for the eight books.

<a id="source-books"></a>

## Volumes I–VIII

Each chapter link opens the relevant discussion in this paper. Follow a volume title for its sources and proofs, or the Zenodo link for its archived paper.

| Volume | Repository | Question | Guide chapter | Zenodo edition |
|:---|:---|:---|:---|:---|
| I | [What Present Relations Determine](https://github.com/Mathematics-of-Relational-Organisation/what-present-relations-determine) | How much history can a present relation reveal? | [Ch. 8](mathematics-of-relational-organisation.md#ch8) | [1.0.0](https://doi.org/10.5281/zenodo.25184162) |
| II | [Distinctions in Relation](https://github.com/Mathematics-of-Relational-Organisation/distinctions-in-relation) | How does the choice of reference affect the cost of a distinction? | [Ch. 9](mathematics-of-relational-organisation.md#ch9) | [1.0.0](https://doi.org/10.5281/zenodo.25186545) |
| III | [Native Dynamics and Reachability](https://github.com/Mathematics-of-Relational-Organisation/native-dynamics-and-reachability) | Which states can a permitted operation reach? | [Ch. 10](mathematics-of-relational-organisation.md#ch10) | [1.0.0](https://doi.org/10.5281/zenodo.25219003) |
| IV | [Records and Prediction](https://github.com/Mathematics-of-Relational-Organisation/records-and-prediction) | What can a receiver predict from the readings it retains? | [Ch. 11](mathematics-of-relational-organisation.md#ch11) | [1.0.0](https://doi.org/10.5281/zenodo.25220276) |
| V | [Persistence, Formation and Release](https://github.com/Mathematics-of-Relational-Organisation/persistence-formation-and-release) | What can persist as the parts of a system change? | [Ch. 12](mathematics-of-relational-organisation.md#ch12) | [1.0.1](https://doi.org/10.5281/zenodo.25312602) |
| VI | [Clocks and the Transfer of Records](https://github.com/Mathematics-of-Relational-Organisation/clocks-and-the-transfer-of-records) | How soon can a complete record reach a receiver? | [Ch. 13](mathematics-of-relational-organisation.md#ch13) | [1.0.1](https://doi.org/10.5281/zenodo.25312606) |
| VII | [The Organisation of Matter](https://github.com/Mathematics-of-Relational-Organisation/the-organisation-of-matter) | What makes a group of constituents identifiable? | [Ch. 14](mathematics-of-relational-organisation.md#ch14) | [1.0.0](https://doi.org/10.5281/zenodo.25242311) |
| VIII | [Composite Exchange and Force Readings](https://github.com/Mathematics-of-Relational-Organisation/composite-exchange-and-force-readings) | When can a measured response be read as a force? | [Ch. 15](mathematics-of-relational-organisation.md#ch15) | [1.0.0](https://doi.org/10.5281/zenodo.25243817) |

## Mathematical scope

Chapter 5 fixes the exchange, permits deterministic operations on the joint shells and recomputes the native mean on the unread state. Interior access, changed matching and postselection lie outside that statement. The optimal setting counts assume a known shell state and exact probabilities for the specified probes. After an independent start, the repeat test compares the complete shell states to decide whether replacement at the tested break preserves all later predictions. The final forecast includes a deterministic probability error bound.

Chapter 16 compares two instruments with the same interior preparation, matching and unit of extent. Each experiment starts with a blank shell, a marked shell and the interior pair prepared independently of one another. The chapter shows how a correlation can change the inferred overlap even when the separate preparations look identical.

<a id="lean-proofs"></a>

## Lean proofs for the eight books and this paper

[The unified Lean library](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation) has its own version history. This edition uses [version 1.0.0](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/tree/v1.0.0). Its [index](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/claims.tsv) connects 417 numbered entries in the books and seven passages here to 7,798 distinct declarations. Some selections give an intermediate argument, an example or a definition. The [scope notes](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/SCOPE.md) explain what the results establish.

Each link below opens one theorem. The [proof map](data/formalisation.json) records the assumptions for each selection. For all declarations supporting a result, use the index key in the first column.

| Key | Passage | Starting theorem in the namespace `Organisation` |
|---|---|---|
| `5.opening` | The same turn in both trials | [`Opening.puzzle`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/OpeningExperiment.lean#L65) |
| `5.1` | Equality of all future shell readings | [`ChannelClassification.classify`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelClassification.lean#L14) |
| `5.2` | Optimal numbers of settings | [`ChannelChoices.fixed_lower`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelChoices.lean#L39) |
| `5.3` | Exact replacement | [`ChannelClassification.criterion`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelClassification.lean#L45) |
| `5.sensitivity` | How visible is a small error? | [`ChannelSensitivity.bounded`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelSensitivity.lean#L32) |
| `5.4` | The repeat test | [`ChannelClassification.repeat_test`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelClassification.lean#L73) |
| `6.forecast` | Three readings for a fourth | [`ChannelForecast.forecast`](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelForecast.lean#L21) |

For example, Theorem 4 requires an independent start and compares complete shell states. The [correlated example](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/RelationalOrganisation/Guide/Proofs/ChannelCorrelated.lean) shows why this matters. A correlated preparation can pass every repeat and still be distinguished by a different probe.

The [verification report](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/REVIEW.md) records a fresh kernel replay covering 2,165 modules and 37,598 logical declarations. The Python programs in this repository test the numerical examples separately.

## Contents of the source package

| Location | Contents |
|---|---|
| [manuscript](manuscript/) | Editable opening and sixteen chapters. The files are ordered for assembly. |
| [tools](tools/) | Typography, main findings and end matter, figure generation, references, checking and packaging |
| [examples](examples/) | Full-state calculations and independent checks of the worked examples |
| [figures](figures/) | PDF vector figures and matching PNG files for Markdown |
| [data](data/) | Plot data, example tables, result locations, source fingerprints and verification summaries |

The [occupation table](data/occupations.csv) lists each of the 256 configurations, its three totals and its component under each menu. Component names are representative configurations. A dash denotes the empty configuration. The [forecast table](data/forecast.csv) gives the four controls on each prepared input. The [accuracy table](data/accuracy.csv) gives interval bounds around the unrounded calculations and the uniform error estimate. All numerical data are calculated examples.

## Reproducing the work

The [software archive](https://doi.org/10.5281/zenodo.25259704) includes the code, data and manuscript. Page 80 links the formal statements. Page 81 gives the paper and Python companion identifiers. Page 84 cites the Lean release.

Use Python 3.10 or newer. A local Python environment with the packages in [requirements.txt](requirements.txt), Poppler tools and pdfLaTeX with Latin Modern supplies the build. The checked PDF and numerical data are included. An ordinary reader can open them directly.

```sh
python3 -m pip install -r requirements.txt
make verify
make check
```

`make verify` compares the original files with [SHA256SUMS](SHA256SUMS). Run it before rebuilding, as local typesetting tools can change the PDF bytes.

The checks include direct sixteen-dimensional evolution, reconstruction at four ranks, forty seeded trials, the two conversion graphs, probability inversion, source references and PDF destinations. The numerical scripts can also run separately.

```sh
python3 examples/continuation.py
python3 examples/records.py
```

To regenerate the plots, numerical exports, manuscript and editable archive, run the following commands from this directory.

```sh
make figures
make book
make check
make archive
```

The archive is created under `deliverables/` with an internal SHA-256 manifest. The editable Markdown fragments use result markers such as `@VIII/1.3` that the builder resolves against [locators.csv](data/locators.csv). The generated Markdown and PDF share these inputs. Keep the figure directory alongside the combined Markdown. The build checks the page starts and reports layout problems. If the length or structure is intentionally changed, update the expected page ranges in [check.py](tools/check.py) and this guide.

## Checking the unified library

Run `make check` with this archive alone. It checks the printed totals and theorem links against the included proof map. To compare that map with the actual Lean release, extract the [library ZIP](https://doi.org/10.5281/zenodo.25309815) beside this directory, or check out the exact revision in a fresh directory.

```sh
git clone https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation.git ../relational-organisation-lean-formalisation
git -C ../relational-organisation-lean-formalisation checkout --detach v1.0.0
make library-check
python3 -B ../relational-organisation-lean-formalisation/tools/review.py --entry "Mathematics of Relational Organisation" 5.4
```

Skip the two Git commands if using the ZIP. The comparison checks the SHA-256 digest of the library manifest, each file listed in it, the 417 source entries, the seven theorem locations and the selected names. To use another directory, pass `LIBRARY=/path/to/library` to Make.

For a full kernel replay, install [Elan](https://github.com/leanprover/elan) and Git. Follow the [Lean environment guide](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/ENVIRONMENT.md). From this directory run

```sh
make -C ../relational-organisation-lean-formalisation deps
make replay JOBS=2
```

## Reproducing the eight-book check

The [reports](data/audit.json) and [joint replay](data/joint-replay.json) cover 350 modules and 13,951 logical declarations from the eight book companions. The separate Lean library also covers Chapters 5 and 6 of this paper.

1. Unpack the eight software archives listed in [sources.json](data/sources.json) beside this folder. Use version 1.0.1 for V and VI and 1.0.0 for the other six. Keep the directory names. If the archives are elsewhere, set `BOOKS_DIR` to their common parent. Run `make refresh-check` here to compare the Markdown and PDF hashes, result lists, printed locations, Lean source files, build settings and verification reports. This comparison requires no Lean installation.
2. To repeat the kernel check, build the Lean libraries in book order with the pinned Lean toolchain and Mathlib dependencies. Run `make source-replay` here. It uses the checker shipped with Book VIII and the Mathlib environment of Book II. It passes each distinct module to the kernel once and compares the output with [joint-replay.json](data/joint-replay.json).

The corrections in V and VI preserve the Lean sources, build settings and proof reports. For a separate reproduction of the original releases of VII and VIII, follow their dependency manifests in a separate directory. They specify V at version 1.0.0.

To regenerate the recorded replay and the source indexes after a change of edition, run `python3 tools/sources.py --record-replay` with the libraries built. Running [sources.py](tools/sources.py) without arguments refreshes the indexes against the existing replay.

## Credits and rights

The [licence guide](LICENSING.md) explains personal reading rights for the text and figures and Apache 2.0 coverage for the original Python code. The separate [Lean library](https://github.com/Mathematics-of-Relational-Organisation/relational-organisation-lean-formalisation/blob/v1.0.0/LICENSE) uses Apache 2.0 for its entire distribution, including documentation, data and build files.

Page 81 acknowledges the late Professor Grygoriy M. Zholtkevych and gives a separate statement on authorship, AI assistance and responsibility.
