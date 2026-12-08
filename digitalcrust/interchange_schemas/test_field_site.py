import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from digitalcrust.interchange_schemas import (
    SCHEMA_VERSION,
    FieldSite,
    LinearOrientation,
    PlanarOrientation,
)

ROOT = Path(__file__).resolve().parents[2]

SITE = {
    "id": 43774,
    "location": {"latitude": 43.4183, "longitude": -89.7296},
    "created": "2026-11-07T15:00:00Z",
    "updated": "2026-11-07T15:00:00Z",
    "observations": [
        {"data": {"strike": 75, "dip": 18, "dip_direction": 345}},
        {"data": {"plunge": 10, "trend": 200}},
    ],
}


def test_round_trip():
    site = FieldSite.model_validate(SITE)
    dumped = site.model_dump(mode="json")
    assert FieldSite.model_validate(dumped) == site


def test_kind_comes_from_fields():
    planar, linear = FieldSite.model_validate(SITE).observations
    assert isinstance(planar.data, PlanarOrientation)
    assert planar.data.dip_direction == 345
    assert isinstance(linear.data, LinearOrientation)
    assert planar.data.type is None


@pytest.mark.parametrize("type_", ["planar_orientation", "bedding", "S1 cleavage"])
def test_type_is_free_text(type_):
    site = FieldSite.model_validate(
        {**SITE, "observations": [{"data": {"type": type_, "strike": 10, "dip": 5}}]}
    )
    assert isinstance(site.observations[0].data, PlanarOrientation)
    assert site.observations[0].data.type == type_


def test_facing_serializes_as_its_value():
    dumped = FieldSite.model_validate(SITE).model_dump(mode="json")
    assert dumped["observations"][0]["data"]["facing"] == "upright"


@pytest.mark.parametrize(
    "data",
    [
        {"strike": 75, "dip": 95},
        {"strike": 400, "dip": 18},
        {"strike": 75, "dip": 18, "dip_direction": -5},
    ],
)
def test_orientation_out_of_range(data):
    with pytest.raises(ValidationError):
        FieldSite.model_validate({**SITE, "observations": [{"data": data}]})


def test_location_out_of_range():
    with pytest.raises(ValidationError):
        FieldSite.model_validate({**SITE, "location": {"latitude": 95, "longitude": 0}})


def test_published_schema_is_current():
    """The committed JSON schema matches the models (run `make` to update it)"""
    published = json.loads(
        (ROOT / "schemas" / "field-site" / f"{SCHEMA_VERSION}.json").read_text()
    )
    assert published["version"] == SCHEMA_VERSION
    assert published["$defs"] == FieldSite.model_json_schema()["$defs"]
