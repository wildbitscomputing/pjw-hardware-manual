SPHINXBUILD ?= uv run sphinx-build
SPHINXOPTS ?= -W
# LibreOffice CLI
LIBREOFFICE ?= $(or $(shell command -v soffice),/Applications/LibreOffice.app/Contents/MacOS/soffice)

# each .odg in source/images with a PDF next to it
FIGURES := $(foreach odg,$(filter %.odg,$(wildcard source/images/*.odg)),\
	$(if $(wildcard $(odg:.odg=.pdf)),$(odg:.odg=)))

# for reproducibility, run LibreOffice with a separate profile
LIBREOFFICE_OPTS = -env:UserInstallation=file://$(abspath .build/libreoffice) --headless

# headless LibreOffice finds fonts through `fontconfig`
export FONTCONFIG_FILE := $(abspath fonts/fonts.conf)

.PHONY: html pdf figures clean

# LibreOffice allows only one active process per profile
.NOTPARALLEL:

html: figures
	$(SPHINXBUILD) -M html source .build -c . $(SPHINXOPTS)

pdf: figures
	$(SPHINXBUILD) -M latexpdf source .build -c . $(SPHINXOPTS)

figures: $(addsuffix .pdf,$(FIGURES)) $(addsuffix .svg,$(FIGURES))

source/images/%.pdf: source/images/%.odg
	$(LIBREOFFICE) $(LIBREOFFICE_OPTS) --convert-to pdf --outdir $(@D) $<

source/images/%.svg: source/images/%.odg
	$(LIBREOFFICE) $(LIBREOFFICE_OPTS) --convert-to svg --outdir $(@D) $<

clean:
	$(SPHINXBUILD) -M clean source .build -c .
