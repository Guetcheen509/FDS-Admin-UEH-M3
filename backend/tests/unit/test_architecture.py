"""Contrôle automatique de l'architecture en quatre couches (ADR-002).

Parcourt chaque fichier de app/, lit ses imports avec `ast`, déduit sa couche
de son chemin et fait échouer le test sur toute dépendance dans le mauvais
sens. Lancement : `pytest tests/unit/test_architecture.py`.

Sens autorisé : api -> bll -> dal -> entities ; core est utilisable par tous et
n'importe aucune couche. Voir project-docs/_ARCHITECTURE_EXPLAINED.md partie 1.
"""

import ast
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parents[2] / "app"
LAYERS = ("core", "entities", "dal", "bll", "api")

# Ce qu'une couche n'a jamais le droit d'importer.
FORBIDDEN = {
    "core": ("app.entities", "app.dal", "app.bll", "app.api"),
    "entities": ("app.dal", "app.bll", "app.api", "sqlalchemy", "fastapi", "pydantic"),
    "dal": ("app.bll", "app.api", "fastapi", "pydantic"),
    "bll": ("app.api", "sqlalchemy", "fastapi", "pydantic"),
    "api": ("sqlalchemy", "app.entities"),
}

# Préfixe obligatoire des fichiers de chaque dossier, sauf fichiers d'infrastructure.
PREFIXES = {
    "entities": ("ent_", ()),
    "dal": ("dal_", ("database.py",)),
    "bll": ("bll_", ()),
    "api/v1/dto": ("dto_", ()),
}


def _python_files() -> list[Path]:
    return sorted(p for p in APP_DIR.rglob("*.py"))


def _relative(path: Path) -> str:
    return path.relative_to(APP_DIR).as_posix()


def _layer(path: Path) -> str | None:
    parts = path.relative_to(APP_DIR).parts
    return parts[0] if len(parts) > 1 and parts[0] in LAYERS else None


def _module_name(path: Path) -> str:
    parts = list(path.relative_to(APP_DIR.parent).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _imports(path: Path) -> list[str]:
    """Noms absolus de tous les modules importés, imports relatifs résolus."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    package = _module_name(path).split(".")
    if path.name != "__init__.py":
        package = package[:-1]
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package[: len(package) - node.level + 1] if node.level else []
            module = ".".join(base + ([node.module] if node.module else []))
            names.append(module)
            names.extend(f"{module}.{alias.name}" for alias in node.names)
    return names


def _matches(name: str, forbidden: str) -> bool:
    return name == forbidden or name.startswith(forbidden + ".")


FILES = _python_files()


def test_finds_files_to_check():
    assert any(_relative(p) == "main.py" for p in FILES)


@pytest.mark.parametrize("path", FILES, ids=_relative)
def test_every_file_belongs_to_a_known_layer(path):
    relative = _relative(path)
    assert relative in ("__init__.py", "main.py") or _layer(path) is not None, (
        f"{relative} n'appartient à aucune couche connue {LAYERS}"
    )


@pytest.mark.parametrize("path", FILES, ids=_relative)
def test_imports_follow_layer_direction(path):
    layer = _layer(path)
    if layer is None:
        return
    violations = [
        name
        for name in _imports(path)
        for forbidden in FORBIDDEN[layer]
        if _matches(name, forbidden)
    ]
    assert not violations, f"{_relative(path)} ({layer}) importe {sorted(set(violations))}"


@pytest.mark.parametrize("path", FILES, ids=_relative)
def test_nothing_but_main_and_api_imports_the_api(path):
    if _relative(path) == "main.py" or _layer(path) == "api":
        return
    offenders = [name for name in _imports(path) if _matches(name, "app.api")]
    assert not offenders, f"{_relative(path)} importe la couche api : {offenders}"


@pytest.mark.parametrize("path", FILES, ids=_relative)
def test_files_carry_their_layer_prefix(path):
    folder = path.parent.relative_to(APP_DIR).as_posix()
    if folder not in PREFIXES or path.name == "__init__.py":
        return
    prefix, exceptions = PREFIXES[folder]
    assert path.name.startswith(prefix) or path.name in exceptions, (
        f"{_relative(path)} doit commencer par {prefix!r}"
    )
