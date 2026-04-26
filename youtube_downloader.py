#!/usr/bin/env python3
"""YouTube Video Downloader CLI"""

import argparse
import sys
from pathlib import Path

import yt_dlp


def create_parser():
    parser = argparse.ArgumentParser(
        description="Download videos from YouTube",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Comandos disponibles")

    # Download command
    download_parser = subparsers.add_parser("download", help="Descargar un video")
    download_parser.add_argument("url", help="YouTube video URL o ID")
    download_parser.add_argument("-o", "--output", default="%(title)s.%(ext)s", help="Nombre del archivo")
    download_parser.add_argument("-q", "--quality", default="best", help="Calidad del video")
    download_parser.add_argument("--audio-only", action="store_true", help="Solo audio (MP3)")
    download_parser.add_argument("-d", "--directory", default=".", help="Directorio de salida")
    download_parser.add_argument("--no-tv-client", action="store_true", help="Usar cliente web en vez de tv")

    # Info command
    info_parser = subparsers.add_parser("info", help="Ver resoluciones disponibles de un video")
    info_parser.add_argument("url", help="YouTube video URL o ID")
    info_parser.add_argument("--no-download", action="store_true", help="Solo mostrar info, no descargar")

    return parser


def get_video_info(url, use_default_client=True):
    """Obtiene información del video incluyendo resoluciones disponibles."""
    ydl_opts = {
        "quiet": True,
        "noplaylist": True,
        "extractor_args": {"youtube": {"player_client": ["default"]}} if use_default_client else {},
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(url, download=False)


def print_resolutions(info):
    """Muestra las resoluciones disponibles de un video."""
    title = info.get("title", "Unknown")
    duration = info.get("duration", 0)
    formats = info.get("formats", [])

    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(f"Duración: {int(duration // 60)}:{int(duration % 60):02d}")

    # Agrupar por resolución
    resolutions = {}
    for f in formats:
        height = f.get("height")
        if height:
            ext = f.get("ext", "unknown")
            fps = f.get("fps", "unknown")
            filesize = f.get("filesize") or f.get("filesize_approx")
            if height not in resolutions:
                resolutions[height] = []
            resolutions[height].append({"ext": ext, "fps": fps, "filesize": filesize})

    print(f"\nResoluciones disponibles:")
    print("-" * 40)

    for height in sorted(resolutions.keys(), reverse=True):
        fps_info = list(set(str(f["fps"]) for f in resolutions[height]))
        exts = list(set(f["ext"] for f in resolutions[height]))
        fps_str = ", ".join(sorted(fps_info)) if len(fps_info) <= 3 else f"{len(fps_info)} fps"
        print(f"  {height}p - {', '.join(sorted(exts))} ({fps_str})")

    print(f"\nUse: python youtube_downloader.py download <url> -q <resolución>p")


def main():
    parser = create_parser()
    args = parser.parse_args()

    if args.command == "info":
        print(f"Obteniendo información de: {args.url}")
        try:
            info = get_video_info(args.url)
            print_resolutions(info)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        return

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    # Download command
    output_dir = Path(args.directory)
    output_dir.mkdir(parents=True, exist_ok=True)

    use_tv = getattr(args, "no_tv_client", False)
    player_client = ["default"] if not use_tv else ["tv"]

    ydl_opts = {
        "outtmpl": str(output_dir / args.output),
        "format": "best" if args.audio_only else f"bestvideo[height<={args.quality.rstrip('p')}]+bestaudio/best",
        "extractor_args": {"youtube": {"player_client": player_client}},
    }

    if args.audio_only:
        ydl_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })

    try:
        print(f"Descargando: {args.url}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(args.url, download=True)
            filename = ydl.prepare_filename(info)
            print(f"Guardado en: {filename}")
    except yt_dlp.utils.DownloadError as e:
        print(f"Error al descargar: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error inesperado: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()