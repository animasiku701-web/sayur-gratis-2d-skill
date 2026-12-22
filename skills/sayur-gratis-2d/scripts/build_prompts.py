from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ClipSpec:
    index: int
    duration_sec: int
    beat: str
    focus_chars: str
    action: str
    sign_text: str
    voiceover: str


DEFAULT_CLIPS: list[ClipSpec] = [
    ClipSpec(
        1,
        8,
        "Hook gang pagi",
        "Tukang sayur, Udin",
        "Gerobak berhenti di gang sempit; warga mulai menoleh.",
        "SAYUR GRATIS",
        "Tukang Sayur: 'Sayur, sayur... baca dulu papannya, ya!' Udin: 'Hah? Gratis?!'",
    ),
    ClipSpec(
        2,
        8,
        "Kedatangan kilat",
        "Bu Tejo",
        "Bu Tejo muncul dari balik tikungan dengan kecepatan komikal.",
        "SAYUR GRATIS",
        "Bu Tejo: 'Minggir semua! Kangkung gratisan harus diamankan demi kesejahteraan dapur!'",
    ),
    ClipSpec(
        3,
        8,
        "Aksi kangkung",
        "Bu Tejo, Pak Kumis",
        "Perebutan ikatan kangkung paling segar di atas gerobak.",
        "SAYUR GRATIS",
        "Pak Kumis: 'Saya duluan yang lihat, Bu!' Bu Tejo: 'Tangan saya yang duluan nyentuh, Pak!'",
    ),
    ClipSpec(
        4,
        8,
        "Negosiasi kocak",
        "Pak Kumis, Tukang sayur",
        "Pak Kumis menawar porsi ekstra sambil mengelus kumis.",
        "SAYUR GRATIS",
        "Pak Kumis: 'Mas, kalau ambil lima ikat dapat bonus senyum nggak?'",
    ),
    ClipSpec(
        5,
        8,
        "Kekacauan memuncak",
        "Bu Tejo, Pak Kumis, Udin",
        "Semua berebut sudut terbaik di depan gerobak.",
        "SAYUR GRATIS",
        "Udin: 'Waduh, rebutan kangkung udah kayak final turnamen RT!'",
    ),
    ClipSpec(
        6,
        8,
        "Jeda sunyi",
        "Udin, Tukang sayur",
        "Tukang sayur mengangkat tangan pelan dan membalik papan.",
        "GRATIS LIHAT SAJA",
        "Tukang Sayur: 'Tenang, Bapak-Ibu... ini bagian belakang papannya.'",
    ),
    ClipSpec(
        7,
        8,
        "Zoom reaksi",
        "Bu Tejo, Pak Kumis",
        "Close-up wajah membeku membaca tulisan baru di papan.",
        "GRATIS LIHAT SAJA",
        "Bu Tejo: '...Gratis lihat saja?!' Pak Kumis: 'Kumis saya langsung lemes.'",
    ),
    ClipSpec(
        8,
        8,
        "Outro punchline",
        "Udin, Bu Tejo, Pak Kumis, Tukang sayur",
        "Udin nyengir; warga bubar pelan dengan ekspresi pasrah.",
        "GRATIS LIHAT SAJA",
        "Udin: 'Lumayan lah, mata kenyang, dompet tetap aman.'",
    ),
]


CHARACTER_SNIPPETS: dict[str, str] = {
    "Bu Tejo": "Bu Tejo (ibu paruh baya sanggul rapi, daster bunga cerah, ekspresi komikal)",
    "Pak Kumis": "Pak Kumis (pria kumis tebal melengkung, kaus kerah santai, gestur dramatis)",
    "Udin": "Udin (pemuda gang kurus, kaus oblong pudar, ekspresi deadpan/cengengesan)",
    "Tukang sayur": "Tukang sayur (penjual gerobak tenang, handuk di leher, celemek sederhana)",
}


def format_characters(focus_chars: str) -> str:
    parts = [c.strip() for c in focus_chars.split(",")]
    return "; ".join(CHARACTER_SNIPPETS.get(name, name) for name in parts)


def build_prompt(clip: ClipSpec, bible_summary: str) -> str:
    cast_line = format_characters(clip.focus_chars)
    return (
        f"Animasi 2D vertikal 9:16, durasi {clip.duration_sec} detik, gaya komedi gang kampung Indonesia. "
        f"Acuan: {bible_summary}. "
        f"Tokoh aktif: {cast_line}. "
        f"Adegan ({clip.beat}): {clip.action} "
        f"Teks jelas pada papan gerobak: '{clip.sign_text}'. "
        f"Garis tegas, warna cerah siang hari, gerak ekspresif, tanpa watermark."
    )


def write_json(rows: list[dict], out_path: Path) -> None:
    out_path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(rows: list[dict], out_path: Path) -> None:
    fieldnames = ["clip", "duration_sec", "beat", "sign_text", "voiceover", "prompt"]
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_txt(rows: list[dict], out_path: Path) -> None:
    blocks: list[str] = []
    for r in rows:
        blocks.append(
            f"=== KLIP {r['clip']} ({r['duration_sec']}s) — {r['beat']} ===\n"
            f"Papan     : {r['sign_text']}\n"
            f"Voiceover : {r['voiceover']}\n"
            f"Prompt    : {r['prompt']}\n"
        )
    out_path.write_text("\n".join(blocks).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Rakit prompt klip 9:16 untuk Sayur Gratis!")
    parser.add_argument(
        "--bible",
        type=Path,
        default=Path("keterampilan/sayur-gratis-2d/referensi/cast-bible.md"),
        help="Path ke cast-bible.md (opsional untuk validasi keberadaan)",
    )
    parser.add_argument(
        "--format",
        choices=["json", "csv", "txt", "all"],
        default="json",
        help="Format ekspor: json, csv, txt, atau all",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Folder tujuan file output",
    )
    parser.add_argument(
        "--basename",
        type=str,
        default="sayur-gratis-prompts",
        help="Nama dasar file tanpa ekstensi",
    )
    args = parser.parse_args()

    bible_summary = (
        "konsistensi karakter Bu Tejo, Pak Kumis, Udin, tukang sayur; papan akhir GRATIS LIHAT SAJA"
    )
    if args.bible.exists():
        _ = args.bible.read_text(encoding="utf-8")

    rows = [
        {
            "clip": clip.index,
            "duration_sec": clip.duration_sec,
            "beat": clip.beat,
            "sign_text": clip.sign_text,
            "voiceover": clip.voiceover,
            "prompt": build_prompt(clip, bible_summary),
        }
        for clip in DEFAULT_CLIPS
    ]

    args.output_dir.mkdir(parents=True, exist_ok=True)
    targets = ["json", "csv", "txt"] if args.format == "all" else [args.format]

    for fmt in targets:
        out_path = args.output_dir / f"{args.basename}.{fmt}"
        if fmt == "json":
            write_json(rows, out_path)
        elif fmt == "csv":
            write_csv(rows, out_path)
        elif fmt == "txt":
            write_txt(rows, out_path)
        print(f"Berhasil membuat {len(rows)} klip -> {out_path}")


if __name__ == "__main__":
    main()
