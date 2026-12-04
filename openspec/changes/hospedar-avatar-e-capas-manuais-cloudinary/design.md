## Context

See `proposal.md` for motivation. The profile API already accepts `avatar_url`; admin catalog records already carry `cover_url`. The current Cloudinary adapter is scoped to post assets, so account avatars and manually entered covers need a separate upload flow. Provider artwork remains external. The existing Cloudinary post change remains gated and must not be treated as proof of avatar/catalog upload support.

## Goals / Non-Goals

**Goals:** authenticated, bounded image uploads for profile photos and manual catalog covers; server-side Cloudinary credentials; safe UI fallbacks; preserve current provider artwork and legacy URLs.

**Non-Goals:** migrating existing images, changing profile banners, rehosting provider artwork, changing post-image contracts, deploying, or enabling isolated Xano homologation.

## Decisions

- Add an image upload service that validates MIME type, size, and target namespace, and returns only a sanitized HTTPS `secure_url` and provider identifier. Reuse the server-side Cloudinary client/configuration; do not expose `CLOUDINARY_API_SECRET` to the browser.
- Use separate namespaces for user avatars and manual catalog covers, scoped to the authenticated user or internal media ID. New manual works can use a generated operation identifier until the Xano record ID exists.
- Keep the existing `avatar_url` and `cover_url` fields. Before enforcing a Cloudinary-only contract, inspect the exact published Xano behavior. Prepare additive local contract changes, but do not publish them in this task.
- Preserve old URLs and provider URLs on reads. Only newly uploaded images use Cloudinary. Do not delete replaced assets until ownership, references, rollback, and cleanup policy are approved.
- Handle missing/broken image URLs at the component boundary and render existing branded placeholders/icons.
- Keep local feature flags disabled unless the existing config explicitly permits an upload. Never silently fall back to Xano image storage for a new avatar or manual cover.

## Risks / Trade-offs

- [Upload succeeds but Xano save fails] → retain old URL, report failure, and leave the new asset for later reconciliation; no automatic destructive cleanup.
- [Existing URL fields accept arbitrary URLs] → document the contract gap and prepare exact endpoint/schema targets; stop before remote publication.
- [Cloudinary configuration missing or disabled] → show a clear recoverable error and do not upload to Xano.
- [Provider or legacy URL is broken] → show local fallback without rewriting stored data.

## Migration Plan

No data migration is performed. A future, separately approved migration should inventory URL/count/owner/reference data read-only, export a backup, copy each approved image to Cloudinary, verify dimensions and content, update only the matching Xano URL, retain the old URL in a rollback manifest, and roll back by restoring those URLs if verification fails. Risks include temporary broken images, storage/egress cost, duplicate assets, and stale references.

## Open Questions

- Confirm the upload byte limit and exact accepted image formats against the Cloudinary account policy before enabling live uploads.
- Confirm whether Xano endpoint validation should require Cloudinary hostnames for new profile/manual cover URLs, after reviewing the published branch and existing clients.

## Plano de publicação no Xano — revisado em 29/11/2026; os três alvos aprovados foram publicados
- **Workspace/branch:** Xano workspace `<id-sanitizado>`, branch `v1`, reported live by the read-only `/workspace/<id-sanitizado>/branch` metadata response. The configured application URL `XANO_SOCIAL_URL` resolves to the same Xano instance and API group `Codeboxd`; app requests do not select a separate branch header. The repository's publication record for the post-image contracts also names workspace `<id-sanitizado>` / `v1`.
- **Target 1:** group `Codeboxd`, `PUT /profile` (`xano/api/codeboxd/profile_PUT.xs`). For a changed non-empty `avatar_url`, require the configured Cloudinary host, canonical image path and `codeboxd/avatars/u{authenticated_user_id}/{uuid}` namespace. Permit the unchanged existing URL (including legacy URLs) and explicit empty URL so editing/removal does not strand older profiles.
- **Target 2:** group `Codeboxd`, `POST /admin/catalog` (`xano/api/codeboxd/admin_catalog_POST.xs`). When `external_source=manual`, require any provided cover to use Cloudinary's configured host and `codeboxd/manual-covers/u{authenticated_admin_id}/{uuid}` path. Keep no-cover valid and leave API-provider cover URLs untouched.
- **Target 3:** group `Codeboxd`, `PUT /admin/catalog/{id}` (`xano/api/codeboxd/admin_catalog_id_PUT.xs`). For a manual item, permit the current URL unchanged and require a canonical Cloudinary URL for a replacement. Preserve provider-originated items' URLs.
- **Schema/risk:** existing `profile.avatar_url` and `media.cover_url` fields are sufficient; no table/schema migration is proposed. Main risk is rejecting legacy URLs when a profile is edited or an existing manual cover is preserved; the draft explicitly allows unchanged legacy values. The source files are local drafts only. No preview/publish was performed; publication requires the user's approval of this exact plan and branch.
