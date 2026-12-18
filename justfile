[private]
@default:
    just --list --unsorted

install-deps:
    uv sync

build-html-docs:
    make -C manual html

build-pdf-docs:
    make -C manual pdf

build-docs: build-html-docs build-pdf-docs

build-svg-images:
    for pdf in manual/source/images/*.pdf; do \
        pdftocairo -svg -origpagesizes "$pdf" "${pdf%.pdf}.svg"; \
    done

lint-docs:
    rumdl check manual/source

format-docs:
    rumdl fmt manual/source

clean:
    make -C manual clean
