#!/usr/bin/env python3
"""Regenerate Pydantic models from the live OData $metadata document.

Usage::

    uv run python scripts/generate_models.py
    uv run python scripts/generate_models.py --metadata-url \\
        https://gegevensmagazijn.tweedekamer.nl/OData/v5/\\$metadata

This overwrites modules under ``src/tweedekamer/models/`` (except hand-tuned
helpers if you add them later). Review the diff before committing.

The default metadata URL is the v5 service. The v4/2.0 URL remains valid
until the Tweede Kamer withdraws it; pass it with ``--metadata-url`` if you
need to regenerate the older schema.
"""

from __future__ import annotations

import argparse
import re
import urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET

DEFAULT_METADATA_URL = "https://gegevensmagazijn.tweedekamer.nl/OData/v5/$metadata"
NS = {
    "edmx": "http://docs.oasis-open.org/odata/ns/edmx",
    "edm": "http://docs.oasis-open.org/odata/ns/edm",
}
TYPE_MAP = {
    "Edm.Guid": "UUID",
    "Edm.String": "str",
    "Edm.Int32": "int",
    "Edm.Int64": "int",
    "Edm.Boolean": "bool",
    "Edm.Date": "date",
    "Edm.DateTimeOffset": "datetime",
    "Edm.Double": "float",
    "Edm.Decimal": "float",
    "Edm.Binary": "bytes",
}
DOMAIN = {
    "persoon": [
        "Persoon",
        "PersoonContactinformatie",
        "PersoonGeschenk",
        "PersoonLoopbaan",
        "PersoonNevenfunctie",
        "PersoonNevenfunctieInkomsten",
        "PersoonOnderwijs",
        "PersoonReis",
    ],
    "commissie": [
        "Commissie",
        "CommissieContactinformatie",
        "CommissieZetel",
        "CommissieZetelVastPersoon",
        "CommissieZetelVastVacature",
        "CommissieZetelVervangerPersoon",
        "CommissieZetelVervangerVacature",
    ],
    "fractie": [
        "Fractie",
        "FractieZetel",
        "FractieZetelPersoon",
        "FractieZetelVacature",
    ],
    "activiteit": [
        "Activiteit",
        "ActiviteitActor",
        "Agendapunt",
        "Besluit",
        "Stemming",
        "Vergadering",
        "Verslag",
        "Zaal",
        "Reservering",
    ],
    "zaak": ["Zaak", "ZaakActor", "Toezegging", "ToegezegdAan"],
    "document": [
        "Document",
        "DocumentActor",
        "DocumentVersie",
        "DocumentPublicatie",
        "DocumentPublicatieMetadata",
        "Kamerstukdossier",
    ],
}

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "src" / "tweedekamer" / "models"


def to_snake(name: str) -> str:
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def py_type(edm: str) -> str:
    return TYPE_MAP.get(edm, "Any")


def resolve_type(name: str, entities: dict[str, dict]) -> str:
    """Return the metadata EntityType name, matching case-insensitively.

    v5 renamed ``PersoonContactinformatie`` to ``PersoonContactInformatie``
    while keeping the EntitySet spelling. DOMAIN lists use EntitySet names.
    """
    if name in entities:
        return name
    matches = [key for key in entities if key.lower() == name.lower()]
    if len(matches) == 1:
        return matches[0]
    known = ", ".join(sorted(entities))
    raise KeyError(f"Entity type {name!r} not found in $metadata. Known: {known}")


def fetch_entities(metadata_url: str) -> dict[str, dict]:
    req = urllib.request.Request(metadata_url, headers={"User-Agent": "tweedekamer-modelgen/0.1"})
    xml = urllib.request.urlopen(req, timeout=60).read()
    root = ET.fromstring(xml)
    schema = root.find(".//edm:Schema", NS)
    if schema is None:
        raise RuntimeError(f"No EDM schema in metadata from {metadata_url}")
    entities: dict[str, dict] = {}
    for et in schema.findall("edm:EntityType", NS):
        name = et.get("Name")
        props = [
            {
                "name": p.get("Name"),
                "type": p.get("Type"),
                "nullable": p.get("Nullable") != "false",
            }
            for p in et.findall("edm:Property", NS)
        ]
        navs = [
            {"name": n.get("Name"), "type": n.get("Type")}
            for n in et.findall("edm:NavigationProperty", NS)
        ]
        entities[name] = {"props": props, "navs": navs}
    return entities


def _is_required(prop: dict) -> bool:
    # Metadata Nullable=false describes values when the property is present,
    # not whether it appears in a $select projection. Only the entity key is
    # required so partial responses still validate.
    # v3 metadata uses camelCase ``id``; treat it as the key even if optional.
    return (prop["name"] or "").lower() == "id"


def gen_class(name: str, entities: dict[str, dict], alias_for: str | None = None) -> str:
    info = entities[name]
    lines = [f"class {name}(EntityBase):", f'    """OData entity type ``{name}``."""', ""]
    for p in info["props"]:
        pname = p["name"]
        attr = to_snake(pname)
        typ = py_type(p["type"])
        # v4 Document.Kamer is Int32; v5 is Edm.String. Coerce so a client still
        # pointed at /OData/v4/2.0 can validate legacy numeric values.
        if typ == "str" and pname == "Kamer":
            typ = "CoercedStr"
        if _is_required(p):
            lines.append(f'    {attr}: {typ} = Field(alias="{pname}")')
        else:
            lines.append(f'    {attr}: {typ} | None = Field(default=None, alias="{pname}")')
    for n in info["navs"]:
        nname = n["name"]
        ntype = n["type"]
        attr = to_snake(nname)
        if ntype.startswith("Collection("):
            inner = ntype[len("Collection(") : -1].split(".")[-1]
            lines.append(f'    {attr}: list[{inner}] | None = Field(default=None, alias="{nname}")')
        else:
            inner = ntype.split(".")[-1]
            lines.append(f'    {attr}: {inner} | None = Field(default=None, alias="{nname}")')
    if alias_for and alias_for != name:
        lines.append("")
        lines.append(f"{alias_for} = {name}")
    return "\n".join(lines) + "\n"


def write_base() -> None:
    (MODELS / "base.py").write_text(
        '''\
"""Base model types for Tweede Kamer OData entities."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict


def _coerce_str(value: Any) -> Any:
    """Accept numeric JSON values for Edm.String fields such as v4 Kamer."""
    if value is None or isinstance(value, str):
        return value
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, float):
        return str(value)
    return value


CoercedStr = Annotated[str, BeforeValidator(_coerce_str)]


class EntityBase(BaseModel):
    """Base class for all OData entity models.

    Field names use Python snake_case; the API uses PascalCase aliases.
    Extra fields from the API are allowed so schema additions do not break clients.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        extra="allow",
        from_attributes=True,
    )

    def get(self, name: str, default: Any = None) -> Any:
        """Get a field by Python attribute name or original PascalCase API name."""
        if hasattr(self, name):
            return getattr(self, name)
        for field_name, field in type(self).model_fields.items():
            if field.alias == name:
                return getattr(self, field_name, default)
        if self.__pydantic_extra__ and name in self.__pydantic_extra__:
            return self.__pydantic_extra__[name]
        return default
'''
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--metadata-url",
        default=DEFAULT_METADATA_URL,
        help=f"OData $metadata URL (default: {DEFAULT_METADATA_URL})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    entities = fetch_entities(args.metadata_url)
    MODELS.mkdir(parents=True, exist_ok=True)
    write_base()
    all_names: list[tuple[str, str]] = []  # (class_name, domain_alias)

    for domain, names in DOMAIN.items():
        resolved_in_domain = {resolve_type(name, entities) for name in names}
        referenced: set[str] = set()
        for name in names:
            actual = resolve_type(name, entities)
            for nav in entities[actual]["navs"]:
                ntype = nav["type"]
                inner = (
                    ntype[len("Collection(") : -1].split(".")[-1]
                    if ntype.startswith("Collection(")
                    else ntype.split(".")[-1]
                )
                if inner not in resolved_in_domain and inner.lower() not in {
                    n.lower() for n in names
                }:
                    referenced.add(inner)

        parts = [
            f'"""Domain models for {domain} entities."""',
            "from __future__ import annotations",
            "",
            "from datetime import date, datetime",
            "from typing import TYPE_CHECKING",
            "from uuid import UUID",
            "",
            "from pydantic import Field",
            "",
            "from tweedekamer.models.base import EntityBase",
            "",
        ]
        uses_coerced_str = any(
            (p["name"] == "Kamer" and py_type(p["type"]) == "str")
            for alias in names
            for p in entities[resolve_type(alias, entities)]["props"]
        )
        if uses_coerced_str:
            # Insert next to the EntityBase import.
            parts[-2] = "from tweedekamer.models.base import CoercedStr, EntityBase"
        if referenced:
            parts.append("if TYPE_CHECKING:")
            for ref in sorted(referenced):
                ref_domain = next(
                    d
                    for d, ns in DOMAIN.items()
                    if any(ref.lower() == n.lower() or ref == n for n in ns)
                )
                # Import the resolved metadata class name.
                ref_alias = next(n for n in DOMAIN[ref_domain] if n.lower() == ref.lower())
                ref_actual = resolve_type(ref_alias, entities)
                parts.append(
                    f"    from tweedekamer.models.{ref_domain} import {ref_actual}  # noqa: F401"
                )
            parts.append("")
        parts.append("")
        for name in names:
            actual = resolve_type(name, entities)
            alias_for = name if name != actual else None
            parts.append(gen_class(actual, entities, alias_for=alias_for))
            parts.append("")
            all_names.append((actual, name))
        (MODELS / f"{domain}.py").write_text("\n".join(parts))

    # Unique class names for imports (DOMAIN alias may differ only by case).
    seen: set[str] = set()
    import_names: list[tuple[str, str, str]] = []  # domain, class, alias
    domain_of = {name: domain for domain, names in DOMAIN.items() for name in names}
    for actual, alias in all_names:
        domain = next(d for d, ns in DOMAIN.items() if alias in ns or actual in ns)
        # prefer alias's domain list membership
        domain = domain_of.get(alias) or domain_of.get(actual) or domain
        if actual not in seen:
            seen.add(actual)
            import_names.append((domain, actual, alias))

    init = [
        '"""Pydantic models for Tweede Kamer OData entities."""',
        "",
        "from __future__ import annotations",
        "",
        "from tweedekamer.models.base import EntityBase",
    ]
    for domain, actual, alias in import_names:
        init.append(f"from tweedekamer.models.{domain} import {actual}")
        if alias != actual:
            init.append(f"from tweedekamer.models.{domain} import {alias}")
    init += [
        "",
        "ENTITY_MODELS: dict[str, type[EntityBase]] = {",
    ]
    # Index by both metadata class name and DOMAIN / EntitySet spelling.
    written: set[str] = set()
    for actual, alias in all_names:
        if actual not in written:
            init.append(f'    "{actual}": {actual},')
            written.add(actual)
        if alias != actual and alias not in written:
            init.append(f'    "{alias}": {actual},')
            written.add(alias)
    init += [
        "}",
        "",
        "# Resolve cross-module forward references for $expand navigation properties",
        "_ns = {name: cls for name, cls in ENTITY_MODELS.items()}",
        "for _cls in ENTITY_MODELS.values():",
        "    _cls.model_rebuild(_types_namespace=_ns)",
        "",
        "__all__ = [",
        '    "EntityBase",',
        '    "ENTITY_MODELS",',
    ]
    exported: set[str] = set()
    for actual, alias in all_names:
        if actual not in exported:
            init.append(f'    "{actual}",')
            exported.add(actual)
        if alias != actual and alias not in exported:
            init.append(f'    "{alias}",')
            exported.add(alias)
    init.append("]")
    init.append("")
    (MODELS / "__init__.py").write_text("\n".join(init))
    print(f"Wrote {len(seen)} models under {MODELS} from {args.metadata_url}")


if __name__ == "__main__":
    main()
