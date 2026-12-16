# METAPAT — Meta Energy Theory

[Canon v5](https://github.com/The-Interdependency/metapat/tree/548420b2e9f0b3df4dacd99b65390b1c6910f7c0) · Axioms, Postulates, Theorems, and Theories

[Chapter Zero](https://github.com/The-Interdependency/metapat/blob/548420b2e9f0b3df4dacd99b65390b1c6910f7c0/CHAPTER_ZERO.md) starts with being as self-referential creation. A common boundary constitutes a whole. Mutual boundaries distinguish and connect its constituents. The same thing participates as a simplex and is constituted as a tensor. Its state is the configuration of its constitutive relations.

## Using the optional package

The bundle registry reports whether Python can find `metapat`. A successful lookup alone establishes no canon version. The bundle has no PyPI extra for METAPAT. Install the reviewed source explicitly with Python 3.11 or newer.

```sh
python -m pip install "metapat @ git+https://github.com/The-Interdependency/metapat.git@548420b2e9f0b3df4dacd99b65390b1c6910f7c0"
```

Inspect the producer before using its records.

```python
import metapat

envelope = metapat.root_spine_module_envelope()
if (envelope.canon_version, envelope.schema_version, envelope.canon_digest) != (
    "metapat-canon-v5",
    "3.0.0",
    "786e2574cefc3da6962d430e9f87143b4c1c998715e2b74f4c42c69ed34b3f68",
):
    raise ValueError("The installed METAPAT producer differs from the reviewed v5 source")
```

Follow the [producer migration guidance](https://github.com/The-Interdependency/metapat/blob/548420b2e9f0b3df4dacd99b65390b1c6910f7c0/docs/releases/metapat-canon-v5.md) when moving earlier consumers. Preserve prior records with their originating producer. This directory holds documentation only. The source repository owns semantics, and EDCM owns measurement.
