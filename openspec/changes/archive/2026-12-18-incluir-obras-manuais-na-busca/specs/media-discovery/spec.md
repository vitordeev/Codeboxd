# Spec Delta

## ADDED Requirements

### Requirement: Search locally persisted media
The home search MUST include matching media already persisted in the Codeboxd catalog, including works created manually by an administrator, alongside matching provider results. Local results MUST use the same title relevance rules, type information, detail navigation and duplicate-identity handling as provider results.

#### Scenario: Find a manually created work
- **WHEN** a user searches the home page for the title of a manually created work already stored in the catalog
- **THEN** the matching work MUST appear in the results with its media type and internal detail link

#### Scenario: Local work is beyond the initial catalog page
- **WHEN** a matching manually created work is not in the first page of the catalog
- **THEN** the search MUST still find it without downloading the entire catalog to the browser

#### Scenario: Merge local and provider results
- **WHEN** the same identity is returned by local storage and an external provider
- **THEN** the search MUST show one result for that identity

#### Scenario: Provider search fails while a local work matches
- **WHEN** one or more external providers fail and a locally persisted work matches the query
- **THEN** the matching local work MUST remain visible and the provider failure MUST be reported separately
