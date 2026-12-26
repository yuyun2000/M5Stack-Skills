#!/usr/bin/env python3
"""Produce the company Codex draft, independently of the personal distribution."""
import argparse
import json
import re
import shutil
import struct
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

from build_distribution import ROOT, NAMES, files_under, write_archive
from validate_skills import validate

SOURCE = ROOT / "submission" / "m5stack"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def contrast(a, b):
    def lum(color):
        check(re.fullmatch("#[a-fA-F0-9]{6}", color), "Invalid color")
        rgb = [v / 255 for v in bytes.fromhex(color[1:])]
        return 0.05 + sum(w * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
                          for c, w in zip(rgb, (0.2126, 0.7152, 0.0722)))
    a, b = lum(a), lum(b)
    return max(a, b) / min(a, b)


def check_listing(meta, config):
    check(meta["name"] == "m5stack" and re.fullmatch(r"\d+\.\d+\.\d+", meta["version"]), "Identity")
    check(meta["skills"] == "./skills/" and meta["mcpServers"] == "./.mcp.json", "Component paths")
    check(meta["author"]["name"] == "M5Stack", "Publisher")
    check(config["mcpServers"] == {"m5stack-docs": {
        "url": "https://mcp.m5stack.com/mcp",
        "extensions": {"com.openai": {"auth": {"type": "none"}}}
    }}, "Unexpected MCP or authentication")
    i = meta["interface"]
    for field, size in (("displayName", 30), ("shortDescription", 30), ("developerName", 80),
                        ("longDescription", 4000), ("category", 80)):
        check(i[field].strip() and len(i[field]) <= size, field)
    check(i["category"] == "Developer Tools" and i["developerName"] == "M5Stack", "Directory fields")
    for field in ("websiteURL", "privacyPolicyURL", "termsOfServiceURL", "supportURL"):
        url = urlsplit(i[field])
        check(url.scheme == "https" and url.hostname and url.username is None and
              len(i[field]) <= 1024 and (url.hostname == "m5stack.com" or
              url.hostname.endswith(".m5stack.com")), field)
    prompts = i["defaultPrompt"]
    check(0 < len(prompts) <= 3 and len(set(prompts)) == len(prompts) and
          all(p.strip() and len(p) <= 128 and "@" not in p for p in prompts), "Prompts")
    check(len(i["capabilities"]) <= 20 and all(0 < len(x) <= 120 for x in i["capabilities"]), "Capabilities")
    check(contrast(i["brandColor"], "#ffffff") >= 2 and
          contrast(i["brandColorDark"], "#212121") >= 2, "Contrast")
    check(i["logo"] == i["composerIcon"] == "./assets/plugin-icon.png", "Icons")
    icon = (ROOT / "assets/plugin-icon.png").read_bytes()
    check(len(icon) <= 5 * 1024**2 and struct.unpack(">II", icon[16:24]) == (256, 256), "Icon")
    ext = meta["extensions"]["com.openai"]
    tests = ext["review"]["test_cases"]
    check(len(tests["positive"]) == 5 and len(tests["negative"]) == 3, "Case count")
    for group, rows in tests.items():
        for row in rows:
            check(row["description"].strip() and row["prompt"].strip(), "Review cases")
            if group == "positive":
                check(row["tools_triggered"] in ("knowledge_search", "knowledge_answer") and
                      row["expected_behavior"].strip(), "Positive case")
    check(ext["publication"]["release_notes"].strip(), "Release notes")


def build(out):
    validate()
    meta = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
    check_listing(meta, json.loads((SOURCE / "mcp.json").read_text(encoding="utf-8")))
    out.mkdir(parents=True, exist_ok=True)
    version = meta["version"]
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        items = {".codex-plugin/plugin.json": SOURCE / "plugin.json", ".mcp.json": SOURCE / "mcp.json",
                 "README.md": SOURCE / "README.md"}
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md", "skills-lock.json", "assets/plugin-icon.png"):
            items[name] = ROOT / name
        for folder in [ROOT / "licenses", *(ROOT / "skills" / n for n in NAMES)]:
            for p in files_under(folder):
                items[p.relative_to(ROOT).as_posix()] = p
        check(len(items) <= 5000 and sum(p.stat().st_size for p in items.values()) <= 512 * 1024**2, "Archive size")
        check(len({unicodedata.normalize("NFC", p).casefold() for p in items}) == len(items), "Path collision")
        for key, src in items.items():
            check(src.is_file() and not src.is_symlink() and len(Path(key).parts) <= 19 and
                  src.stat().st_size <= 100 * 1024**2, key)
            # The bundled network tutorials use private IPv4 addresses in sample code.
            if not key.startswith("skills/uiflow2-coder/docs/"):
                check(not re.search(rb"192\.168\.\d+\.", src.read_bytes()), key)
            if key not in ("skills/uiflow2-coder/docs/system/m5ble.md",
                           "skills/uiflow2-coder/docs/system/bleuart.md"):
                check(not re.search(rb"(?i:[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})",
                                    src.read_bytes()), key)
            check(not re.search(rb"X-WebBurner-Agent-Token|/Users/|192\.168\.20\.|yuyun2000|"
                                rb"-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY", src.read_bytes()), key)
            dst = stage / key
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
        summary = write_archive(out / f"m5stack-{version}.zip", "m5stack",
                                [stage / key for key in items], stage)
        check((out / summary["file"]).stat().st_size <= 100_000_000, "Compressed size")
        (out / "SHA256SUMS.txt").write_text(
            f"{summary['sha256']}  {summary['file']}\n", encoding="utf-8")
        print(json.dumps(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    build(parser.parse_args().output_dir.resolve())
