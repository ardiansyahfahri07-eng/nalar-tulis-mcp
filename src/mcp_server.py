"""Dua MCP tools lokal; HTTP hanya loopback secara default."""

import argparse
import sys

from mcp.server.fastmcp import FastMCP
from pydantic import ValidationError

from src.auditor_id import audit_draf_indonesia as audit_lokal, muat_aturan
from src.schema_proposisi import KoleksiProposisi, UnitProposisi

mcp = FastMCP("nalar-tulis-mcp", host="127.0.0.1", port=8000, log_level="ERROR")


@mcp.tool()
def validasi_kerangka_proposisi(proposisi: list[UnitProposisi]) -> dict:
    """Validasi keterlacakan, kekuatan klaim, dan susunan proposisi; tanpa verifikasi DOI/PMID."""
    try:
        if len(proposisi) > muat_aturan()["ambang"]["maksimal_proposisi"]:
            raise ValueError("Jumlah proposisi melampaui batas")
        result = KoleksiProposisi(proposisi=proposisi).diagnostik(muat_aturan()["versi_aturan"])
        return result.model_dump(mode="json")
    except (ValueError, ValidationError):
        return {"error": "Input proposisi tidak valid atau melampaui batas; periksa urutan, field wajib, dan desain studi."}


@mcp.tool()
def audit_draf_indonesia(draf_markdown: str, fakta_mentah_terpisah: list[str] | None = None,
                         aktifkan_overlap: bool = False) -> dict:
    """Audit draf naratif lokal; temuan editorial perlu tinjauan manusia."""
    try:
        return audit_lokal(draf_markdown, fakta_mentah_terpisah, aktifkan_overlap).model_dump(mode="json")
    except (ValueError, ValidationError):
        return {"error": "Input audit tidak valid atau melampaui batas; periksa draf dan panjang fakta."}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Server MCP nalar-tulis")
    parser.add_argument("--transport", choices=("stdio", "http", "streamable-http"), default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--path", default="/mcp")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535 or not args.path.startswith("/") or args.path.startswith("//"):
        parser.error("port harus 1–65535; path harus dimulai / tunggal")
    if args.transport == "stdio" and (args.host != "127.0.0.1" or args.port != 8000 or args.path != "/mcp"):
        parser.error("host, port, dan path hanya berlaku untuk HTTP")
    if args.transport != "stdio" and args.host not in {"127.0.0.1", "localhost", "::1"}:
        parser.error("HTTP publik memerlukan gateway autentikasi/TLS; CLI ini hanya loopback")
    if args.transport != "stdio":
        # FastMCP 1.30 menerima 'streamable-http', bukan alias 'http'.
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.settings.streamable_http_path = args.path
    try:
        mcp.run(transport="stdio" if args.transport == "stdio" else "streamable-http")
    except OSError:
        print("Gagal membuka transport; periksa port/akses lokal.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
