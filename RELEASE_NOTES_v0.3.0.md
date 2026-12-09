# PatchMyMess v0.3.0

**A more carefully validated and recoverable approach to applying ZIP patches.**

PatchMyMess applies project-relative ZIP patches while preserving replaced files and leaving unrelated project files untouched.

Version 0.3.0 introduces a Python-based implementation with expanded validation, resource safeguards, and recovery mechanisms.

## Highlights

- Use `pmm` or the original `patchmymess` command.
- Validate archive entries and destination paths before applying changes.
- Preview proposed changes with `--dry-run`.
- Preserve replaced files in timestamped backup directories.
- Verify prepared backups using SHA-256.
- Stage incoming files before application.
- Attempt rollback if application fails.
- Attempt to recycle ZIP archives after successful application.
- Improved Unicode and cross-platform filesystem handling.

## Resource safeguards

The default limits are:

| Parameter | Default |
|---|---:|
| Maximum non-directory ZIP entries | 5,000 |
| Maximum individual uncompressed file size | 10 MB |
| Maximum total uncompressed payload | 100 MB |

These limits can be adjusted through environment variables.

## Compatibility

PatchMyMess requires Python 3.10 or later and uses only the Python standard library.

Supported environments include:

- macOS.
- Linux.
- Windows with Git Bash and native Python.

Archive recycling uses platform-specific operating system facilities.

If archive recycling fails, PatchMyMess issues a warning without invalidating the successfully applied patch. It does not intentionally fall back to permanent deletion.

## Upgrading from earlier versions

Version 0.3.0 introduces two important changes:

- The implementation now requires Python rather than Bash alone.
- Replaced files are backed up under `_patchmymess/` instead of `old/`.

Existing `old/` directories are not migrated or removed automatically.

Follow the installation instructions in the README when replacing an earlier Bash installation.

## Usage

From the intended project root:

```bash
pmm --dry-run pmm-example.zip
pmm pmm-example.zip
```

## Working with ZipMyMess

ZipMyMess 1.4.0 automatically prunes `_patchmymess/` from subsequent source snapshots.

Both utilities remain independently usable.

## Security and recovery

**Always inspect patch archives before applying them.**

Archive validation does not establish that incoming code or configuration changes are trustworthy.

Backups and attempted rollback reduce recovery risks but do not guarantee recovery under every failure condition.

PatchMyMess is not a substitute for version control or independent backups.

Consult `SECURITY.md` for the security model and limitations.

## Verification

Verify the downloaded implementation against the published `SHA256SUMS` file before installation.

## License

MIT.
