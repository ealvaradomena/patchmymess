# Security Policy

## Supported versions

This policy describes PatchMyMess 0.3.0. Users are encouraged to use the latest release.

## Read this before applying a patch

**PatchMyMess is not a code security scanner.**

PatchMyMess validates archive structure and destination paths, but it cannot determine whether incoming files contain malicious code, incorrect changes, compromised configurations, or other undesirable content.

A structurally valid patch can still damage a project.

**Always inspect patch archives before applying them.**

## Security model

PatchMyMess:

- Validates archive entries and destination paths.
- Identifies files to be added or replaced.
- Stages incoming files on the project filesystem.
- Creates and verifies backups before applying replacements.
- Attempts rollback if patch application fails.
- Attempts to recycle the ZIP archive only after successful application.

PatchMyMess does not:

- Make network requests.
- Upload files.
- Call an AI service.
- Execute incoming project files.
- Interpret the semantic correctness of proposed changes.
- Provide comprehensive protection against malicious patches.

## Archive and path validation

PatchMyMess rejects unsafe or unsupported archive entries and destination paths, including path traversal, invalid filename components, conflicting paths, symbolic links, unsupported filesystem objects, Windows reparse points, and encrypted ZIP entries.

It also checks for ambiguous path spellings and protects the reserved `_patchmymess/` backup directory.

These safeguards reduce common archive extraction and filesystem risks. They do not constitute a sandbox or a comprehensive security boundary.

PatchMyMess does not restrict incoming files to particular programming languages or file extensions.

A valid patch may replace sensitive project files, configuration files, scripts, or other existing content.

## Resource safeguards

PatchMyMess limits the number of non-directory ZIP entries, their individual declared uncompressed sizes, and their combined declared uncompressed size.

These limits include entries that would otherwise be skipped.

The limits are configurable through environment variables documented in [README.md](README.md).

The safeguards do not establish comprehensive limits on disk consumption, memory usage, or execution time.

## Backups and rollback

PatchMyMess stores replaced files in timestamped directories under `_patchmymess/`, preserving their project-relative paths.

An ownership marker protects against accidental use of an unrelated directory with the same name.

Prepared backups are verified using SHA-256 before replacements are applied.

PatchMyMess attempts to reverse changes if an error occurs during application. If rollback cannot be completed, available backups are retained for manual recovery.

Rollback is not guaranteed under every failure condition.

Unexpected process termination, power loss, filesystem failures, or concurrent modifications may prevent complete recovery.

Complete preservation of filesystem metadata, ownership, access-control lists, and extended attributes is not guaranteed.

Backups may contain confidential information or credentials. Treat them with the same care as the original files.

## Archive recycling

PatchMyMess attempts to move successfully applied ZIP archives to the operating system's Trash or Recycle Bin.

It does not intentionally fall back to permanent deletion.

Recycling may fail because of operating system restrictions, unavailable utilities, permissions, or other environmental conditions.

A recycling failure does not invalidate a successfully applied patch.

Recycling is not secure erasure. Recycled archives may remain accessible until removed through the operating system.

## Temporary files and concurrent modifications

PatchMyMess uses temporary staging files and attempts to remove them when processing finishes.

Unexpected process termination, power loss, or filesystem failures may leave temporary files behind.

Avoid modifying the project or patch archive while PatchMyMess is running.

PatchMyMess does not provide a fully atomic, project-wide filesystem transaction.

## User responsibilities

Users should:

- Obtain the script from a trusted source.
- Inspect the script and verify its published checksum before installation.
- Inspect incoming patch archives before applying them.
- Preview proposed changes using `--dry-run`.
- Verify the intended project root before applying a patch.
- Protect backup directories and recycled archives containing sensitive information.
- Review the resulting changes before executing modified code.
- Maintain independent backups or version control.

A successful dry run does not guarantee successful application or establish that the proposed changes are trustworthy.

PatchMyMess is not a substitute for version control, independent backups, or code security review.

## Reporting a vulnerability

Please use GitHub's private vulnerability-reporting or security-advisory features for the PatchMyMess repository, where available, rather than posting vulnerability details publicly.

Include the affected version, operating system, a description of the issue, and reproducible steps where possible.

Do not include real credentials, confidential project files, or other sensitive information in vulnerability reports.
