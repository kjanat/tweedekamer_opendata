"""Checks on the generated v5 OData models."""

from __future__ import annotations

from uuid import uuid4

import pytest
from pydantic import ValidationError

from tweedekamer.models import (
    ENTITY_MODELS,
    Document,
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


def test_toezegging_requires_id():
    with pytest.raises(ValidationError):
        Toezegging()


def test_toezegging_accepts_projected_payload():
    """$select=Id,Tekst omits metadata-non-nullable dates."""
    row = Toezegging.model_validate({"Id": uuid4(), "Tekst": "brief"})
    assert row.tekst == "brief"
    assert row.aanmaakdatum is None
    assert row.datum_nakoming is None


def test_toegezegd_aan_accepts_partial_payload():
    persoon_id = uuid4()
    row = ToegezegdAan.model_validate({"Persoon_Id": persoon_id})
    assert row.persoon__id == persoon_id
    assert row.toezegging__id is None


def test_document_kamer_accepts_legacy_int():
    numeric = Document.model_validate({"Id": uuid4(), "Kamer": 2})
    assert numeric.kamer == "2"
    named = Document.model_validate({"Id": uuid4(), "Kamer": "Tweede Kamer"})
    assert named.kamer == "Tweede Kamer"
