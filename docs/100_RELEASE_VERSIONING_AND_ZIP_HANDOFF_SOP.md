# Release Versioning and Zip Handoff SOP

Package names follow:

```text
yyyymmdd_00_short-description
```

For this run:

```text
20260516_04_lfo-shapes.zip
20260516_04_lfo-shapes/
```

Release checklist:

1. update package metadata;
2. update touched docs and changelog;
3. run tests and audits;
4. regenerate package manifest;
5. build zip with a single matching internal root folder;
6. run archive name audit;
7. include known limitations and validation results.
