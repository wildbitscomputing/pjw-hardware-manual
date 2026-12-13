SPHINXBUILD ?= uv run sphinx-build
SPHINXOPTS ?= -W

.PHONY: html pdf clean

html:
	$(SPHINXBUILD) -M html source .build -c . $(SPHINXOPTS)

pdf:
	$(SPHINXBUILD) -M latexpdf source .build -c . $(SPHINXOPTS)

clean:
	$(SPHINXBUILD) -M clean source .build -c .
