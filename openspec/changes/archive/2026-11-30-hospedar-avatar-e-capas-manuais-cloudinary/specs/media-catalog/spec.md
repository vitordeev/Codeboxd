## ADDED Requirements

### Requirement: Safe fallback for unavailable media covers
The system MUST display a safe default cover when a media cover URL is absent or fails to load. It MUST preserve valid URLs from configured external media providers.

#### Scenario: Cover URL absent
- **WHEN** a media item has no cover URL
- **THEN** the interface displays the default cover treatment

#### Scenario: Cover URL fails
- **WHEN** a media cover cannot be loaded
- **THEN** the interface replaces it with the default cover treatment

#### Scenario: Provider cover available
- **WHEN** a media item has a valid provider-sourced cover URL
- **THEN** the interface displays that URL without rehosting it
