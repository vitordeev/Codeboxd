# media-discovery Specification

## Purpose

Definir como os usuários descobrem, pesquisam e filtram filmes, séries, animes e livros disponíveis para visualização e interação dentro do Codeboxd.

## Requirements

### Requirement: Search for media

The system SHALL allow users to search for media using a textual search term.

The search SHALL support results from all media types available in the platform.

#### Scenario: Successful media search

- **WHEN** a user enters a valid search term
- **THEN** the system SHALL display media results that correspond to the search term

#### Scenario: No search results found

- **WHEN** a user searches for a term with no matching media
- **THEN** the system SHALL inform the user that no results were found

### Requirement: Display mixed media results

The system SHALL allow search results to contain movies, series, anime and books.

Each displayed result SHALL identify its media type.

#### Scenario: Search returns different media types

- **WHEN** a search matches media from multiple supported types
- **THEN** the system SHALL display the matching media and identify the type of each result

### Requirement: Filter media discovery results

The system SHALL allow users to browse discovery catalogs by media type.

Text searches SHALL always query all supported media types, independently of the previously selected discovery category. Category controls SHALL be separate from the search form.

The supported filters SHALL include:

- Movies
- Series
- Anime
- Books

#### Scenario: Filtering by media type

- **WHEN** a user selects a media type filter
- **THEN** the system SHALL display only results matching the selected media type

#### Scenario: Search after browsing a category

- **WHEN** a user browses Movies and submits a textual search
- **THEN** the system SHALL search movies, series, anime and books
- **AND** loading additional results SHALL preserve the submitted query even if the input has an unsent edit

### Requirement: Access media from discovery results

The system SHALL allow users to access the details of a media item from a search or discovery result.

#### Scenario: Opening a discovered media item

- **WHEN** a user selects a media item from a search or discovery result
- **THEN** the system SHALL display the details of the selected media item

### Requirement: Handle unavailable external search data

The system SHALL handle situations where an external media data source is unavailable.

The system SHALL inform the user when requested results cannot be retrieved due to a temporary external data source failure.

#### Scenario: External source unavailable

- **WHEN** a media search depends on an unavailable external data source
- **THEN** the system SHALL inform the user that the results could not be retrieved

### Requirement: Browse beyond the initial catalog

The system SHALL display discovery collections grouped by media type in vertically stacked sections with independently scrollable horizontal shelves. Text search and category catalogs SHALL remain independently paginated. Every home shelf SHALL load and append the next page from its own collection when the user approaches the horizontal end. Home shelves SHALL NOT show horizontal scrollbars, navigation arrows, or separate manual load buttons. Loading SHALL preserve the collection's category and order, avoid duplicate identities, and stop when the provider has no more unique items. Search and category result pages SHALL retain their existing pagination controls.

#### Scenario: More titles
- **WHEN** a user reaches the end of a home shelf with another page of results available
- **THEN** the system SHALL append additional results to that shelf without duplicating identities or replacing another section

#### Scenario: More titles load at the end of any home shelf
- **WHEN** a user scrolls a home shelf of movies, series, books, or anime close to its horizontal end and another page is available
- **THEN** the system SHALL load and append results from that shelf's own collection without requiring an arrow or separate button
- **AND** it SHALL preserve the horizontal scrolling position, existing cards, and collection category

#### Scenario: Home shelf reaches the end of available results
- **WHEN** the provider has no further unique results for a home shelf
- **THEN** the system SHALL stop requesting pages and SHALL NOT repeatedly trigger requests while the user remains at the end

#### Scenario: Home shelves have no visible navigation controls
- **WHEN** a user views any home shelf
- **THEN** its horizontal scrolling SHALL remain available through touch, trackpad, or keyboard without a visible scrollbar, arrow controls, or manual load button

### Requirement: Drag horizontal discovery shelves with a mouse

The system SHALL allow users to scroll a horizontal discovery shelf by dragging it with the primary mouse button.

#### Scenario: Drag a shelf horizontally
- **WHEN** a user presses and moves the primary mouse button horizontally beyond the drag threshold over a discovery shelf
- **THEN** the visible shelf content SHALL follow the pointer's horizontal movement

#### Scenario: Click a media card without dragging
- **WHEN** a user clicks a media card without moving the pointer beyond the drag threshold
- **THEN** the system SHALL open that media item's details

#### Scenario: Suppress the click from a completed drag
- **WHEN** a user completes a drag over a media card
- **THEN** the system SHALL NOT open that card as a result of the same pointer gesture
- **AND** subsequent pointer clicks and keyboard activation SHALL continue to open media details

### Requirement: Preserve other discovery shelf interactions

Mouse dragging SHALL NOT interfere with vertical page scrolling, native touch or trackpad scrolling, keyboard navigation, or scroll-triggered loading of additional results.

#### Scenario: Vertical movement over a shelf
- **WHEN** a user's pointer movement over a shelf is predominantly vertical
- **THEN** the page SHALL retain its normal vertical scrolling behavior

#### Scenario: Vertical movement does not activate a card
- **WHEN** a user's pointer moves predominantly vertically beyond the drag threshold over a media card
- **THEN** the system SHALL NOT open that card as a result of the same pointer gesture
- **AND** subsequent clicks and keyboard activation SHALL continue to open media details

#### Scenario: Use touch, trackpad, or keyboard
- **WHEN** a user scrolls a shelf using touch, a trackpad, or supported keyboard navigation
- **THEN** the shelf SHALL retain its existing navigation behavior

#### Scenario: Scroll to load more results
- **WHEN** the user drags or otherwise scrolls a shelf to its load-more threshold
- **THEN** the existing mechanism SHALL append additional results without replacing or duplicating current items

### Requirement: Stable media covers

Media cards SHALL reserve a consistent poster area while images load and display a fallback when a cover is missing or fails.

#### Scenario: Broken cover

- **WHEN** a provider image fails to load
- **THEN** the card SHALL retain its poster dimensions, title and navigation and display a cover-unavailable placeholder

### Requirement: Relevant title search

The system SHALL match significant search words against media titles, original titles or edition titles, ignoring case, accents and punctuation. Matches only in author, subject or description metadata SHALL NOT qualify. Exact title matches SHALL precede less exact matches.

The system SHALL normalize the common Portuguese misspelling "homen" to "homem" for provider queries while preserving the input shown to the user.

#### Scenario: Misspelled Spider-Man search

- **WHEN** a user searches for "homen aranha"
- **THEN** the system SHALL query all supported media types for "homem aranha"
- **AND** matching Spider-Man works SHALL appear without unrelated books such as "Proverbios 11"

#### Scenario: Matching books remain discoverable

- **WHEN** a book title or edition title matches all significant search words
- **THEN** it SHALL remain eligible alongside matching movies, series and anime

#### Scenario: Blank category browsing

- **WHEN** a user browses a category without a search term
- **THEN** title relevance filtering SHALL NOT remove the provider's popular items

### Requirement: Series first-page recovery
If the initial popular series page has not loaded, the next load attempt SHALL request page one. A successful response with results SHALL replace the provisional collection. Failure SHALL preserve the provisional collection for retry. Subsequent successful pages SHALL merge results by identity.

#### Scenario: Provider recovers
- **WHEN** a retry of the first page returns series without errors
- **THEN** the recovered page replaces the provisional collection and pagination resumes from page one

#### Scenario: Provider remains unavailable
- **WHEN** the first-page retry fails
- **THEN** the provisional collection remains available and the next attempt retries page one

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

### Requirement: Relevância com popularidade na busca
O sistema SHALL ordenar os resultados da busca combinando o casamento com o título (exato, frase ou todas as palavras, inclusive no título original) com a popularidade informada pela fonte, e SHALL manter fora os resultados cujo título não contém os termos pesquisados.

#### Scenario: Obra conhecida com nome parcial
- **WHEN** o membro pesquisa "Doomsday"
- **THEN** "Avengers: Doomsday" aparece antes de obras obscuras chamadas exatamente "Doomsday", e essas continuam na lista

#### Scenario: Popularidade parecida
- **WHEN** duas obras têm popularidade parecida e só uma tem o título exato
- **THEN** a de título exato aparece primeiro

### Requirement: Campo de busca estável durante a digitação
O campo de busca principal SHALL manter exatamente o que o membro digita, sem depender de resposta do servidor a cada tecla, e SHALL usar o termo digitado ao enviar a busca.

#### Scenario: Digitação rápida
- **WHEN** o visitante digita "Duna" no campo de busca
- **THEN** o campo mostra "Duna" e a busca enviada usa "Duna"
