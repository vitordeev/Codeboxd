## ADDED Requirements

### Requirement: Cloudinary covers for manually registered works
The administrative catalog MUST allow an administrator to upload a cover for a manually registered work to Cloudinary. The catalog record MUST store only the resulting HTTPS image URL. Existing covers and provider-sourced artwork MUST remain unchanged unless separately migrated.

#### Scenario: Creating a manual work with a cover
- **WHEN** an administrator submits a valid cover image for a new manual work
- **THEN** the system stores the image in Cloudinary and sends its HTTPS URL with the catalog record

#### Scenario: Updating a manual work cover
- **WHEN** an administrator replaces the cover of a persisted manual work
- **THEN** the system stores the new Cloudinary HTTPS URL and keeps the prior record unchanged if upload or save fails

#### Scenario: Cover missing or unavailable
- **WHEN** a catalog cover URL is absent or cannot be loaded
- **THEN** the administrative catalog displays a safe default cover

#### Scenario: Provider-sourced artwork
- **WHEN** a work's cover comes from TMDB, Jikan, Kitsu, or Open Library
- **THEN** the system preserves and displays the provider URL without uploading it to Cloudinary
