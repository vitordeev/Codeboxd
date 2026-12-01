## MODIFIED Requirements

### Requirement: Profile information
The system SHALL allow users to maintain public profile information.

Profile information SHALL support:

- Username
- Display name
- Biography
- Profile image

New profile images MUST be uploaded to Cloudinary using server-side credentials, and the profile record MUST store only the resulting HTTPS image URL. Existing profile image URLs MUST remain readable until a separately approved migration. Missing or failed image URLs MUST show a safe fallback.

#### Scenario: Updating profile information
- **WHEN** an authenticated user provides valid profile information
- **THEN** the system SHALL update the user's public profile

#### Scenario: Uploading a new profile image
- **WHEN** an authenticated user uploads a valid profile image
- **THEN** the system stores and displays the Cloudinary HTTPS URL without exposing Cloudinary credentials

#### Scenario: Viewing profile information
- **WHEN** a user accesses a public profile
- **THEN** the system SHALL display the available public profile information

#### Scenario: Profile image missing or unavailable
- **WHEN** a profile image URL is absent or cannot be loaded
- **THEN** the system displays a safe default avatar
