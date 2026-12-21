#!/usr/bin/env python3
"""Analisis statis APK Yeetalk (com.imback.yeetalk).

Membaca hasil apktool (manifest/resources), DEX, native library, dan output
jadx (opsional) lalu menulis laporan terstruktur ke reports/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"

URL_RE = re.compile(rb'(?:https?|wss?)://[^\x00-\x20"\'<>\\\x7f{}|^`]{3,400}')
PRINTABLE_RE = re.compile(rb'[ -~]{6,}')
FIREBASE_KEYS = {
    "google_api_key",
    "google_app_id",
    "gcm_defaultSenderId",
    "project_id",
    "firebase_database_url",
    "google_storage_bucket",
    "google_crash_reporting_api_key",
    "default_web_client_id",
}
SECRET_PATTERNS = [
    ("google_api_key", re.compile(r"AIza[0-9A-Za-z_\-]{35}")),
    ("aws_access_key_id", re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}")),
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("slack_token", re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}")),
    ("jwt", re.compile(r"eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}")),
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
]
NAMED_SECRET_RE = re.compile(
    r"(?i)(api[_-]?key|app[_-]?(?:secret|key)|client[_-]?secret|secret[_-]?key|"
    r"access[_-]?key|signing[_-]?key|sign[_-]?key|aes[_-]?key|encrypt(?:ion)?[_-]?key|"
    r"hmac[_-]?key|iv|salt|token|password|passwd)\s*[\"']?\s*[:=]\s*[\"']([^\"'\s]{6,200})[\"']"
)
RETROFIT_RE = re.compile(r'@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\(\s*(?:value\s*=\s*)?"([^"]*)"')
HEADERS_RE = re.compile(r'@Headers\(\s*(?:value\s*=\s*)?\{(.*?)\}\s*\)', re.S)
BASE_URL_RE = re.compile(r'(?:baseUrl|BASE_URL|base_url)\s*[=:]\s*"([^"]+)"')
PACKAGE_HINTS = {
    "io.agora": "Agora RTC",
    "im.zego": "Zego RTC",
    "com.tencent.imsdk": "Tencent IM SDK",
    "com.tencent.liteav": "Tencent LiteAV/TRTC",
    "com.tencent.bugly": "Tencent Bugly",
    "com.tencent.mmkv": "Tencent MMKV",
    "com.google.firebase": "Firebase",
    "com.google.mlkit": "ML Kit",
    "com.google.protobuf": "Protobuf",
    "com.facebook.ads": "Meta Audience Network",
    "io.flutter": "Flutter",
    "com.tencent.mm.opensdk": "WeChat SDK",
    "com.alipay": "Alipay SDK",
}
SO_HINTS = {
    "libagora": "Agora RTC",
    "libzego": "Zego RTC",
    "libimsdk": "Tencent IM SDK",
    "libliteavsdk": "Tencent LiteAV/TRTC",
    "libflutter": "Flutter engine",
    "libapp.so": "Dart AOT (Flutter app)",
    "libbugly": "Tencent Bugly",
    "libmmkv": "Tencent MMKV",
    "libcrashlytics": "Firebase Crashlytics",
    "liblanguage_id": "ML Kit Language ID",
    "libffmpeg": "FFmpeg",
    "libprotobuf": "Protobuf",
}
HOST_RE = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$")
IPV4_RE = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}$")
ID_KEY_RE = re.compile(
    r"(?i)^(facebook_app_(?:id|token)|google_api_key|google_app_id|"
    r"gcm_defaultSenderId|default_web_client_id|firebase_database_url|project_id|"
    r"google_storage_bucket|google_crash_reporting_api_key|[a-z0-9]+_(?:app_id|app_key|client_id))$"
)
NOISE_HOST_PARTS = (
    "w3.org", "apache.org", "json-schema.org", "schemas.android.com",
    "xml.org", "purl.org", "creativecommons.org", "opensource.org",
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def redact(value: str) -> str:
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}...{value[-4:]}"


def localname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def parse_manifest(manifest_path: Path):
    tree = ET.parse(manifest_path)
    return tree.getroot()


def parse_yaml_simple(path: Path) -> dict:
    data = {}
    if not path.exists():
        return data
    for line in path.read_text("utf-8", "replace").splitlines():
        m = re.match(r"\s*(\w+):\s*(.+)", line)
        if m:
            data[m.group(1)] = m.group(2).strip()
    return data


def manifest_summary(apktool_out: Path) -> dict:
    root = parse_manifest(apktool_out / "AndroidManifest.xml")
    app = root.find("application")
    yml = parse_yaml_simple(apktool_out / "apktool.yml")
    perms, components = [], []
    perm_tags = {"uses-permission", "uses-permission-sdk-23"}
    for child in root:
        if localname(child.tag) in perm_tags:
            perms.append(child.get(ANDROID + "name"))
    if app is not None:
        for child in app:
            tag = localname(child.tag)
            if tag not in {"activity", "activity-alias", "service", "receiver", "provider"}:
                continue
            filters = []
            for f in child.findall("intent-filter"):
                actions = [a.get(ANDROID + "name") for a in f.findall("action")]
                cats = [c.get(ANDROID + "name") for c in f.findall("category")]
                datas = []
                for d in f.findall("data"):
                    datas.append({k: v for k, v in d.attrib.items()})
                filters.append({"actions": actions, "categories": cats, "data": datas})
            components.append({
                "type": tag,
                "name": child.get(ANDROID + "name"),
                "exported": child.get(ANDROID + "exported", "unspecified"),
                "permission": child.get(ANDROID + "permission"),
                "authorities": child.get(ANDROID + "authorities"),
                "intent_filters": filters,
            })
    launcher = None
    for comp in components:
        for f in comp["intent_filters"]:
            if "android.intent.action.MAIN" in f["actions"] and \
               "android.intent.category.LAUNCHER" in f["categories"]:
                launcher = comp["name"]
    exported = [c for c in components if c["exported"] == "true"]
    return {
        "package": root.get("package"),
        "versionName": yml.get("versionName"),
        "versionCode": int(yml["versionCode"]) if yml.get("versionCode", "").isdigit() else yml.get("versionCode"),
        "minSdk": int(yml["minSdkVersion"]) if yml.get("minSdkVersion", "").isdigit() else yml.get("minSdkVersion"),
        "targetSdk": int(yml["targetSdkVersion"]) if yml.get("targetSdkVersion", "").isdigit() else yml.get("targetSdkVersion"),
        "compileSdk": root.get(ANDROID + "compileSdkVersion"),
        "application_class": app.get(ANDROID + "name") if app is not None else None,
        "uses_cleartext_traffic": app.get(ANDROID + "usesCleartextTraffic") if app is not None else None,
        "allow_backup": app.get(ANDROID + "allowBackup") if app is not None else None,
        "debuggable": app.get(ANDROID + "debuggable", "false") if app is not None else None,
        "launcher_activity": launcher,
        "permissions": sorted({p for p in perms if p}),
        "permissions_count": len({p for p in perms if p}),
        "components_count": len(components),
        "exported_count": len(exported),
        "exported_components": exported,
        "components": components,
    }


def iter_text_files(apktool_out: Path):
    exts = {".xml", ".json", ".txt", ".properties", ".cfg", ".conf", ".yml",
            ".yaml", ".proto", ".js", ".html", ".csv"}
    for path in apktool_out.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in exts:
            continue
        try:
            if path.stat().st_size > 8 * 1024 * 1024:
                continue
            yield path, path.read_text("utf-8", "replace")
        except OSError:
            continue


def scan_urls_bytes(data: bytes) -> set[str]:
    out = set()
    for m in URL_RE.finditer(data):
        try:
            url = m.group(0).decode("utf-8", "ignore").rstrip(".,;)\\]'\"")
        except Exception:
            continue
        if 8 <= len(url) <= 400:
            out.add(url)
    return out


def collect_urls(work: Path, apktool_out: Path) -> dict:
    found: dict[str, set[str]] = defaultdict(set)
    for path, text in iter_text_files(apktool_out):
        rel = str(path.relative_to(apktool_out))
        for u in scan_urls_bytes(text.encode("utf-8", "replace")):
            found[u].add(rel)
    for dex in sorted((work / "dex").glob("*.dex")):
        for u in scan_urls_bytes(dex.read_bytes()):
            found[u].add(f"dex/{dex.name}")
    libs_dir = work / "libs"
    if libs_dir.exists():
        for so in libs_dir.rglob("*.so"):
            for u in scan_urls_bytes(so.read_bytes()):
                found[u].add(f"lib/{so.parent.name}/{so.name}")
    jadx = work / "jadx_out"
    if jadx.exists():
        for java in jadx.rglob("*.java"):
            try:
                text = java.read_text("utf-8", "replace")
            except OSError:
                continue
            for u in scan_urls_bytes(text.encode("utf-8", "replace")):
                found[u].add(f"jadx/{java.relative_to(jadx)}")
    hosts = Counter()
    host_examples = defaultdict(list)
    schemes = Counter()
    invalid_hosts = set()
    for url, sources in found.items():
        m = re.match(r"(https?|wss?)://([^/:#?]+)", url)
        if not m:
            continue
        host = m.group(2).lower()
        if not (HOST_RE.match(host) or IPV4_RE.match(host)):
            invalid_hosts.add(host)
            continue
        schemes[m.group(1)] += 1
        hosts[host] += 1
        if len(host_examples[host]) < 5:
            host_examples[host].append(url)
    host_rows = []
    for host, count in hosts.most_common():
        host_rows.append({
            "host": host,
            "count": count,
            "noise": any(n in host for n in NOISE_HOST_PARTS),
            "examples": host_examples[host],
        })
    api_markers = ("api", "gateway", "ws", "socket", "im", "rtc", "live", "chat", "passport", "user")
    api_hosts = [h for h in host_rows if not h["noise"] and any(k in h["host"] for k in api_markers)]
    return {
        "total_unique_urls": len(found),
        "schemes": dict(schemes),
        "hosts": host_rows,
        "invalid_hosts_dropped": len(invalid_hosts),
        "api_candidate_hosts": api_hosts,
        "urls": {u: sorted(s) for u, s in sorted(found.items())},
    }


def collect_retrofit(work: Path) -> dict:
    jadx = work / "jadx_out"
    endpoints, headers, base_urls = [], [], set()
    if not jadx.exists():
        return {"endpoints": [], "headers": [], "base_urls": []}
    for java in jadx.rglob("*.java"):
        try:
            text = java.read_text("utf-8", "replace")
        except OSError:
            continue
        rel = str(java.relative_to(jadx))
        for m in RETROFIT_RE.finditer(text):
            endpoints.append({"file": rel, "method": m.group(1), "path": m.group(2)})
        for m in HEADERS_RE.finditer(text):
            headers.append({"file": rel, "value": re.sub(r"\s+", " ", m.group(1)).strip()[:500]})
        for m in BASE_URL_RE.finditer(text):
            base_urls.add(m.group(1))
        if len(endpoints) > 500:
            break
    return {"endpoints": endpoints[:500], "headers": headers[:200], "base_urls": sorted(base_urls)}


def iter_strings(data: bytes, min_len: int = 6):
    for m in PRINTABLE_RE.finditer(data):
        yield m.group(0).decode("utf-8", "ignore")


def secret_findings(work: Path, apktool_out: Path) -> dict:
    firebase = {}
    strings = apktool_out / "res" / "values" / "strings.xml"
    if strings.exists():
        try:
            root = ET.parse(strings).getroot()
            for s in root.findall("string"):
                name = s.get("name")
                if name in FIREBASE_KEYS and s.text:
                    firebase[name] = s.text.strip()
        except ET.ParseError:
            pass
    findings, seen = [], set()

    def add(kind, name, value, source):
        key = (kind, name, value)
        if key in seen or not value:
            return
        seen.add(key)
        classification = "public_sdk_key_likely" if name.lower() in {
            "google_api_key", "appkey", "facebook_app_token"
        } else "unknown_requires_review"
        findings.append({
            "type": kind,
            "name": name,
            "classification": classification,
            "value_redacted": redact(value),
            "sha256": sha256(value),
            "length": len(value),
            "source": source,
        })

    text_sources = []
    for path, text in iter_text_files(apktool_out):
        text_sources.append((str(path.relative_to(apktool_out)), text))
    for dex in sorted((work / "dex").glob("*.dex")):
        text_sources.append((f"dex/{dex.name}", "\n".join(iter_strings(dex.read_bytes()))))
    libs_dir = work / "libs"
    if libs_dir.exists():
        for so in libs_dir.rglob("*.so"):
            text_sources.append((f"lib/{so.parent.name}/{so.name}", "\n".join(iter_strings(so.read_bytes()))))

    for source, text in text_sources:
        for kind, rx in SECRET_PATTERNS:
            for m in rx.finditer(text):
                add(kind, kind, m.group(0), source)
        for m in NAMED_SECRET_RE.finditer(text):
            name, value = m.group(1), m.group(2)
            if value.lower() in {"true", "false", "null", "none"} or value.startswith("$"):
                continue
            if name.lower() in {"iv", "salt"} and not re.fullmatch(r"[A-Za-z0-9+/=]{6,64}", value):
                continue
            add("named_secret", name, value, source)
        if len(findings) > 2000:
            break
    identifiers = []
    if strings.exists():
        try:
            root = ET.parse(strings).getroot()
            for s in root.findall("string"):
                name = s.get("name") or ""
                val = (s.text or "").strip()
                if not val or len(val) > 200 or " " in val:
                    continue
                if ID_KEY_RE.match(name) or name in FIREBASE_KEYS:
                    identifiers.append({
                        "name": name,
                        "value_redacted": redact(val),
                        "sha256": sha256(val),
                        "length": len(val),
                        "source": "res/values/strings.xml",
                        "classification": "public_client_identifier",
                    })
        except ET.ParseError:
            pass
    manifest_xml = apktool_out / "AndroidManifest.xml"
    if manifest_xml.exists():
        try:
            mroot = ET.parse(manifest_xml).getroot()
            for meta in mroot.iter("meta-data"):
                mname = meta.get(ANDROID + "name") or ""
                mval = meta.get(ANDROID + "value") or ""
                if "APPLICATION_ID" in mname and mval.startswith("ca-app-pub-"):
                    identifiers.append({
                        "name": mname,
                        "value_redacted": redact(mval),
                        "sha256": sha256(mval),
                        "length": len(mval),
                        "source": "AndroidManifest.xml",
                        "classification": "public_client_identifier",
                    })
        except ET.ParseError:
            pass
    return {
        "firebase_config": firebase,
        "findings": findings,
        "third_party_identifiers": identifiers,
    }


def collect_network_security(apktool_out: Path) -> list[dict]:
    out = []
    xml_dir = apktool_out / "res" / "xml"
    if not xml_dir.exists():
        return out
    for p in sorted(xml_dir.glob("*.xml")):
        try:
            root = ET.parse(p).getroot()
        except ET.ParseError:
            continue
        if localname(root.tag) != "network-security-config":
            continue
        base_cleartext = None
        domains = []
        for child in root:
            tag = localname(child.tag)
            cleartext = child.get("cleartextTrafficPermitted")
            if tag == "base-config":
                base_cleartext = cleartext
            elif tag == "domain-config":
                for d in child.findall("domain"):
                    domains.append({
                        "domain": d.text,
                        "include_subdomains": d.get("includeSubdomains"),
                        "cleartext": cleartext,
                    })
        out.append({
            "file": str(p.relative_to(apktool_out)),
            "base_config_cleartext": base_cleartext,
            "domains": domains,
        })
    return out


def collect_native(work: Path) -> list[dict]:
    libs = []
    for so in sorted((work / "libs").rglob("*.so")):
        libs.append({
            "abi": so.parent.name,
            "name": so.name,
            "size": so.stat().st_size,
        })
    return libs


def collect_protobuf(apktool_out: Path) -> list[dict]:
    out = []
    for p in sorted(apktool_out.rglob("*.proto")):
        out.append({
            "path": str(p.relative_to(apktool_out)),
            "size": p.stat().st_size,
        })
    return out


def collect_features(apktool_out: Path, work: Path, manifest: dict) -> dict:
    activities = [c["name"] for c in manifest["components"] if c["type"] in {"activity", "activity-alias"}]
    fragments = []
    jadx = work / "jadx_out"
    if jadx.exists():
        for java in jadx.rglob("*Fragment.java"):
            fragments.append(java.stem)
    fragments = sorted(set(fragments))
    libs = set()
    for so in (work / "libs").rglob("*.so"):
        low = so.name.lower()
        for hint, label in SO_HINTS.items():
            if hint in low:
                libs.add(label)
    smali_dirs = [d for d in apktool_out.iterdir() if d.is_dir() and d.name.startswith("smali")]
    packages = Counter()
    for d in smali_dirs:
        for p in d.rglob("*.smali"):
            rel = p.relative_to(d)
            if len(rel.parts) >= 3:
                packages["/".join(rel.parts[:3])] += 1
    for prefix, label in PACKAGE_HINTS.items():
        if any(k.startswith(prefix.replace(".", "/")) for k in packages):
            libs.add(label)
    tabs = []
    tab_dir = apktool_out / "assets"
    if tab_dir.exists():
        for f in tab_dir.glob("lav_home_tab_*.json"):
            name = f.stem.replace("lav_home_tab_", "")
            if not name.endswith("_dark"):
                tabs.append(name)
    dart_modules = {}
    crypto_indicators = []
    libapp = work / "libs"
    libapp_files = list(libapp.rglob("libapp.so")) if libapp.exists() else []
    if libapp_files:
        blob = libapp_files[0].read_bytes()
        paths = set(re.findall(
            rb"package:yeetalk_flutter/[A-Za-z0-9_/]+\.dart", blob
        ))
        mods = Counter()
        for raw in paths:
            parts = raw.decode("utf-8", "ignore").split("/")
            if parts[1] == "model":
                mods["model"] += 1
            else:
                mods["/".join(parts[1:3])] += 1
        dart_modules = dict(mods.most_common())
        text = "\n".join(iter_strings(blob, 6))
        for marker in ("EncryptResponseInterceptor", "aesEncryptReqDody", "AesHeader",
                       "pointycastle", "dio", "grpc", "protobuf", "WebSocket"):
            if marker in text:
                crypto_indicators.append(marker)
    return {
        "activities": sorted(activities),
        "activities_count": len(activities),
        "fragments": fragments,
        "fragments_count": len(fragments),
        "libraries": sorted(libs),
        "bottom_nav_tabs": sorted(tabs),
        "dart_modules": dart_modules,
        "dart_module_paths": sorted(
            m for m in dart_modules if not m.startswith("model/") and not m.startswith("common/")
        ),
        "dart_crypto_indicators": crypto_indicators,
        "top_packages": packages.most_common(20),
    }


def collect_assets(apktool_out: Path) -> dict:
    assets = apktool_out / "assets"
    configs, counts = [], Counter()
    if not assets.exists():
        return {"config_files": [], "extensions": {}}
    for p in assets.rglob("*"):
        if not p.is_file():
            continue
        counts[p.suffix.lower() or "<none>"] += 1
        if p.suffix.lower() in {".json", ".xml", ".proto", ".txt", ".db", ".cfg", ".conf", ".yml", ".yaml"}:
            configs.append({"path": str(p.relative_to(apktool_out)), "size": p.stat().st_size})
    return {"config_files": configs[:300], "extensions": dict(counts.most_common())}


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", "utf-8")


def clean_urls(urls_map: dict, host_filter) -> list[str]:
    out = []
    for u, sources in urls_map.items():
        if all(str(s).startswith("lib/") for s in sources):
            continue
        m = re.match(r"https?://([^/?#]+)", u)
        if not m or not host_filter(m.group(1).lower()):
            continue
        if len(u) > 160:
            continue
        path = re.sub(r"^https?://[^/?#]+", "", u).split("#")[0].split("?")[0]
        if any(len(seg) > 45 for seg in path.split("/")):
            continue
        out.append(u)
    return sorted(set(out))


def host_group(host: str) -> str:
    if host.endswith("palpalapp.com") or host.endswith("palpal.oss-cn-hangzhou.aliyuncs.com"):
        if host in {"appapi.palpalapp.com", "test-api.palpalapp.com", "appapi-gray.palpalapp.com"}:
            return "app-api"
        if host.startswith(("h5", "test-h5", "h5-gray")):
            return "app-h5"
        return "app-cdn-oss"
    if "firebase" in host or host in {"palpal-db088.firebaseio.com"}:
        return "firebase"
    if any(k in host for k in ("doubleclick", "googlesyndication", "googleadservices",
                               "pangle", "vungle", "mbridge", "app-measurement",
                               "umeng", "tiktok", "bytedance", "gdt", "admob")):
        return "ads-analytics"
    if any(k in host for k in ("myqcloud", "qcloud", "bugly", "zego", "agora", "weixin", "qq.com")):
        return "tencent-sdk"
    if any(k in host for k in ("alipay", "alibaba", "taobao")):
        return "alipay"
    if host in {"127.0.0.1", "localhost"}:
        return "local"
    return "third-party"


def write_report(reports, manifest, urls, retrofit, secrets, native, protos,
                 features, assets, netsec) -> None:
    docs = reports.parent / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for row in urls["hosts"]:
        if row["noise"]:
            continue
        groups[host_group(row["host"])].append(row)
    app_hosts = groups.get("app-api", []) + groups.get("app-h5", []) + groups.get("app-cdn-oss", [])
    api_urls = clean_urls(urls["urls"], lambda h: host_group(h) == "app-api")
    h5_urls = clean_urls(urls["urls"], lambda h: host_group(h) == "app-h5")
    cdn_urls = clean_urls(urls["urls"], lambda h: host_group(h) == "app-cdn-oss")
    exported = manifest["exported_components"]
    libs_total_size = sum(l["size"] for l in native)
    libs_list = "\n".join(
        f"| `{l['name']}` | {l['size']:,} |" for l in native
    )
    proto_list = "\n".join(
        f"- `{p['path']}` ({p['size']:,} B)" for p in protos
    )
    tab_list = ", ".join(features["bottom_nav_tabs"]) or "(tidak terdeteksi)"
    module_rows = "\n".join(
        f"| `{k}` | {v} |" for k, v in features["dart_modules"].items()
    )
    top_pkg_rows = "\n".join(
        f"| `{k}` | {v} |" for k, v in features["top_packages"]
    )
    perm_list = "\n".join(f"- `{p}`" for p in manifest["permissions"])
    exported_rows = []
    for c in exported:
        filters = c["intent_filters"]
        acts = sorted({a for f in filters for a in f["actions"]})
        schemes = sorted({d.get("scheme") for f in filters for d in f["data"]
                          if d.get("scheme")})
        hosts = sorted({d.get("host") for f in filters for d in f["data"]
                        if d.get("host")})
        exported_rows.append(
            f"| {c['type']} | `{c['name']}` | {c['permission'] or '-'} | "
            f"{c['authorities'] or '-'} | {', '.join(acts) or '-'} | "
            f"{', '.join(schemes + hosts) or '-'} |"
        )
    exported_table = "\n".join(exported_rows)
    netsec_rows = []
    for cfg in netsec:
        netsec_rows.append(
            f"- `{cfg['file']}` — base-config cleartext: "
            f"`{cfg['base_config_cleartext']}`"
        )
        for d in cfg["domains"]:
            netsec_rows.append(
                f"  - domain `{d['domain']}` includeSubdomains="
                f"`{d['include_subdomains']}` cleartext={d['cleartext']!r}"
            )
    netsec_text = "\n".join(netsec_rows) or "- (tidak ada network security config)"
    finding_rows = "\n".join(
        f"| {i+1} | {f['type']} | `{f['name']}` | `{f['value_redacted']}` | "
        f"{f['length']} | {f['classification']} | `{f['source']}` |"
        for i, f in enumerate(secrets["findings"])
    )
    identifier_rows = "\n".join(
        f"- `{i['name']}` = `{i['value_redacted']}` "
        f"(sha256 `{i['sha256'][:12]}…`, {i['length']} char, {i['classification']})"
        for i in secrets["third_party_identifiers"]
    )
    fb_rows = "\n".join(
        f"- `{k}` = `{v}`" for k, v in secrets["firebase_config"].items()
    )
    api_url_list = "\n".join(f"- `{u}`" for u in api_urls[:60])
    h5_url_list = "\n".join(f"- `{u}`" for u in h5_urls[:40])
    cdn_url_list = "\n".join(f"- `{u}`" for u in cdn_urls[:20])
    top_host_rows = "\n".join(
        f"| `{h['host']}` | {h['count']} | {host_group(h['host'])} |"
        for h in [x for x in urls["hosts"] if not x["noise"]][:60]
    )
    libs_join = ", ".join(features["libraries"])
    crypto_join = ", ".join(features["dart_crypto_indicators"]) or "(tidak terdeteksi)"
    config_paths = "\n".join(
        f"- `{c['path']}` ({c['size']:,} B)" for c in assets["config_files"][:80]
    )
    ext_rows = ", ".join(f"`{k}`={v}" for k, v in list(assets["extensions"].items())[:12])

    laporan = f"""# Laporan Reverse Engineering — Yeetalk (`com.imback.yeetalk`)

Dibuat: {utcnow()}  
APK sumber: `Yeetalk_2.60.0.apks` (base.apk + split `arm64_v8a` + `xxhdpi`)

## 1. Ringkasan Eksekutif

| Atribut | Nilai |
|---|---|
| Package | `{manifest['package']}` |
| Versi | `{manifest['versionName']}` (versionCode `{manifest['versionCode']}`) |
| minSdk / targetSdk / compileSdk | `{manifest['minSdk']}` / `{manifest['targetSdk']}` / `{manifest['compileSdk']}` |
| Application class | `{manifest['application_class']}` |
| Launcher activity | `{manifest['launcher_activity']}` |
| Komponen manifest | {manifest['components_count']} (exported: {manifest['exported_count']}) |
| Permission | {manifest['permissions_count']} |
| URL unik | {urls['total_unique_urls']} |
| Host unik (valid) | {len(urls['hosts'])} |
| Native library | {len(native)} `.so` ({libs_total_size:,} byte) |
| Proto files | {len(protos)} |
| Aktivitas / Fragment | {features['activities_count']} / {features['fragments_count']} |
| allowBackup / debuggable | `{manifest['allow_backup']}` / `{manifest['debuggable']}` |
| usesCleartextTraffic | `{manifest['uses_cleartext_traffic']}` |

Aplikasi adalah **Flutter** (`libflutter.so`, `libapp.so` Dart AOT) dengan host
Java/Kotlin tipis (`com.imback.palpal.*`) yang menjembatani SDK native: Tencent
IM/LiteAV, Agora, Zego, Firebase (FCM/Crashlytics/Performance), Bugly, MMKV,
Meta Audience Network, Mintegral, Pangle, UMeng, dan Alipay/WeChat.

## 2. Manifest & Permission

Permission ({manifest['permissions_count']}):

{perm_list}

Komponen exported ({manifest['exported_count']}):

| Tipe | Nama | Permission | Authority | Actions | Scheme/Host |
|---|---|---|---|---|---|
{exported_table}

Catatan: `SplashActivity` adalah launcher sekaligus deep link
`yeetalk://splash`; `TransitActivity` menangani `yeetalk://transit`;
`BindAlipayAccountActivity` menangani skema kustom `palpal01190892://palpal.com/user/realname`
tanpa permission pembatas.

## 3. Network Security Config

{netsec_text}

Manifest juga menetapkan `android:usesCleartextTraffic="{manifest['uses_cleartext_traffic']}"`.

## 4. Endpoint & Network

### 4.1 Host aplikasi (first-party)

| Host | Kemunculan | Grup |
|---|---|---|
""" + "\n".join(
        f"| `{h['host']}` | {h['count']} | {host_group(h['host'])} |"
        for h in app_hosts
    ) + f"""

### 4.2 Endpoint API terlihat (URL bersih)

{api_url_list or '- (tidak ada URL API bersih)'}

### 4.3 Halaman H5 first-party

{h5_url_list or '- (tidak ada)'}

### 4.4 CDN / OSS first-party

{cdn_url_list or '- (tidak ada)'}

### 4.5 Host pihak ketiga signifikan (60 teratas dari {len(urls['hosts'])} host)

| Host | Kemunculan | Grup |
|---|---|---|
{top_host_rows}

Daftar host lengkap ada di `endpoints.json`; URL mentah lengkap (termasuk hasil
ekstraksi biner Dart yang mengandung sisa gabungan string) tersimpan di field
`urls`.

### 4.6 Retrofit / OkHttp / gRPC

- Anotasi Retrofit ditemukan: {len(retrofit['endpoints'])} endpoint,
  {len(retrofit['headers'])} header.
- Base URL literal: {len(retrofit['base_urls'])}.
- Logika request utama berada di Dart AOT (`Dio`), bukan Retrofit Java; path API
  dan interceptor tidak terbaca sebagai teks Java.
- Indikator lapisan jaringan Dart: {crypto_join}.

## 5. Hardcoded Secrets & Config

### 5.1 Firebase config (`res/values/strings.xml`)

{fb_rows}

### 5.2 Identifier SDK publik (client-side, bukan secret server)

{identifier_rows or '- (tidak ada)'}

### 5.3 Temuan pola sensitif (diredaksi)

| # | Tipe | Nama | Nilai (redacted) | Panjang | Klasifikasi | Sumber |
|---|---|---|---|---|---|---|
{finding_rows or '| - | - | - | - | - | - | - |'}

Tidak ditemukan blok private key, AWS access key, atau JWT hardcoded pada
pemindaian pola. `mainAppKey` PAG SDK (`AppKey`) dan `google_api_key` adalah
identifier klien yang memang tertanam di APK; risiko penyalahgunaan bergantung
pada pembatasan di konsol penyedia.

## 6. Fitur & Struktur Aplikasi

Bottom navigation (dari aset Lottie): {tab_list}.

Modul Dart (`package:yeetalk_flutter/...`) terbanyak:

| Modul | Jumlah file |
|---|---|
{module_rows}

- {len(features['fragments'])} fragment Java terdeteksi: lihat `features.md`.
- Library terdeteksi: {libs_join}.
- Indikator kriptografi/jaringan Dart: {crypto_join}.

## 7. Native Libraries (`arm64-v8a`)

Total {len(native)} library, {libs_total_size:,} byte. Daftar lengkap di
`libs_native.txt`.

| Library | Ukuran (byte) |
|---|---|
{libs_list}

## 8. Protobuf & Assets

Proto files ({len(protos)}):

{proto_list or '- (tidak ada)'}

Semua proto berasal dari paket `unknown/` bawaan SDK (Firebase/Crashlytics),
bukan skema API aplikasi.

Ekstensi aset: {ext_rows}. File konfigurasi di `assets/`:

{config_paths or '- (tidak ada)'}

Aset penting lain: `assets/tflite_langid.tflite.jpg` (model ML Kit Language ID),
`assets/dic` (data kamus/terjemahan), `assets/countries.json`,
`assets/family_guide.json`, `assets/cloudGame.zip`, dan
`assets/audience_network/classes.dex` (DEX tambahan Meta Audience Network).

## 9. Catatan Keamanan (Statis)

1. **Cleartext traffic diizinkan** (`usesCleartextTraffic=true` dan
   `jz_network_security_config.xml` base-config cleartext=true; domain
   `tcdn.palpalapp.com`, `h5.meetu.ltd`, IP `13.214.114.99`). Risiko
   intersepsi/manipulasi pada jaringan tidak tepercaya.
2. **{manifest['exported_count']} komponen exported**, termasuk deep link
   `yeetalk://`, `palpal01190892://`, dan `BindAlipayAccountActivity` tanpa
   permission. Validasi input/otorisasi pada handler perlu diaudit.
3. **Endpoint test/gray ikut ter-bundle**: `test-api.palpalapp.com`,
   `appapi-gray.palpalapp.com`, `test-h5.palpalapp.com`, `h5-gray.palpalapp.com`.
   Pastikan endpoint non-produksi tidak dapat diakses publik.
4. **Firebase Realtime Database** `palpal-db088.firebaseio.com` terdeteksi;
   aturan baca/tulis tidak dapat diverifikasi tanpa pengujian aktif.
5. **Enkripsi body request/response** di Dart (`EncryptResponseInterceptor`,
   `aesEncryptReqDody`, `AesHeader`, `pointycastle`). Kunci tidak muncul sebagai
   string polos; kemungkinan di-derive/obfuscate dalam AOT.
6. **Permission luas**: lokasi presisi, kamera, mikrofon, MediaProjection,
   overlay (`SYSTEM_ALERT_WINDOW`), status ponsel dasar, media/storage, dan
   `QUERY_ALL_PACKAGES`-style `<queries>` untuk banyak aplikasi.
7. `allowBackup=false` dan `debuggable=false` (baik).

## 10. Keterbatasan Metodologi

- Analisis 100% statis; tidak ada traffic capture, instrumentasi dinamis, atau
  pengujian endpoint/aturan Firebase.
- Logika bisnis utama ada di Dart AOT (`libapp.so`); path API, header kustom,
  dan derivasi kunci tidak tersedia sebagai teks Java. `jadx` hanya
  mendekompilasi bridge Java/SDK dan melaporkan sebagian error decompile.
- Nilai sensitif sengaja diredaksi; verifikasi integritas memakai SHA-256 di
  `secrets_redacted.json`.
"""

    (reports / "LAPORAN_REVERSE_ENGINEERING.md").write_text(laporan, "utf-8")

    architecture = f"""# Arsitektur Aplikasi

## Lapisan

1. **Host Android (Java/Kotlin)** — `{manifest['application_class']}`,
   `{manifest['launcher_activity']}`, `FlutterTranslateContainerActivity`,
   `TransitActivity`, `WXEntryActivity`, `BindAlipayAccountActivity`,
   `PayResultActivity`. Mengelola lifecycle, deep link, pembayaran, dan plugin
   Flutter.
2. **Flutter UI + Dart AOT** — `libflutter.so` + `libapp.so`. Modul utama:
   {', '.join(f'`{m}`' for m in features['dart_module_paths'][:25])}.
3. **Jembatan native/SDK** — Tencent IM (`libImSDK.so`), Tencent LiteAV/TRTC,
   Agora RTC, Zego, ML Kit language ID, Bugly, MMKV, Firebase, Crashlytics,
   protobuf, Meta Audience Network, Mintegral, Pangle, UMeng, Alipay, WeChat.
4. **Jaringan** — `Dio` di Dart dengan `EncryptResponseInterceptor` dan
   `aesEncryptReqDody`; host API `appapi.palpalapp.com` (+ varian gray/test),
   H5 `h5.palpalapp.com`, CDN `cdn.palpalapp.com` / `tcdn.palpalapp.com`, OSS
   `palpal.oss-cn-hangzhou.aliyuncs.com`, Realtime DB
   `palpal-db088.firebaseio.com`, FCM, dan signaling/IM/RTC SDK.
5. **Penyimpanan lokal** — MMKV, DataStore, file cache aplikasi.

## Alur Data

- UI Flutter → service Dart → Dio interceptor (enkripsi body AES) → API
  first-party → respons didekripsi oleh interceptor.
- Chat/kehadiran realtime → Tencent IM (`libImSDK.so`), voice/video →
  Agora/Zego/LiteAV.
- Push → FCM (`FirebaseInstanceIdReceiver`), crash → Crashlytics/Bugly.
- Pembayaran/penarikan → H5 `h5.palpalapp.com` dan SDK Alipay/WeChat.

## Paket Java Terbesar

| Paket | Jumlah smali |
|---|---|
{top_pkg_rows}

## Aset Native

{len(native)} library `arm64-v8a`; lihat `reports/libs_native.txt`.
"""
    (docs / "ARCHITECTURE.md").write_text(architecture, "utf-8")

    features_doc = f"""# Fitur

Sumber bukti: nama modul `package:yeetalk_flutter/...` di `libapp.so`, aset
Lottie bottom-nav, manifest, dan library native.

## Navigasi Utama

Tab bottom-nav: {tab_list}.

## Modul Fitur (Dart)

| Modul | Jumlah file |
|---|---|
{module_rows}

## Fitur yang Terlihat

- **Chat & pesan realtime** — Tencent IM SDK (`libImSDK.so`), FCM untuk push.
- **Voice/video call & live room** — Agora RTC, Zego, Tencent LiteAV/TRTC,
  WebRTC (`www.webrtc.org`), `TransitActivity`, permission kamera/mikrofon.
- **Terjemahan & pembelajaran bahasa** — `FlutterTranslateContainerActivity`,
  `translate_content_data.dart`, model `tflite_langid.tflite.jpg`, `assets/dic`,
  `countries.json`.
- **Moment / posting** — aset `lav_home_tab_moment*.json`, modul `relation`.
- **Profil & relasi** — modul `page/user`, `page/relation`, `relation_*`.
- **Love Manor / pet / dekorasi / gift wall** — modul `page/manor` (144 file),
  `page/pet` (64), `page/decorate` (32), `page/love_manor` (28),
  `page/gift_wall` (21).
- **Monetisasi** — VIP, koin/penarikan (H5 `withdraw`, `ybean`), Alipay
  `PayResultActivity`, Google Play Billing, iklan ter-mediasi (AdMob, Meta,
  Mintegral, Pangle, Vungle, UMeng).

## Library Terdeteksi

{libs_join}.

## Aktivitas

{chr(10).join(f'- `{a}`' for a in features['activities'])}
"""
    (docs / "FEATURES.md").write_text(features_doc, "utf-8")

    security_doc = f"""# Catatan Keamanan (Analisis Statis)

## Temuan

| Tingkat | Temuan | Bukti |
|---|---|---|
| Sedang | Cleartext traffic diizinkan | `usesCleartextTraffic={manifest['uses_cleartext_traffic']}`; `res/xml/jz_network_security_config.xml` base-config `cleartextTrafficPermitted="true"`; domain `tcdn.palpalapp.com`, `h5.meetu.ltd`, IP `13.214.114.99` |
| Sedang | {manifest['exported_count']} komponen exported, termasuk deep link dan activity pembayaran | `yeetalk://splash`, `yeetalk://transit`, `palpal01190892://palpal.com/user/realname`, `PayResultActivity`, `WXEntryActivity`, Facebook provider |
| Sedang | Endpoint test/gray ikut ter-bundle | `test-api.palpalapp.com`, `appapi-gray.palpalapp.com`, `test-h5.palpalapp.com`, `h5-gray.palpalapp.com` |
| Rendah | Identifier SDK publik tertanam | Google API key `{redact(secrets['firebase_config'].get('google_api_key',''))}`, PAG `mainAppKey`, Facebook app ID/token (diredaksi) |
| Info | Firebase Realtime Database URL terlihat | `palpal-db088.firebaseio.com` (aturan tidak diuji) |
| Info | Enkripsi body AES di Dart | `EncryptResponseInterceptor`, `aesEncryptReqDody`, `AesHeader`, `pointycastle`; kunci tidak ditemukan sebagai string polos |
| Info | Permission sensitif luas | Lokasi presisi, kamera, mikrofon, MediaProjection, overlay, status ponsel, media/storage |

## Konfigurasi Jaringan

{netsec_text}

## Permission

{perm_list}

## Rekomendasi Perbaikan

1. Hapus base-config cleartext; batasi `domain-config` hanya untuk host yang
   benar-benar memerlukan HTTP dan rencanakan migrasi HTTPS.
2. Audit `exported=true` pada activity deep link/pembayaran; tambahkan validasi
   parameter, autentikasi sesi, dan batasi intent-filter ke skema yang perlu.
3. Keluarkan endpoint test/gray dari build produksi atau lindungi dengan
   jaringan internal.
4. Pastikan aturan Firebase Realtime Database menolak akses publik.
5. Review use-case permission lokasi/lokasi presisi, MediaProjection, overlay,
   dan `READ_BASIC_PHONE_STATE`; minta hanya saat fitur membutuhkan.

## Batasan

Tidak ada pengujian aktif terhadap endpoint, bypass keamanan, atau pemeriksaan
aturan backend. Semua temuan berasal dari artefak APK dan dapat berubah di
versi berikutnya.
"""
    (docs / "SECURITY_NOTES.md").write_text(security_doc, "utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Analisis statis APK Yeetalk")
    ap.add_argument("--work", default="work", help="folder kerja hasil unpack")
    ap.add_argument("--reports", default="reports", help="folder output laporan")
    ap.add_argument("--apk", default="work/extracted/base.apk", help="path base APK")
    args = ap.parse_args()

    work = Path(args.work).resolve()
    reports = Path(args.reports).resolve()
    apktool_out = work / "apktool_out"
    reports.mkdir(parents=True, exist_ok=True)
    if not (apktool_out / "AndroidManifest.xml").exists():
        print(f"Manifest tidak ditemukan di {apktool_out}", file=sys.stderr)
        return 2

    manifest = manifest_summary(apktool_out)
    urls = collect_urls(work, apktool_out)
    retrofit = collect_retrofit(work)
    secrets = secret_findings(work, apktool_out)
    native = collect_native(work)
    protos = collect_protobuf(apktool_out)
    features = collect_features(apktool_out, work, manifest)
    assets = collect_assets(apktool_out)
    netsec = collect_network_security(apktool_out)

    write_json(reports / "manifest_summary.json", manifest)
    write_json(reports / "endpoints.json", {
        "generated_at": utcnow(),
        "apk": str(Path(args.apk)),
        **urls,
        "retrofit": retrofit,
    })
    write_json(reports / "secrets_redacted.json", {
        "generated_at": utcnow(),
        "note": "Nilai sensitif diredaksi; sha256 disertakan untuk verifikasi.",
        **secrets,
    })
    (reports / "libs_native.txt").write_text(
        "\n".join(f"{l['abi']}\t{l['name']}\t{l['size']}" for l in native) + "\n",
        "utf-8",
    )

    lines = [
        "# Fitur & Struktur Aplikasi",
        "",
        f"Package: `{manifest['package']}`  ",
        f"Launcher: `{manifest['launcher_activity']}`  ",
        f"Aktivitas: {features['activities_count']} · Fragment: {features['fragments_count']}",
        "",
        "## Bottom Navigation",
        "",
        *[f"- {t}" for t in features["bottom_nav_tabs"]],
        "",
        "## Library Terdeteksi",
        "",
        *[f"- {l}" for l in features["libraries"]],
        "",
        "## Aktivitas",
        "",
        *[f"- `{a}`" for a in features["activities"]],
        "",
        "## Fragment",
        "",
        *[f"- `{f}`" for f in features["fragments"]],
        "",
    ]
    (reports / "features.md").write_text("\n".join(lines), "utf-8")

    summary = {
        "generated_at": utcnow(),
        "manifest": manifest,
        "features": features,
        "urls": {k: urls[k] for k in ("total_unique_urls", "schemes", "api_candidate_hosts")},
        "retrofit": retrofit,
        "secrets": secrets,
        "native": native,
        "protos": protos,
        "assets": assets,
    }
    write_json(reports / "analysis_raw.json", summary)
    write_report(reports, manifest, urls, retrofit, secrets, native, protos,
                 features, assets, netsec)
    print(json.dumps({
        "package": manifest["package"],
        "urls": urls["total_unique_urls"],
        "api_hosts": len(urls["api_candidate_hosts"]),
        "secrets": len(secrets["findings"]),
        "libs": len(native),
        "protos": len(protos),
        "components": manifest["components_count"],
        "exported": manifest["exported_count"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
