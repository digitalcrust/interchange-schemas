"""
The FieldSite interchange format: a neutral description of a geological field
site (a Rockd checkin, a StraboSpot spot) that converters read from and write to.

Each kind of observation data has a free-text `type`, for what the sender
calls the record (e.g. "planar_orientation" or "bedding"). It is not checked:
which kind a record is comes from its fields.
"""

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, Field

# Compass bearings and angles, in degrees
Azimuth = Annotated[float, Field(ge=0, le=360)]
Inclination = Annotated[float, Field(ge=0, le=90)]

FreeText = Annotated[
    Optional[str], Field(description="What the sender calls this record; free text")
]


class Location(BaseModel):
    """
    A physical place on Earth. Elevation, GPS accuracy and the other
    descriptive fields are optional.
    """

    latitude: Annotated[float, Field(ge=-90, le=90)]
    longitude: Annotated[float, Field(ge=-180, le=180)]
    elevation: Optional[float] = Field(None, description="Meters above sea level")
    radius: Optional[float] = Field(
        None, description="Meters; the site covers a circle of this radius"
    )
    description: Optional[str] = Field(None, description="A description of the place")
    closest_place: Optional[str] = None
    gps_accuracy: Optional[float] = Field(None, description="Meters")


class IdentifiedModel(BaseModel):
    """A record with a numeric ID"""

    id: int


class Photo(IdentifiedModel):
    """
    A photo of a field site: where it can be downloaded, its size in pixels,
    and a checksum for checking the file.
    """

    type: FreeText = None
    url: str = Field(description="URL at which the photo can be fetched")
    width: int
    height: int
    checksum: str


class BeddingFacing(StrEnum):
    """Which way a rock layer faces: right side up, or overturned"""

    upright = "upright"
    overturned = "overturned"
    unknown = "unknown"


class PlanarOrientation(BaseModel):
    """
    The orientation of a planar surface, like a bedding plane or fault: strike
    is the bearing it runs along, dip how steeply it tilts, and dip direction
    the bearing it tilts toward, when recorded.
    """

    type: FreeText = None
    strike: Azimuth
    dip: Inclination
    dip_direction: Optional[Azimuth] = None
    facing: BeddingFacing = BeddingFacing.upright
    notes: Optional[str] = None
    associated: list["Orientation"] = []


class LinearOrientation(BaseModel):
    """
    The orientation of a linear feature, like a fold axis or mineral lineation:
    trend is the bearing it points along, and plunge how steeply it goes down.
    """

    type: FreeText = None
    plunge: Inclination
    trend: Azimuth
    notes: Optional[str] = None


class Texture(BaseModel):
    """The texture or fabric of a rock, for example foliated or massive"""

    type: FreeText = None
    name: str


Orientation = PlanarOrientation | LinearOrientation


class GeologicAgeInterval(IdentifiedModel):
    """
    A named interval of geologic time, like the Jurassic, bounded by its top
    (younger) and bottom (older) ages in millions of years
    """

    name: str
    t_age: Optional[float] = Field(None, description="Top (younger) age, in Ma")
    b_age: Optional[float] = Field(None, description="Bottom (older) age, in Ma")


class Lithology(IdentifiedModel):
    """A kind of rock or sediment, like sandstone or basalt"""

    type: FreeText = None
    name: str
    parents: Optional[list[int]] = Field(
        None, description="IDs of the broader lithologies this one belongs to"
    )
    color: Optional[str] = None
    pattern: Optional[str] = None


class LithodemeType(StrEnum):
    """The kind of a named rock body"""

    Formation = "formation"
    Member = "member"
    Group = "group"
    Supergroup = "supergroup"
    Batholith = "batholith"
    Pluton = "pluton"
    Bed = "bed"
    Flow = "flow"
    Terrace = "terrace"
    Intrusion = "intrusion"


class LithodemeName(GeologicAgeInterval):
    """A named rock body or stratigraphic unit, such as a formation or member"""

    parent: Optional[int] = None
    type: LithodemeType
    t_interval: Optional[float] = Field(
        None, description="ID of the interval at the unit's top"
    )
    b_interval: Optional[float] = Field(
        None, description="ID of the interval at the unit's base"
    )


class RockUnit(IdentifiedModel):
    """A mappable package of rock, with its lithologies and age"""

    type: FreeText = None
    name: str
    abbreviation: Optional[str] = None
    liths: list[Lithology] = []
    age: Optional[GeologicAgeInterval] = None
    entity: Optional[LithodemeName] = None


class Fossil(IdentifiedModel):
    """A fossil found at a field site"""

    type: FreeText = None
    description: str
    taxa: Optional[str] = Field(None, description="The organism, when identified")


AnyData = Orientation | Photo | RockUnit | Texture | Lithology | Fossil


class Observation(BaseModel):
    """
    One observation made at a field site: an orientation, a lithology, a fossil
    and so on, in `data`
    """

    notes: Optional[str] = None
    data: AnyData


class Person(IdentifiedModel):
    """Someone who contributed observations to a field site"""

    name: str
    email: Optional[str] = None
    orcid: Optional[str] = None
    institution: Optional[str] = None
    gravatar: Optional[str] = None


class Sample(IdentifiedModel):
    """A physical sample collected at a field site, such as a rock or soil sample"""

    name: str
    description: Optional[str] = None
    sample_type: Literal["rock", "sediment", "soil", "water"]
    igsn: Optional[str] = Field(None, description="International Generic Sample Number")
    collected: datetime


class SocialInfo(BaseModel):
    """Likes, comments and rating for a field site"""

    likes: int
    comments: int
    rating: Optional[int] = None


class FieldSite(BaseModel):
    """
    A place where a geologist stopped and recorded observations, with
    everything recorded there: location, photos, measurements, notes and more
    """

    id: int | str
    name: Optional[str] = None
    location: Location
    created: datetime
    updated: datetime
    observations: list[Observation] = []
    samples: list[Sample] = []
    photos: list[Photo] = []
    notes: Optional[str] = None
    social: Optional[SocialInfo] = None
    children: Optional[list["FieldSite"]] = Field(
        None, description="Sites within this one, such as stops within a larger site"
    )
    contributors: Optional[list[Person]] = None
