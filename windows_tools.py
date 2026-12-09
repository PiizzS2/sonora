"""Install pinned Windows media tools for the current Sonora user."""

import hashlib
import os
import platform
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile


BUILDS = (
    (
        "MPV",
        "mpv",
        "https://github.com/mpv-player/mpv/releases/download/v0.42.0/mpv-v0.42.0-x86_64-pc-windows-msvc.zip",
        "8dd69cbab079086765fa5d873c09513b2834b85d146c1301718a757e8c0595ef",
        ("mpv.exe", "vulkan-1.dll"),
    ),
    (
        "FFmpeg",
        "ffmpeg",
        "https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.1-essentials_build.zip",
        "b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd",
        (
            "ffmpeg-9.1-essentials_build/bin/ffmpeg.exe",
            "ffmpeg-9.1-essentials_build/bin/ffprobe.exe",
            "ffmpeg-9.1-essentials_build/LICENSE",
        ),
    ),
)


def tools_root():
    local = os.environ.get("LOCALAPPDATA")
    return (Path(local) if local else Path.home() / "AppData" / "Local") / "Sonora" / "tools"


def configure_path():
    root = tools_root()
    paths = []
    for _, folder, _, _, members in BUILDS:
        location = root / folder
        if all((location / PurePosixPath(member).name).is_file() for member in members):
            paths.append(str(location))
    if paths:
        os.environ["PATH"] = os.pathsep.join([*paths, os.environ.get("PATH", "")])


def install_archive(location, url, expected_digest, members):
    location.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sonora-tools-", dir=location.parent) as temp:
        temp_dir = Path(temp)
        downloaded = temp_dir / "download.zip"
        request = Request(url, headers={"User-Agent": "Sonora Windows installer"})
        with urlopen(request, timeout=60) as response, downloaded.open("wb") as archive_file:
            shutil.copyfileobj(response, archive_file, length=1024 * 1024)
        with downloaded.open("rb") as archive_file:
            digest = hashlib.file_digest(archive_file, "sha256").hexdigest()
        if digest != expected_digest:
            raise ValueError(f"SHA-256 verification failed for {location.name}.")

        names = []
        with ZipFile(downloaded) as archive:
            for member in members:
                # Extract only the expected files and never use ZIP paths as output paths.
                name = PurePosixPath(member).name
                with archive.open(member) as source, (temp_dir / name).open("wb") as target:
                    shutil.copyfileobj(source, target, length=1024 * 1024)
                names.append(name)
        location.mkdir(exist_ok=True)
        for name in names:
            (temp_dir / name).replace(location / name)


def main():
    if os.name != "nt":
        sys.exit("This installer is for Windows.")
    configure_path()
    arch = (os.environ.get("PROCESSOR_ARCHITEW6432") or platform.machine()).lower()
    for label, folder, url, digest, members in BUILDS:
        executables = [PurePosixPath(member).name for member in members if member.endswith(".exe")]
        if all(shutil.which(executable) for executable in executables):
            continue
        if arch not in {"amd64", "x86_64", "arm64", "aarch64"}:
            sys.exit(f"Add {label} to PATH. Automatic downloads require 64-bit Windows.")
        print(f"Downloading {label} for Sonora...", flush=True)
        try:
            install_archive(tools_root() / folder, url, digest, members)
        except (OSError, ValueError, BadZipFile, KeyError) as error:
            sys.exit(f"Could not install {label}: {error}")
        print(f"{label} is ready.", flush=True)


if __name__ == "__main__":
    main()
