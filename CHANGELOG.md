# Changelog

Notable changes to PatchMyMess are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.3.0] — Pending release

### Added

- Support for the short command `pmm` alongside `patchmymess`.
- Expanded archive-entry and destination-path validation before patch application.
- Configurable file count, individual file size, and total uncompressed payload limits.
- Detection of duplicate, conflicting, and ambiguous destination paths.
- Expanded validation of unsafe filenames and filesystem objects.
- Timestamped backup directories with an ownership marker.
- SHA-256 verification of prepared backups.
- Temporary staging of incoming files before application.
- Attempted rollback following application failures.
- Preservation of existing file permission modes where supported.
- Automated regression tests and cross-platform continuous integration.
- Installation, updating, removal, and security documentation.

### Changed

- Reimplemented PatchMyMess using the Python standard library.
- Replaced the project-root `old/` backup convention with `_patchmymess/`.
- Expanded dry-run validation, including archive integrity checks.
- Standardized patch planning and application summaries.
- Revised platform-specific archive recycling mechanisms.
- Adopted platform-specific installation links and launchers.

### Fixed

- Unicode path and console output handling.
- Detection of case-insensitive and Unicode-normalized path conflicts.
- Windows-specific filesystem compatibility issues.
- macOS Finder recycling behavior.

## [0.2.2] — Historical local version

Documented capabilities of the previous Bash implementation:

- Application of project-relative ZIP patches.
- Addition of new files and replacement of existing files.
- Backup of replaced files under the project-root `old/` directory.
- Dry-run mode.
- Basic unsafe-path rejection.
- Exclusion of common archive metadata and Git internals.
- Archive lookup in the Downloads directory.
- Operating system Trash or Recycle Bin integration.

## Historical coverage

This changelog records documented milestones. It does not attempt to reconstruct undocumented intermediate versions or release dates.
