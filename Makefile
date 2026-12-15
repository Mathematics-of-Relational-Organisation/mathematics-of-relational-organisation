PYTHON ?= python3
export PYTHONDONTWRITEBYTECODE = 1
LIBRARY ?= ../relational-organisation-lean-formalisation
BOOKS_DIR ?= ..
JOBS ?= 2

.PHONY: book figures examples verify check library-check replay refresh-check source-replay archive
book:
	$(PYTHON) tools/build.py
figures:
	$(PYTHON) tools/figures.py
	$(PYTHON) examples/records.py --export
examples:
	$(PYTHON) examples/continuation.py
	$(PYTHON) examples/records.py
verify:
	$(PYTHON) tools/package.py --verify
check: examples
	$(PYTHON) tools/check.py
library-check:
	$(PYTHON) tools/formalisation.py "$(LIBRARY)"
replay: library-check
	$(MAKE) -C "$(LIBRARY)" check JOBS=$(JOBS) PYTHON="$(shell $(PYTHON) -c 'import sys; print(sys.executable)')"
refresh-check:
	$(PYTHON) tools/sources.py --check --books-dir "$(BOOKS_DIR)"
source-replay:
	$(PYTHON) tools/sources.py --replay --books-dir "$(BOOKS_DIR)"
archive: book
	$(MAKE) check
	$(PYTHON) tools/package.py
