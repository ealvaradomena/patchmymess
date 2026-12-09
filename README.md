# PatchMyMess

**Apply proposed code changes while retaining the files they replace.**

PatchMyMess is a lightweight Python utility that applies project-relative ZIP patches to a working directory. It is designed for AI-assisted development, where proposed changes are delivered as files that need to be added to or replaced within an existing project.

```bash
pmm pmm-example.zip
```

PatchMyMess validates the archive, prepares backups of existing files, applies the proposed changes, and attempts to move the successfully applied ZIP archive to the operating system's Trash or Recycle Bin.

> **CAUTION: INSPECT PATCH ARCHIVES BEFORE APPLYING THEM.**
>
> PatchMyMess validates archive structure and destination paths, but it does not determine whether proposed code changes are correct, trustworthy, or appropriate for your project. Review the contents of every patch before applying it.

## Why PatchMyMess?

AI-assisted development often involves receiving modified versions of several files distributed across a project's directory structure.

Manually replacing these files can be tedious and error-prone, particularly when changes affect multiple directories.

PatchMyMess automates this process while retaining copies of replaced files and providing safeguards against common archive and filesystem problems.

Example output:

```text
Patching your mess...
REPLACE  main.py
BACKUP   _patchmymess/20261209-090318/main.py
REPLACE  R/analysis.R
BACKUP   _patchmymess/20261209-090318/R/analysis.R
ADD      R/new.R
Patch complete.
Replaced:    2
Added:       1
Backups:     2
Skipped:     0
Recycled ZIP: /path/to/pmm-example.zip
Done.
```

The backup paths and archive location will vary with each invocation and operating system.

## How it works

PatchMyMess uses the current working directory as the project root.

A patch archive should contain files organized according to their intended locations within that project.

For example:

```text
pmm-example.zip
├── main.py
└── R/
    ├── analysis.R
    └── new.R
```

When applied from the project root, PatchMyMess:

1. Validates archive entries and destination paths.
2. Determines which files will be added or replaced.
3. Stages the incoming files on the project filesystem.
4. Creates and verifies backups of files that will be replaced.
5. Applies the changes.
6. Attempts to recycle the ZIP archive after successful application.

Files not addressed by the patch are left unchanged.

PatchMyMess replaces complete files. It does not merge individual lines, interpret Git patches, or automatically delete obsolete project files.

## Supported environments

PatchMyMess is designed for:

- macOS
- Linux
- Windows through Git Bash

The implementation uses the Python standard library. No third-party Python packages are required.

Python 3.10 and 3.13 are tested through GitHub Actions on all three operating systems.

Archive recycling uses native operating system utilities:

| Platform | Recycling mechanism |
|---|---|
| macOS | Finder through `osascript` |
| Linux | `gio trash` |
| Windows | PowerShell and Microsoft.VisualBasic |

These utilities are required for automatic recycling, not for applying the patch itself.

## Installation

Before installing PatchMyMess, check whether `patchmymess` or `pmm` is already installed or used by another application. Inspect and preserve any existing installation before replacing files or creating command links or launchers. This is particularly important when upgrading from the earlier Bash implementation.

### 1. Download and inspect the script

Download the `patchmymess` file from the Assets section of the latest GitHub release and save it to your Downloads folder.

Before installing it, open the file and read it. PatchMyMess is intentionally distributed as a plain-text Python script so its behavior is visible.

Verify its checksum using the instructions below.

### 2. Verify Python

On macOS and Linux:

```bash
python3 --version
```

On Windows Git Bash:

```bash
python --version
```

Use Python 3.10 or later. Python 3.10 and 3.13 are the versions explicitly covered by the automated test matrix.

### 3. Install the script

The following installation structure keeps one canonical Python implementation and two command names:

```text
~/bin/
├── patchmymess
└── pmm

~/lib/
└── patchmymess
```

From Bash, including Git Bash on Windows:

```bash
cd ~/Downloads
mkdir -p ~/bin ~/lib
cp patchmymess ~/lib/patchmymess
chmod +x ~/lib/patchmymess
```

### 4. Enable the commands

On macOS and Linux:

```bash
ln -s ../lib/patchmymess ~/bin/patchmymess
ln -s ../lib/patchmymess ~/bin/pmm
```

On Windows Git Bash, create a launcher:

```bash
cat > ~/bin/patchmymess <<'EOF'
#!/usr/bin/env bash
set -e
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python "$script_dir/../lib/patchmymess" "$@"
EOF

cp ~/bin/patchmymess ~/bin/pmm

chmod +x ~/bin/patchmymess ~/bin/pmm
```

Both command names invoke the same underlying Python implementation.

### 5. Configure PATH if necessary

Check whether `~/bin` is already on your PATH:

```bash
echo "$PATH"
```

If necessary, add the following line to the appropriate shell configuration file:

```bash
export PATH="$HOME/bin:$PATH"
```

| Environment | Typical configuration file |
|---|---|
| macOS with Zsh | `~/.zshrc` |
| macOS with Bash | `~/.bash_profile` |
| Linux with Bash | `~/.bashrc` |
| Windows Git Bash | `~/.bashrc` |

Ensure that your login shell loads the selected configuration file.

Avoid adding duplicate PATH entries.

### 6. Verify the installation

Open a new terminal and execute:

```bash
command -v pmm
command -v patchmymess

pmm --version
patchmymess --version
```

Both commands should report:

```text
PatchMyMess 0.3.0
```

## Usage

From the root of the project you want to modify:

```bash
pmm pmm-example.zip
```

The original command remains supported:

```bash
patchmymess pmm-example.zip
```

PatchMyMess first looks for the supplied archive path. If a relative path does not identify an existing file, it searches for that path under your Downloads directory.

An explicit absolute path can also be supplied:

```bash
pmm "$HOME/Downloads/pmm-example.zip"
```

Quote paths containing spaces.

Useful commands:

```bash
pmm --help
pmm --version
```

### Previewing changes

Use `--dry-run` to validate an archive and preview the proposed changes without modifying project files:

```bash
pmm --dry-run pmm-example.zip
```

The preview identifies files that would be added or replaced and the corresponding planned backup locations.

A dry run also checks archive integrity.

It does not create backups, apply changes, or recycle the ZIP archive.

A successful dry run does not guarantee that a subsequent application will succeed. Filesystem conditions may change between the two operations.

## Preparing patch archives

Patch archives must use project-relative paths.

For example, to replace `R/analysis.R`, the archive should contain:

```text
R/analysis.R
```

It should not contain an unnecessary enclosing project directory:

```text
my-project/R/analysis.R
```

Unless `my-project/` is actually part of the intended destination path.

PatchMyMess does not automatically remove enclosing directories.

PatchMyMess creates directories as needed to accommodate incoming files. Empty directories in the archive are not independently created in the project.

A recommended naming convention is:

```text
pmm-YYYYMMDD-HHMMSS-description.zip
```

This convention is optional. PatchMyMess does not enforce a particular archive filename.

## Backups

PatchMyMess stores replaced files in a dedicated directory at the project root:

```text
_patchmymess/
├── .patchmymess-owner
└── 20261209-090318/
    ├── main.py
    └── R/
        └── analysis.R
```

Each patch operation that replaces existing files uses a timestamped backup directory.

If the timestamped directory already exists, PatchMyMess selects a different name using a numeric suffix.

Backups preserve the original project-relative paths.

PatchMyMess verifies the contents of each prepared backup using SHA-256 before applying replacements.

The `.patchmymess-owner` marker identifies a recognized PatchMyMess backup directory. If `_patchmymess/` already exists without the expected marker, PatchMyMess refuses to proceed.

Do not manually create or modify this marker to bypass the ownership check.

Newly added files do not require backups because no original files exist.

### Restoring files

Backups are ordinary files and can be inspected or restored manually.

PatchMyMess does not currently provide a dedicated restore command.

Restoring replaced files does not automatically remove files that were added by the patch.

For Git-managed projects, consider adding the following entry to `.gitignore`:

```gitignore
/_patchmymess/
```

PatchMyMess does not modify `.gitignore` automatically.

Backup directories created by successful patch operations are retained until you explicitly remove them. Failed operations may also leave prepared backups for inspection or manual recovery. Review their contents before deleting them.

## Configuration

PatchMyMess supports optional configuration through environment variables. No configuration file is required.

### Resource safeguards

| Variable | Default |
|---|---:|
| `PATCHMYMESS_MAX_FILES` | 5,000 files |
| `PATCHMYMESS_MAX_FILE_BYTES` | 10,000,000 bytes |
| `PATCHMYMESS_MAX_TOTAL_BYTES` | 100,000,000 bytes |

These limits apply to non-directory ZIP entries and their declared uncompressed sizes, including entries that would otherwise be skipped.

If a limit is exceeded, PatchMyMess rejects the archive rather than silently applying an incomplete patch.

For example, to permit a larger patch payload:

```bash
PATCHMYMESS_MAX_TOTAL_BYTES=200000000 \
pmm pmm-example.zip
```

Values must consist of ASCII decimal digits and represent positive integers. Leading zeros are accepted.

These safeguards are not comprehensive limits on disk consumption or execution time.

## Archive and filesystem safeguards

PatchMyMess rejects several categories of unsafe or unsupported archive entries and destination paths, including:

- Absolute paths and parent-directory traversal.
- Invalid or reserved filename components.
- Duplicate and conflicting archive paths.
- Ambiguous case-insensitive or Unicode-equivalent path spellings.
- Symbolic links and unsupported filesystem objects.
- Windows reparse points, including junctions.
- Encrypted ZIP entries.
- File and directory destination conflicts.
- Attempts to overwrite the patch archive itself.
- Attempts to write into the reserved `_patchmymess/` directory.

Entries under `.git`, `__MACOSX`, or `.DS_Store` paths are skipped after applicable entry validation.

PatchMyMess rejects conflicting archive paths and ambiguous destination spellings. A uniquely matching, canonically equivalent Unicode spelling of an existing destination is permitted when supported by the filesystem.

Archives containing no applicable files are rejected.

PatchMyMess applies these safeguards independently of `.gitignore`.

It does not restrict patches to particular programming languages or source file extensions.

### File permissions

PatchMyMess attempts to preserve the permission mode of replaced files.

New files are created with a requested permission mode of `0600`, where supported by the operating system.

Complete preservation of filesystem metadata, ownership, access-control lists, and extended attributes is not guaranteed.

On Windows, read-only destination files are rejected.

## Failure handling

PatchMyMess prepares and verifies backups before applying file replacements.

If an error occurs during application, it attempts to reverse changes already made.

If rollback cannot be completed, PatchMyMess reports the failure and retains available backups for manual recovery.

Rollback is not guaranteed under every failure condition. Unexpected process termination, power loss, filesystem failures, and concurrent modifications may prevent complete recovery.

Avoid modifying the project while PatchMyMess is running.

PatchMyMess is not a substitute for version control or independent backups.

## ZIP archive recycling

After a successful patch, PatchMyMess attempts to move the original ZIP archive to the operating system's Trash or Recycle Bin.

Dry runs and failed patches do not initiate recycling.

If recycling fails, PatchMyMess issues a warning. The successfully applied patch retains its successful exit status.

Check the archive's location when this warning appears.

PatchMyMess does not intentionally fall back to permanent deletion.

## Working with ZipMyMess

PatchMyMess can be used independently or alongside ZipMyMess, a companion utility for generating compact source snapshots.

A typical AI-assisted development workflow is:

1. Generate a source snapshot using ZipMyMess.
2. Inspect the snapshot before sharing it.
3. Provide the snapshot to your AI assistant.
4. Receive and inspect a ZIP containing the proposed changes.
5. Preview the patch.
6. Apply the patch.
7. Generate an updated source snapshot.

For example:

```bash
zmm
```

After receiving and inspecting the proposed patch:

```bash
pmm --dry-run pmm-example.zip
pmm pmm-example.zip
zmm
```

ZipMyMess automatically prunes `_patchmymess/` from subsequent snapshots, preventing historical backup contents from being included.

Both tools remain independently usable. Neither requires an AI API or a connection to an AI service.

## Security and trust

PatchMyMess is deliberately simple and inspectable.

It:

- Runs entirely on your machine.
- Makes no network requests.
- Does not call an AI API.
- Does not upload anything.
- Does not execute the incoming project files.
- Validates archive entries and destination paths.
- Prepares and verifies backups before replacing files.
- Attempts rollback when application fails.
- Attempts native archive recycling only after successful application.

PatchMyMess cannot determine whether incoming code is malicious, incorrect, or otherwise unsuitable for your project.

Always inspect proposed changes before applying them.

Read [SECURITY.md](SECURITY.md) for additional security considerations.

## Verify the download

The GitHub release includes `SHA256SUMS`.

A SHA-256 checksum is a fingerprint of a file. Comparing your downloaded script's checksum with the published checksum verifies that its bytes match the release file.

macOS:

```bash
shasum -a 256 patchmymess
```

Linux and Windows Git Bash:

```bash
sha256sum patchmymess
```

Compare the resulting checksum with the value in `SHA256SUMS`.

## Updating

Download and inspect the new release script, verify its checksum, and replace the installed implementation:

```bash
cd ~/Downloads
cp patchmymess ~/lib/patchmymess
chmod +x ~/lib/patchmymess
```

Existing command links and launchers continue to reference the same implementation.

Verify both commands:

```bash
pmm --version
patchmymess --version
```

## Uninstalling

Remove the installed implementation and its command links or launchers:

```bash
rm ~/bin/pmm
rm ~/bin/patchmymess
rm ~/lib/patchmymess
```

Only remove these files if they belong to your PatchMyMess installation.

There is no need to remove `~/bin` from your PATH if other applications use it.

Uninstalling PatchMyMess does not remove project backup directories or previously applied changes.

## Tests

The GitHub Actions workflow tests PatchMyMess on Ubuntu, macOS, and Windows using Python 3.10 and 3.13.

The workflow checks Python compilation, version reporting, and regression behavior. Native Linux archive recycling is also tested.

To run the regression tests locally from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

On Windows Git Bash:

```bash
python -m unittest discover -s tests -v
```

Some filesystem-specific tests may be skipped when the necessary platform capabilities are unavailable.

## Author

Edwin Alvarado-Mena

Visit AlvaradoCSS.com | PolicyDataScience.com

## License

MIT. See [LICENSE](LICENSE).
