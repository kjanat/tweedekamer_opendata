"""Checks on the generated v5 OData models."""

from __future__ import annotations

from uuid import uuid4

import pytest
from pydantic import ValidationError

from tweedekamer.models import (
    ENTITY_MODELS,
    PersoonContactInformatie,
    PersoonContactinformatie,
    ToegezegdAan,
    Toezegging,
    Zaak,
)


def test_persoon_contactinformatie_alias():
    assert PersoonContactinformatie is PersoonContactInformatie
    assert ENTITY_MODELS["PersoonContactinformatie"] is PersoonContactInformatie
    assert ENTITY_MODELS["PersoonContactInformatie"] is PersoonContactInformatie


def test_zaak_uses_v5_field_names():
    assert "datum" in Zaak.model_fields
    assert Zaak.model_fields["datum"].alias == "Datum"
    assert "gestart_op" not in Zaak.model_fields
    assert "kamer" in Zaak.model_fields
    assert "status" not in Zaak.model_fields


def test_toezegging_requires_metadata_non_nullable_fields():
    with pytest.raises(ValidationError):
        Toezegging(id=uuid4())


def test_toegezegd_aan_requires_composite_key():
    with pytest.raises(ValidationError):
        ToegezegdAan()
