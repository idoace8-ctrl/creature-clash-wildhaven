#!/usr/bin/env python3
"""Safe discovery of creature assets in the repository and Foundation ZIPs."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import zipfile
from typing import Iterator


CREATURE_DIRS = (
    "assets/creatures",
    "models/creatures",
    "public/assets/creatures",
    "public/models/creatures",
)
FOUNDATION_ARCHIVE_PATTERN = "CREATURE_CLASH_WILDHAVEN_Foundation_*.zip"
SUPPORTED_EXTENSIONS = {".glb", ".gltf"}
MAX_ARCHIVE_FILES = 10_000
MAX_ARCHIVE_UNPACKED_BYTES = 512 * 1024 * 1024


@dataclass(frozen=True)
class CreatureAsset:
    path: Path
    source: str
    relative_path: str
    archive_name: str | None = None


@dataclass(frozen=True)
class ArchiveInfo:
    file: str
    size_bytes: int
    extracted_file_count: int
    extracted_bytes: int


@dataclass(frozen=True)
class AssetDiscovery:
    assets: tuple[CreatureAsset, ...]
    archives: tuple[ArchiveInfo, ...]
    archive_errors: tuple[dict[str, str], ...]
    candidate_count: int
    duplicate_count: int


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_archive_safely(archive_path: Path, destination: Path) -> ArchiveInfo:
    """Extract a project ZIP while rejecting traversal, symlinks and ZIP bombs."""
    archive_path = Path(archive_path)
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)

    file_count = 0
    unpacked_bytes = 0
    with zipfile.ZipFile(archive_path) as archive:
        members = archive.infolist()
        if len(members) > MAX_ARCHIVE_FILES:
            raise ValueError(
                f"Archive contains too many entries ({len(members)} > {MAX_ARCHIVE_FILES})"
            )

        for member in members:
            # ZIP paths use forward slashes. Normalize backslashes too, so a
            # Windows-style traversal cannot become a harmless-looking name.
            member_name = member.filename.replace("\\", "/")
            relative = PurePosixPath(member_name)
            if (
                not member_name
                or relative.is_absolute()
                or ".." in relative.parts
                or (relative.parts and relative.parts[0].endswith(":"))
            ):
                raise ValueError(f"Unsafe path in archive: {member.filename!r}")

            target = (destination / Path(*relative.parts)).resolve()
            if not target.is_relative_to(destination):
                raise ValueError(f"Archive path escapes extraction directory: {member.filename!r}")

            unix_mode = (member.external_attr >> 16) & 0o170000
            if unix_mode == stat.S_IFLNK:
                raise ValueError(f"Symbolic links are not allowed in project archives: {member.filename!r}")

            if member.is_dir() or member_name.endswith("/"):
                target.mkdir(parents=True, exist_ok=True)
                continue

            file_count += 1
            if file_count > MAX_ARCHIVE_FILES:
                raise ValueError(f"Archive contains too many files ({file_count})")
            if unpacked_bytes > MAX_ARCHIVE_UNPACKED_BYTES:
                raise ValueError(
                    "Archive expands beyond the configured 512 MiB safety limit"
                )

            target.parent.mkdir(parents=True, exist_ok=True)
            # Enforce the limit against bytes actually decompressed, not only
            # ZIP header metadata, which can be malformed or intentionally false.
            actual_member_bytes = 0
            with archive.open(member, "r") as source, target.open("wb") as output:
                while chunk := source.read(1024 * 1024):
                    actual_member_bytes += len(chunk)
                    unpacked_bytes += len(chunk)
                    if unpacked_bytes > MAX_ARCHIVE_UNPACKED_BYTES:
                        raise ValueError(
                            "Archive expands beyond the configured 512 MiB safety limit"
                        )
                    output.write(chunk)
            if actual_member_bytes != member.file_size:
                raise ValueError(
                    f"ZIP size mismatch for {member.filename!r}: "
                    f"expected {member.file_size}, read {actual_member_bytes}"
                )

    return ArchiveInfo(
        file=archive_path.name,
        size_bytes=archive_path.stat().st_size,
        extracted_file_count=file_count,
        extracted_bytes=unpacked_bytes,
    )


def _candidate_creature_folders(source_root: Path, relative_folder: str) -> Iterator[Path]:
    relative_parts = Path(relative_folder).parts
    direct = source_root.joinpath(*relative_parts)
    if direct.is_dir():
        yield direct

    # Foundation ZIPs contain a wrapping project directory. Match the entire
    # suffix so we do not accidentally scan unrelated folders named creatures.
    for candidate in source_root.rglob(relative_parts[-1]):
        if not candidate.is_dir() or candidate == direct:
            continue
        if tuple(candidate.parts[-len(relative_parts):]) == relative_parts:
            yield candidate


@contextmanager
def discover_creature_assets(project_root: Path | str) -> Iterator[AssetDiscovery]:
    """Find distinct GLB/GLTF assets; keep extracted ZIP files alive while yielded."""
    root = Path(project_root).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Project root does not exist: {root}")

    with tempfile.TemporaryDirectory(prefix="wildhaven-asset-sources-") as temporary:
        temporary_root = Path(temporary)
        source_roots: list[tuple[Path, str, str | None]] = [(root, "repository", None)]
        archive_infos: list[ArchiveInfo] = []
        archive_errors: list[dict[str, str]] = []

        archives = sorted(root.glob(FOUNDATION_ARCHIVE_PATTERN))
        for index, archive_path in enumerate(archives):
            extracted_root = temporary_root / f"foundation_{index}"
            try:
                info = extract_archive_safely(archive_path, extracted_root)
            except (OSError, ValueError, zipfile.BadZipFile) as exc:
                # Never scan files extracted before a later invalid ZIP entry.
                shutil.rmtree(extracted_root, ignore_errors=True)
                archive_errors.append({"file": archive_path.name, "error": str(exc)})
                continue
            archive_infos.append(info)
            source_roots.append((extracted_root, "foundation_archive", archive_path.name))

        assets: list[CreatureAsset] = []
        seen_hashes: set[str] = set()
        candidate_count = 0
        duplicate_count = 0
        seen_paths: set[Path] = set()

        # Direct repository assets take precedence over archived copies. Within
        # each source, canonical assets/ paths precede public/ deployment copies.
        for source_root, source_kind, archive_name in source_roots:
            for relative_folder in CREATURE_DIRS:
                for folder in _candidate_creature_folders(source_root, relative_folder):
                    for path in sorted(folder.rglob("*")):
                        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                            continue
                        resolved_path = path.resolve()
                        if resolved_path in seen_paths:
                            continue
                        seen_paths.add(resolved_path)
                        candidate_count += 1
                        fingerprint = _sha256(path)
                        if fingerprint in seen_hashes:
                            duplicate_count += 1
                            continue
                        seen_hashes.add(fingerprint)
                        assets.append(
                            CreatureAsset(
                                path=path,
                                source=source_kind,
                                relative_path=path.relative_to(source_root).as_posix(),
                                archive_name=archive_name,
                            )
                        )

        yield AssetDiscovery(
            assets=tuple(assets),
            archives=tuple(archive_infos),
            archive_errors=tuple(archive_errors),
            candidate_count=candidate_count,
            duplicate_count=duplicate_count,
        )
