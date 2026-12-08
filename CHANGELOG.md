# Changelog

## 0.2.0

The FieldSite model as used by Macrostrat's checkin–spot conversion API.

- `PlanarOrientation.dip_direction`
- An optional, free-text `type` on each kind of observation data
- Ranges checked: latitude, longitude, strike, dip, dip direction, trend and plunge
- `BeddingFacing` and `LithodemeType` serialize as their values (`"upright"`)
- Field and model descriptions, carried into the JSON schema
- Every model exported from the package, with `SCHEMA_VERSION`
- A versioned JSON schema, `schemas/field-site/0.2.0.json`
- Dropped the unused `geojson-pydantic` dependency, which conflicted with Macrostrat's

## 0.1.0

The first draft of the FieldSite model.
