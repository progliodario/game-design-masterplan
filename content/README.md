# Content catalogue and provenance manifest

This directory is the source-controlled registry for authored, procedural and third-party game content. The initial catalogue is intentionally empty: no asset is implied to exist or to be approved.

- `manifest.json`: one record per imported or release-candidate content item.
- `manifest.schema.json`: versioned JSON shape contract.
- `python scripts/content_manifest.py`: dependency-free validation.

Records capture stable ID, category, creator, source, license identifier, attribution, review status, supported platforms, dependencies and version. Third-party items require an absolute HTTP(S) source and a specific verified license identifier; placeholders such as unknown, unverified and TBD are rejected.

This manifest records provenance; it does not grant permission or replace review of the actual license text. Paid or restricted content still requires owner approval. An approved status is an editorial state, not legal advice.
