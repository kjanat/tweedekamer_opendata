"""Domain models for activiteit entities."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from pydantic import Field

from tweedekamer.models.base import CoercedStr, EntityBase

if TYPE_CHECKING:
    from tweedekamer.models.commissie import Commissie  # noqa: F401
    from tweedekamer.models.document import Document  # noqa: F401
    from tweedekamer.models.fractie import Fractie  # noqa: F401
    from tweedekamer.models.persoon import Persoon  # noqa: F401
    from tweedekamer.models.zaak import Toezegging  # noqa: F401
    from tweedekamer.models.zaak import Zaak  # noqa: F401


class Activiteit(EntityBase):
    """OData entity type ``Activiteit``."""

    id: UUID = Field(alias="Id")
    soort: str | None = Field(default=None, alias="Soort")
    nummer: str | None = Field(default=None, alias="Nummer")
    onderwerp: str | None = Field(default=None, alias="Onderwerp")
    datum_soort: str | None = Field(default=None, alias="DatumSoort")
    datum: datetime | None = Field(default=None, alias="Datum")
    aanvangstijd: datetime | None = Field(default=None, alias="Aanvangstijd")
    eindtijd: datetime | None = Field(default=None, alias="Eindtijd")
    locatie: str | None = Field(default=None, alias="Locatie")
    besloten: bool | None = Field(default=None, alias="Besloten")
    status: str | None = Field(default=None, alias="Status")
    vergaderjaar: str | None = Field(default=None, alias="Vergaderjaar")
    kamer: CoercedStr | None = Field(default=None, alias="Kamer")
    notitie: str | None = Field(default=None, alias="Notitie")
    voortouw_commissie_naam: str | None = Field(default=None, alias="VoortouwCommissieNaam")
    voortouw_commissie_afkorting: str | None = Field(
        default=None, alias="VoortouwCommissieAfkorting"
    )
    voortouw_commissie_korte_naam: str | None = Field(
        default=None, alias="VoortouwCommissieKorteNaam"
    )
    voortouw_commissie__id: UUID | None = Field(default=None, alias="VoortouwCommissie_Id")
    aanvraagdatum: datetime | None = Field(default=None, alias="Aanvraagdatum")
    datum_verzoek_eerste_verlenging: datetime | None = Field(
        default=None, alias="DatumVerzoekEersteVerlenging"
    )
    datum_mededeling_eerste_verlenging: datetime | None = Field(
        default=None, alias="DatumMededelingEersteVerlenging"
    )
    datum_verzoek_tweede_verlenging: datetime | None = Field(
        default=None, alias="DatumVerzoekTweedeVerlenging"
    )
    datum_mededeling_tweede_verlenging: datetime | None = Field(
        default=None, alias="DatumMededelingTweedeVerlenging"
    )
    vervaldatum: datetime | None = Field(default=None, alias="Vervaldatum")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    voortouw_commissie: Commissie | None = Field(default=None, alias="VoortouwCommissie")
    activiteit_actor: list[ActiviteitActor] | None = Field(default=None, alias="ActiviteitActor")
    agendapunt: list[Agendapunt] | None = Field(default=None, alias="Agendapunt")
    voortgezet_in: list[Activiteit] | None = Field(default=None, alias="VoortgezetIn")
    vervangen_door: list[Activiteit] | None = Field(default=None, alias="VervangenDoor")
    vervangen_vanuit: list[Activiteit] | None = Field(default=None, alias="VervangenVanuit")
    voortgezet_vanuit: list[Activiteit] | None = Field(default=None, alias="VoortgezetVanuit")
    document: list[Document] | None = Field(default=None, alias="Document")
    reservering: list[Reservering] | None = Field(default=None, alias="Reservering")
    toezegging: list[Toezegging] | None = Field(default=None, alias="Toezegging")
    zaak: list[Zaak] | None = Field(default=None, alias="Zaak")


class ActiviteitActor(EntityBase):
    """OData entity type ``ActiviteitActor``."""

    id: UUID = Field(alias="Id")
    activiteit__id: UUID | None = Field(default=None, alias="Activiteit_Id")
    naam: str | None = Field(default=None, alias="Naam")
    fractie_naam: str | None = Field(default=None, alias="FractieNaam")
    rol: str | None = Field(default=None, alias="Rol")
    volgorde: int | None = Field(default=None, alias="Volgorde")
    functie: str | None = Field(default=None, alias="Functie")
    spreektijd: str | None = Field(default=None, alias="Spreektijd")
    persoon__id: UUID | None = Field(default=None, alias="Persoon_Id")
    fractie__id: UUID | None = Field(default=None, alias="Fractie_Id")
    commissie__id: UUID | None = Field(default=None, alias="Commissie_Id")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    activiteit: Activiteit | None = Field(default=None, alias="Activiteit")
    commissie: Commissie | None = Field(default=None, alias="Commissie")
    fractie: Fractie | None = Field(default=None, alias="Fractie")
    persoon: Persoon | None = Field(default=None, alias="Persoon")


class Agendapunt(EntityBase):
    """OData entity type ``Agendapunt``."""

    id: UUID = Field(alias="Id")
    nummer: str | None = Field(default=None, alias="Nummer")
    onderwerp: str | None = Field(default=None, alias="Onderwerp")
    aanvangstijd: datetime | None = Field(default=None, alias="Aanvangstijd")
    eindtijd: datetime | None = Field(default=None, alias="Eindtijd")
    volgorde: int | None = Field(default=None, alias="Volgorde")
    rubriek: str | None = Field(default=None, alias="Rubriek")
    notitie: str | None = Field(default=None, alias="Notitie")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    activiteit__id: UUID | None = Field(default=None, alias="Activiteit_Id")
    activiteit: Activiteit | None = Field(default=None, alias="Activiteit")
    besluit: list[Besluit] | None = Field(default=None, alias="Besluit")
    document: list[Document] | None = Field(default=None, alias="Document")
    zaak: list[Zaak] | None = Field(default=None, alias="Zaak")


class Besluit(EntityBase):
    """OData entity type ``Besluit``."""

    id: UUID = Field(alias="Id")
    agendapunt__id: UUID | None = Field(default=None, alias="Agendapunt_Id")
    tekst: str | None = Field(default=None, alias="Tekst")
    soort: str | None = Field(default=None, alias="Soort")
    besluit_tekst: str | None = Field(default=None, alias="BesluitTekst")
    notitie: str | None = Field(default=None, alias="Notitie")
    status: str | None = Field(default=None, alias="Status")
    volgorde: int | None = Field(default=None, alias="Volgorde")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    agendapunt: Agendapunt | None = Field(default=None, alias="Agendapunt")
    stemming: list[Stemming] | None = Field(default=None, alias="Stemming")
    zaak: list[Zaak] | None = Field(default=None, alias="Zaak")


class Stemming(EntityBase):
    """OData entity type ``Stemming``."""

    id: UUID = Field(alias="Id")
    besluit__id: UUID | None = Field(default=None, alias="Besluit_Id")
    soort: str | None = Field(default=None, alias="Soort")
    fractie_grootte: int | None = Field(default=None, alias="FractieGrootte")
    naam: str | None = Field(default=None, alias="Naam")
    fractie_naam: str | None = Field(default=None, alias="FractieNaam")
    vergissing: bool | None = Field(default=None, alias="Vergissing")
    persoon__id: UUID | None = Field(default=None, alias="Persoon_Id")
    fractie__id: UUID | None = Field(default=None, alias="Fractie_Id")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    besluit: Besluit | None = Field(default=None, alias="Besluit")
    fractie: Fractie | None = Field(default=None, alias="Fractie")
    persoon: Persoon | None = Field(default=None, alias="Persoon")


class Vergadering(EntityBase):
    """OData entity type ``Vergadering``."""

    id: UUID = Field(alias="Id")
    soort: str | None = Field(default=None, alias="Soort")
    titel: str | None = Field(default=None, alias="Titel")
    zaal: str | None = Field(default=None, alias="Zaal")
    vergaderjaar: str | None = Field(default=None, alias="Vergaderjaar")
    nummer: int | None = Field(default=None, alias="Nummer")
    datum: datetime | None = Field(default=None, alias="Datum")
    aanvangstijd: datetime | None = Field(default=None, alias="Aanvangstijd")
    eindtijd: datetime | None = Field(default=None, alias="Eindtijd")
    kamer: CoercedStr | None = Field(default=None, alias="Kamer")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    verslag: list[Verslag] | None = Field(default=None, alias="Verslag")


class Verslag(EntityBase):
    """OData entity type ``Verslag``."""

    id: UUID = Field(alias="Id")
    soort: str | None = Field(default=None, alias="Soort")
    status: str | None = Field(default=None, alias="Status")
    content_type: str | None = Field(default=None, alias="ContentType")
    content_length: int | None = Field(default=None, alias="ContentLength")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    vergadering__id: UUID | None = Field(default=None, alias="Vergadering_Id")
    vergadering: Vergadering | None = Field(default=None, alias="Vergadering")


class Zaal(EntityBase):
    """OData entity type ``Zaal``."""

    id: UUID = Field(alias="Id")
    naam: str | None = Field(default=None, alias="Naam")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    reservering: list[Reservering] | None = Field(default=None, alias="Reservering")


class Reservering(EntityBase):
    """OData entity type ``Reservering``."""

    id: UUID = Field(alias="Id")
    gewijzigd_op: datetime | None = Field(default=None, alias="GewijzigdOp")
    api_gewijzigd_op: datetime | None = Field(default=None, alias="ApiGewijzigdOp")
    verwijderd: bool | None = Field(default=None, alias="Verwijderd")
    activiteit: list[Activiteit] | None = Field(default=None, alias="Activiteit")
    zaal: list[Zaal] | None = Field(default=None, alias="Zaal")
