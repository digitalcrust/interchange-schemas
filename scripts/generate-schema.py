"""
Writes the FieldSite JSON schema for the current version, and its diagram when
erdantic is installed (see `make install`).
Usage: python scripts/generate-schema.py
"""

from json import dumps
from pathlib import Path

from digitalcrust.interchange_schemas import SCHEMA_VERSION, FieldSite

__root__ = Path(__file__).parent.parent
name = "field-site"

# One file per version, so a consumer can pin the version it validates against
schema_file = __root__ / "schemas" / name / f"{SCHEMA_VERSION}.json"
schema_file.parent.mkdir(parents=True, exist_ok=True)

schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://raw.githubusercontent.com/digitalcrust/interchange-schemas/main/"
    f"schemas/{name}/{SCHEMA_VERSION}.json",
    "version": SCHEMA_VERSION,
    **FieldSite.model_json_schema(),
}
schema_file.write_text(dumps(schema, indent=2) + "\n")
print(f"Wrote {schema_file.relative_to(__root__)}")

try:
    import erdantic as erd
except ImportError:
    print("erdantic is not installed; skipping the diagram")
else:
    output_dir = __root__ / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    erd.create(FieldSite).draw(out=output_dir / (name + ".png"))
