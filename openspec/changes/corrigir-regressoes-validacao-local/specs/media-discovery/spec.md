## ADDED Requirements

### Requirement: Series first-page recovery
If the initial popular series page has not loaded, the next load attempt SHALL request page one. A successful response with results SHALL replace the provisional collection. Failure SHALL preserve the provisional collection for retry. Subsequent successful pages SHALL merge results by identity.

#### Scenario: Provider recovers
- **WHEN** a retry of the first page returns series without errors
- **THEN** the recovered page replaces the provisional collection and pagination resumes from page one

#### Scenario: Provider remains unavailable
- **WHEN** the first-page retry fails
- **THEN** the provisional collection remains available and the next attempt retries page one
