# Route playbook

Select the next route according to the failure and the needed representation. These are conditional operations, not a mandatory order or a grant of authority. Use only real interfaces advertised in the current host.

| Observed obstacle | Distinct useful route | Admission boundary |
|---|---|---|
| Stale public URL, 404/410, moved public page | Search safe public identity terms (exact filename, title, organization, DOI, revision, document number); inspect publisher landing page and current official download links | A status may conceal access restrictions; don't guess private paths or probe protected resources |
| Short URL or unexpected redirect | Use a supported safe inspection if requested and allowed; independently identify the public source by safe metadata | Do not execute or blindly follow suspicious payloads, credentials or private-network redirects |
| Public document found only as HTML | Inspect canonical page for explicitly published PDF/TXT/CSV/ZIP; use allowed file transfer; otherwise retain text | No page-to-file fabrication; an export is not the original |
| Public paper unavailable at an old address | DOI and publisher page; author/institutional repository; authorized open-access copy; documented public archival snapshot | Match version, date, document type, author and license; not paywall bypass or private cache hunting |
| Dataset or code URL broken | Official data portal, DOI/versioned dataset repository, repository release asset, exact commit/tree/blob or published artifact with checksum | Release archive, git blob and generated repository ZIP are different representations; LFS pointers are not content |
| Public official mirror exists | Independently published permitted mirror or official archive, pinned version and digest | Unknown mirror or same name does not establish origin; do not use unauthorized leaks or bypass access |
| Private/signed URL expired | Return to authorized native provider with current object identity; use an offered fresh URL/download or allowed export | Do not rewrite signatures, extract session credentials, or send the old link to third parties |
| Cloud attachment or connector URL | Matching native connector; exact visible file ID/revision; permitted download/export | Distinguish cloud-native document export from original uploaded binary; no other account or credential |
| Chat sandbox link from earlier session | Current attachment mount if present; relevant Library/Project record, authorized prior export or handoff/archive with matching original | Never construct a local link merely from filename or assume old sandbox persistence |
| Library name search misses | Direct scoped folder listing or bounded root inventory, pagination; compare exact names and metadata | Zero results is not absence; preserve incomplete warnings; use only actual returned cursors |
| Library candidate appears in listing but not search | Bind canonical object ID, backing file ID and supported revision; materialize raw file only if necessary | Metadata role does not prove raw-byte access |
| Save receipt ID not visible | Rediscover saved object in its exact authorized destination and rebind current visible reference | Do not guess replacement ID, change permissions or retry a denied write |
| Multiple same-name files | Compare object/revision, provenance, size and independent digest; inspect eligible candidates if needed | Never select newest or same size automatically |
| Native read/extracted text succeeds, raw transfer unavailable | Check a distinct authorized provider representation or already admitted original archive/export if available | Text useful for analysis; original binary still unresolved |
| Receipt has exact path but local file missing | Inspect returned path, then bounded reinspection or genuinely distinct authorized consuming runtime | No fabricated file, indefinite polling, or ungrounded diagnosis; no repeat after denial |
| Generic transport error, timeout, transient server issue | One bounded retry only if conditions changed or a retry is warranted; different permitted official download endpoint or already authorized copy | Do not retry a host restriction or explicit denial, or use scripts to evade it |
| Download produces HTML/login/error body | Rebind to authorized source and supported file download operation | No success based on extension or HTTP 200 |
| Local file wrong digest/format/required member | Hold candidate, seek required revision or independently admitted exact copy | Never overwrite pin, silently accept substitute, or modify bytes to match |
| Explicit access denial, policy restriction, authentication not satisfied | Stop the restricted route; request owner-authorized export/access where appropriate or use separate independently lawful public edition | Do not route around access checks, use alternate credentials, scrape, proxy, or guess private endpoints |
| No new useful authorized path | Report scoped partial result, exact blocker and minimal legitimate user action | Never conclude global absence from incomplete access |

## Search intelligently

Use exact names and version markers for known objects. For public resources, combine title, organization, stable ID and target format; use independent aliases and original language only when useful. For private resources, keep discovery inside the relevant authorized service; never send private filenames or signed URLs to public engines. If a path points to an archive, search the admitted original archive's member index when relevant; preserve archive hash/member lineage. If a candidate is a link to a landing page, use documented links, not invented direct URL transformations. Follow source references selectively and maintain visited source/revision/route keys.

## Current host example: native Files (schema must be rechecked)

- Use the exposed search operation for content or named prior files, with the appropriate conversation/Library scope. A current visible exact reference can remove unnecessary searching.
- For named Library files missed by search, use exposed list operation with appropriate folder, sort/limit and exact returned cursor. Keep request shape unchanged while paging. When possible pass the opaque cursor directly inside the same orchestration call, without manual copying. Preserve incomplete listing warnings. Do not list unrelated content in the user answer.
- For raw programmatic work, use the actual file reference from a native result with revision where supported, request the original raw representation, and use exact returned artifact path. Do not materialize an already mounted attachment just to access it. A connector may require a separate supported operation; don't turn private connector URLs into public fetches.
- If only metadata is needed, stop after discovery; if only text is needed, stop after sufficient native read. If raw bytes are needed, continue to actual file inspection.

## Stop conditions and effort

Check whether a candidate can meet the required property and whether the route adds genuinely distinct information. Prefer a direct sufficient route. Do not force all channels or a minimum attempt count. Stop a denied operation immediately. For repeated non-denial failures, retain observations and try a different legitimate condition only if useful. Follow user-requested exhaustive scope with bounded pagination and coverage; no unrelated account crawling. Report the next smallest action only if it matters.
