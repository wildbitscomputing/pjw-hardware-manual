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

clean:
    make -C manual clean
