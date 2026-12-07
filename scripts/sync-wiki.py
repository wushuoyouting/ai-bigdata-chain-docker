#!/usr/bin/env python3
"""把 0-01-code-wiki 同步到 GitHub Wiki。"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "0-01-code-wiki"
WIKI_URL = "https://github.com/wushuoyouting/ai-bigdata-chain-docker.wiki.git"
LINK_RE = re.compile(r"\]\(([^)\s]+)(#[^)]*)?\)")


def flat_name(rel: Path) -> str:
    if rel.as_posix() == "README.md":
        return "Home"
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "README":
        parts = parts[:-1]
    return "-".join(parts)


def build_pages() -> dict[Path, str]:
    pages: dict[Path, str] = {}
    mapping: dict[Path, str] = {}
    for src in sorted(SOURCE.rglob("*.md")):
        rel = src.relative_to(SOURCE)
        mapping[rel] = flat_name(rel)

    def resolve_target(src: Path, target: str) -> str | None:
        base = (src.parent / target).resolve()
        if not target.endswith(".md"):
            index = base / "README.md"
            if index.is_file():
                base = index
            elif (base.parent / (base.name + ".md")).is_file():
                base = base.parent / (base.name + ".md")
            elif base.is_dir():
                return flat_name(Path(target.rstrip("/")))
            else:
                return None
        try:
            dep = base.relative_to(SOURCE.resolve())
        except ValueError:
            return None
        return mapping.get(dep)

    for src in sorted(SOURCE.rglob("*.md")):
        rel = src.relative_to(SOURCE)
        text = src.read_text(encoding="utf-8")

        def repl(match: re.Match[str]) -> str:
            target = match.group(1)
            anchor = match.group(2) or ""
            if target.startswith(("http://", "https://", "mailto:", "#")):
                return match.group(0)
            name = resolve_target(src, target)
            if name is None:
                return match.group(0)
            return f"]({name}{anchor})"

        pages[rel] = LINK_RE.sub(repl, text)

    if (SOURCE / "components").is_dir() and not (SOURCE / "components/README.md").is_file():
        lines = ["# 组件目录", ""]
        for rel in sorted(pages):
            if rel.parent == Path("components"):
                lines.append(f"- [{rel.stem}]({flat_name(rel)})")
        pages[Path("components/README.md")] = "\n".join(lines) + "\n"
        mapping[Path("components/README.md")] = "components"

    sidebar = []
    groups = {
        "总览": [r for r in pages if r.parent == Path(".")],
        "组件": [r for r in pages if r.parent == Path("components")],
        "附录": [r for r in pages if r.parent == Path("appendix")],
    }
    for title, items in groups.items():
        if not items:
            continue
        sidebar.append(f"## {title}")
        sidebar.append("")
        for rel in sorted(items, key=lambda p: (p.name != "README.md", p.name)):
            name = flat_name(rel)
            if name == "Home":
                label = "项目说明"
            elif rel.name == "README.md":
                label = "组件目录" if title == "组件" else "附录说明"
            else:
                label = rel.stem
            sidebar.append(f"- [{label}]({name})")
        sidebar.append("")

    out: dict[Path, str] = {}
    for rel, text in pages.items():
        out[Path(flat_name(rel) + ".md")] = text
    out[Path("_Sidebar.md")] = "\n".join(sidebar).rstrip() + "\n"
    return out


def write_pages(target: Path, pages: dict[Path, str]) -> None:
    for old in target.glob("*.md"):
        old.unlink()
    for child in target.iterdir():
        if child.is_dir() and child.name != ".git":
            shutil.rmtree(child)
    for rel, text in pages.items():
        (target / rel).write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="同步 code-wiki 到 GitHub Wiki")
    parser.add_argument("--dry-run", action="store_true", help="只生成页面，不推送")
    parser.add_argument("--wiki-url", default=WIKI_URL, help="Wiki 仓库地址")
    args = parser.parse_args()

    if not SOURCE.is_dir():
        print(f"目录不存在: {SOURCE}", file=sys.stderr)
        return 1

    pages = build_pages()
    print(f"生成 {len(pages)} 个页面")

    if args.dry_run:
        with tempfile.TemporaryDirectory() as tmp:
            write_pages(Path(tmp), pages)
            for name in sorted(p.name for p in Path(tmp).iterdir()):
                print(name)
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        wiki = Path(tmp) / "wiki"
        clone = subprocess.run(
            ["git", "clone", "--depth", "1", args.wiki_url, str(wiki)],
            text=True,
            capture_output=True,
        )
        if clone.returncode != 0:
            print(clone.stderr.strip(), file=sys.stderr)
            print("Wiki 仓库不存在。先在网页创建 Home 页并保存，再重试。", file=sys.stderr)
            return 1

        write_pages(wiki, pages)
        subprocess.run(["git", "add", "-A"], cwd=wiki, check=True)
        changed = subprocess.run(
            ["git", "diff", "--cached", "--quiet"], cwd=wiki
        ).returncode
        if changed == 0:
            print("Wiki 内容无变化")
            return 0
        subprocess.run(
            ["git", "commit", "-m", "docs: 同步 code-wiki"],
            cwd=wiki,
            check=True,
        )
        subprocess.run(["git", "push", "origin", "HEAD"], cwd=wiki, check=True)
        print("Wiki 同步完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
