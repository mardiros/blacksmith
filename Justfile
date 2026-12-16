package := 'blacksmith'
default_test_suite := 'tests/unittests'

install:
    uv sync --group doc --frozen

update:
    uv sync --group dev

upgrade:
    uv sync --group dev --upgrade

doc:
    uv sync --group dev --group doc
    cd docs && uv run make html
    xdg-open docs/build/html/index.html

cleandoc:
    cd docs && uv run make clean

gensync:  && fmt
    uv run python scripts/gen_unasync.py

lint:
    uv run ruff check .

test: gensync lint typecheck unittest functest

unittest test_suite=default_test_suite:
    uv run pytest -sxv {{test_suite}}

lf:
    uv run pytest -sxvvv --lf

cov test_suite=default_test_suite:
    rm -f .coverage
    rm -rf htmlcov
    uv run pytest --cov-report=html --cov={{package}} {{test_suite}}
    xdg-open htmlcov/index.html

functest:
    uv run pytest -sxv tests/functionals

typecheck:
    uv run ty check src/ tests/

fmt:
    uv run ruff check --fix .
    uv run ruff format src tests
    uv run ty check --fix src tests

release major_minor_patch: test && changelog
    uv version --bump {{major_minor_patch}}

changelog:
    uv run python scripts/write_changelog.py
    cat CHANGELOG.rst >> CHANGELOG.rst.new
    rm CHANGELOG.rst
    mv CHANGELOG.rst.new CHANGELOG.rst
    $EDITOR CHANGELOG.rst

publish:
    git commit -am "Release $(uv version --short --color=never)"
    git tag "v$(uv version --short --color=never)"
    git push
    git push origin "v$(uv version --short --color=never)"
