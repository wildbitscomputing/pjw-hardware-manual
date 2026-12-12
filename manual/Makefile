SPHINXBUILD ?= uv run sphinx-build
SPHINXOPTS ?=

.PHONY: html pdf clean

html:
	$(SPHINXBUILD) -M html . .build $(SPHINXOPTS)

pdf:
	$(SPHINXBUILD) -M latexpdf . .build $(SPHINXOPTS)

clean:
	$(SPHINXBUILD) -M clean . .build
