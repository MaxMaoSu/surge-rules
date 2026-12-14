#!/usr/bin/env python3
"""把 mihomo 规则集转换为 Surge 规则集。

为什么不解析 .mrs：MetaCubeX/meta-rules-dat 对同一份数据同时提供 yaml 与 mrs，
yaml 是纯文本、格式稳定，不需要额外的二进制解析器。

产物直接写到 data/，和手动维护的规则集放在一起。生成文件清单记录在
data/.generated.json，构建前只清理这份清单里的文件，手动文件不会被删。
"""

from __future__ import annotations

import ipaddress
import json
import sys
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "rules.yaml"
DATA = ROOT / "data"
MANIFEST = DATA / ".generated.json"
USER_AGENT = "surge-rules-builder/1.0 (+https://github.com/MaxMaoSu/surge-rules)"
OUTPUT_KINDS = ("domain-set", "ruleset")


def fetch(url: str, attempts: int = 3) -> str:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read().decode("utf-8")
        except Exception as error:  # noqa: BLE001 - 网络错误统一重试
            last_error = error
            if attempt + 1 < attempts:
                time.sleep(2**attempt)
    raise RuntimeError(f"下载失败（重试 {attempts} 次）：{url}：{last_error}")


def load_payload(text: str, url: str) -> list[str]:
    data = yaml.safe_load(text)
    if not isinstance(data, dict) or not isinstance(data.get("payload"), list):
        raise ValueError(f"{url}：不是 mihomo rule-provider 格式（缺少 payload 列表）")
    entries = []
    for item in data["payload"]:
        value = str(item).strip()
        if value:
            entries.append(value)
    return entries


def convert_domain(entry: str) -> tuple[str | None, str]:
    """返回 (Surge 规则类型, 值)；无法转换时类型为 None，值为原因。"""
    lowered = entry.lower().rstrip(".")
    if lowered.startswith("+"):
        return "DOMAIN-SUFFIX", lowered[2:] if lowered.startswith("+.") else lowered[1:]
    if lowered.startswith("."):
        return "DOMAIN-SUFFIX", lowered[1:]
    if lowered.startswith("*."):
        return "DOMAIN-WILDCARD", lowered
    if lowered.startswith("keyword:"):
        return "DOMAIN-KEYWORD", lowered[len("keyword:") :]
    if lowered.startswith("domain:"):
        return "DOMAIN-SUFFIX", lowered[len("domain:") :]
    if lowered.startswith("full:"):
        return "DOMAIN", lowered[len("full:") :]
    if lowered.startswith("regexp:"):
        return None, "regexp 规则在 Surge 中没有对应类型"
    return "DOMAIN", lowered


def convert_ip(entry: str, no_resolve: bool) -> tuple[str | None, str]:
    try:
        network = ipaddress.ip_network(entry, strict=False)
    except ValueError:
        return None, "不是合法的 CIDR"
    rule_type = "IP-CIDR6" if network.version == 6 else "IP-CIDR"
    line = f"{rule_type},{entry}"
    if no_resolve:
        line += ",no-resolve"
    return line, ""


def domain_set_entry(rule_type: str, value: str) -> str | None:
    if rule_type == "DOMAIN":
        return value
    if rule_type == "DOMAIN-SUFFIX":
        return f".{value}"
    return None


def load_generated() -> set[str]:
    if not MANIFEST.is_file():
        return set()
    payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = payload.get("files", [])
    if not isinstance(files, list):
        raise RuntimeError(f"{MANIFEST}：files 不是列表")
    return {str(item) for item in files}


def remove_generated(files: set[str]) -> None:
    for relative in files:
        kind, _, name = relative.partition("/")
        if kind not in OUTPUT_KINDS or not name or "/" in name:
            raise RuntimeError(f"{MANIFEST}：非法路径 {relative}")
        path = DATA / relative
        if path.is_file():
            path.unlink()


def write_manifest(files: list[str]) -> None:
    MANIFEST.write_text(
        json.dumps({"files": sorted(files)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_ruleset(name: str, kind: str, url: str, no_resolve: bool, min_entries: int) -> tuple[str, int]:
    entries = load_payload(fetch(url), url)
    output_kind = "domain-set" if kind == "domain" else "ruleset"
    output_lines: set[str] = set()
    skipped: list[tuple[str, str]] = []

    for entry in entries:
        if kind == "domain":
            rule_type, value = convert_domain(entry)
            if rule_type is None:
                skipped.append((entry, value))
                continue
            if not value or any(char in value for char in " \t,/"):
                skipped.append((entry, "域名包含非法字符"))
                continue
            line = domain_set_entry(rule_type, value)
            if line is None:
                skipped.append((entry, "DOMAIN-SET 无法表达该规则类型"))
                continue
            output_lines.add(line)
        else:
            line, reason = convert_ip(entry, no_resolve)
            if line is None:
                skipped.append((entry, reason))
                continue
            output_lines.add(line)

    if len(entries) < min_entries:
        raise RuntimeError(f"{name}：上游只返回 {len(entries)} 条，低于下限 {min_entries}，疑似上游结构变化")
    if len(skipped) > max(10, len(entries) // 20):
        sample = "; ".join(f"{entry}（{reason}）" for entry, reason in skipped[:3])
        raise RuntimeError(f"{name}：跳过 {len(skipped)}/{len(entries)} 条，超过 5% 阈值：{sample}")
    if not output_lines:
        raise RuntimeError(f"{name}：转换后没有有效规则")

    target = DATA / output_kind / f"{name}.txt"
    if target.exists():
        raise RuntimeError(f"手动维护文件与转换输出重名：{output_kind}/{name}.txt")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        f"# source: {url}\n" + "\n".join(sorted(output_lines)) + "\n",
        encoding="utf-8",
    )

    for entry, reason in skipped:
        print(f"  跳过 {name}: {entry}（{reason}）", file=sys.stderr)
    return output_kind, len(output_lines)


def main() -> int:
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    upstream = config["upstream"]
    rulesets = config["rulesets"]

    DATA.mkdir(exist_ok=True)
    remove_generated(load_generated())

    generated: list[str] = []
    print(f"{'规则集':<18}{'输出':<14}{'条目数':>8}")
    for item in rulesets:
        name = item["name"]
        kind = item["kind"]
        url = item["url"].format(**upstream)
        output_kind, count = build_ruleset(
            name=name,
            kind=kind,
            url=url,
            no_resolve=bool(item.get("no_resolve", False)),
            min_entries=int(item.get("min_entries", 1)),
        )
        generated.append(f"{output_kind}/{name}.txt")
        print(f"{name:<18}{output_kind:<14}{count:>8}")

    write_manifest(generated)
    print(f"输出目录：{DATA}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:  # noqa: BLE001 - 构建失败要给出单一明确原因
        print(f"构建失败：{error}", file=sys.stderr)
        raise SystemExit(1)
