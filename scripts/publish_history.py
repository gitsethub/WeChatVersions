#!/usr/bin/env python3
"""把本机 + 三家竞品整合去重后的唯一版本，按 destVersionForMac.py 的 Release 格式
发布到 GitHub Releases。

特性：
  - 可断点续传：已存在的 tag 且资产齐全则跳过；缺资产则补齐后继续。
  - 分批重试：每次运行只发布 --count 个（默认 5，从最老版本开始），
    API/上传均带指数退避重试；重跑该命令即可从断点继续。
  - 顺序：按四段版本号数值从小到大（最老 -> 最新）。

用法：
  python3 scripts/publish_history.py --count 5      # 发布接下来 5 个
  python3 scripts/publish_history.py --count 5 --dry-run
  python3 scripts/publish_history.py --count 20     # 继续发布接下来的 20 个

依赖：/tmp/.ghtoken（GitHub Token）、/tmp/local_verified.json（本机核验结果）、curl。
"""

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from email.utils import formatdate

OWNER = "gitsethub"
REPO = "WeChatVersions"
API = "https://api.github.com"
RELEASES = f"{API}/repos/{OWNER}/{REPO}/releases"

TOKEN_FILE = "/tmp/.ghtoken"
LOCAL_VERIFIED = "/tmp/local_verified.json"

# 仅 2.3.31.22 的真实四段号来自 MMBundleVersion，需显式覆盖
OVERRIDE = {"2.3.31.22": "2.3.31.22"}

# 每个 Release 描述末尾追加的推荐项目（Mac 应用克隆器），与 destVersionForMac.py 保持一致。
APPCLONER_PROMO = (
    "推荐工具：[Mac应用克隆器](https://github.com/gitsethub/AppCloner/releases)"
    " ｜ Recommended: [AppCloner for Mac](https://github.com/gitsethub/AppCloner/releases)"
)

# 竞品净增的两个真新文件（已放入 Downloads，按四段版本号命名）
NETNEW = [
    {
        "version": "4.1.0.34",
        "build": "29721",
        "sha256": "53042b538b9508a9c06171529e521f5d06c1c7247728d9fa7f5329e1b0920192",
        "file": "/Users/stars/Downloads/4.1.0.34.dmg",
    },
    {
        "version": "4.1.5.25",
        "build": "32270",
        "sha256": "75e0d0788b085d9672bfff3cedb11e97613c3a28ac9bdcab6e4bfd71372644d7",
        "file": "/Users/stars/Downloads/4.1.5.25.dmg",
    },
]


def log(msg: str) -> None:
    print(msg, flush=True)


def token() -> str:
    with open(TOKEN_FILE, encoding="utf-8") as fh:
        return fh.read().strip()


def vkey(version: str) -> tuple:
    return tuple(int(x) for x in version.split("."))


def load_items() -> list:
    """加载并排序全部唯一版本（本机 129 + 净增 2 = 131）。"""
    with open(LOCAL_VERIFIED, encoding="utf-8") as fh:
        lv = json.load(fh)
    items = []
    for stem, v in lv.items():
        ver = OVERRIDE.get(stem) or v.get("real_version") or v.get("short")
        items.append({
            "version": ver,
            "build": v.get("build"),
            "sha256": (v.get("sha256") or "").lower(),
            "file": v.get("file"),
        })
    for n in NETNEW:
        items.append({"version": n["version"], "build": n["build"],
                      "sha256": n["sha256"], "file": n["file"]})
    # 按版本号去重（后出现的覆盖前者）
    uniq = {it["version"]: it for it in items}
    result = list(uniq.values())
    result.sort(key=lambda it: vkey(it["version"]))
    return result


def api(method: str, url: str, data: dict = None, retries: int = 6, timeout: int = 60):
    """GitHub REST API 调用，返回 (status, json)。"""
    last = None
    for i in range(retries):
        try:
            r = urllib.request.Request(url, method=method)
            r.add_header("Authorization", f"token {token()}")
            r.add_header("Accept", "application/vnd.github+json")
            r.add_header("User-Agent", "wechat-history-publisher")
            if data is not None:
                r.data = json.dumps(data).encode()
                r.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(r, timeout=timeout) as resp:
                return resp.status, json.loads(resp.read().decode() or "null")
        except urllib.error.HTTPError as exc:
            code = exc.code
            txt = exc.read().decode(errors="replace")
            if code in (500, 502, 503, 504) and i < retries - 1:
                time.sleep(3 * (i + 1))
                last = (code, txt)
                continue
            try:
                return code, json.loads(txt or "null")
            except Exception:
                return code, {"message": txt}
        except Exception as exc:  # 网络类瞬时错误
            last = exc
            if i < retries - 1:
                time.sleep(3 * (i + 1))
                continue
            raise
    raise RuntimeError(f"API failed: {method} {url}: {last}")


def get_release(tag: str):
    code, data = api("GET", f"{RELEASES}/tags/{urllib.parse.quote(tag)}")
    if code == 200:
        return data
    if code == 404:
        return None
    raise RuntimeError(f"GET release {tag} -> {code}: {data}")


def ensure_release(tag: str, title: str, body: str):
    rel = get_release(tag)
    if rel:
        return rel
    code, data = api("POST", RELEASES, {
        "tag_name": tag,
        "target_commitish": "main",
        "name": title,
        "body": body,
        "draft": False,
        "prerelease": False,
    })
    if code in (200, 201):
        return data
    rel = get_release(tag)  # 并发/重试兜底
    if rel:
        return rel
    raise RuntimeError(f"create release {tag} -> {code}: {data}")


def upload_asset(upload_url: str, path: str, name: str, ctype: str, retries: int = 5) -> bool:
    """用 curl 流式上传资产（大文件不占内存），带重试。"""
    base = upload_url.split("{")[0]
    url = base + "?name=" + urllib.parse.quote(name)
    for i in range(retries):
        cmd = [
            "curl", "-sS", "-X", "POST",
            "-H", f"Authorization: token {token()}",
            "-H", "Accept: application/vnd.github+json",
            "-H", f"Content-Type: {ctype}",
            "-T", path,
            "-o", "/tmp/_upload_resp.json", "-w", "%{http_code}",
            "--retry", "3", "--retry-delay", "5", "--retry-all-errors",
            "--connect-timeout", "30",
            url,
        ]
        proc = subprocess.run(cmd, capture_output=True)
        code = proc.stdout.decode().strip()
        if code == "201":
            return True
        detail = ""
        try:
            detail = json.dumps(json.load(open("/tmp/_upload_resp.json")))[:300]
        except Exception:
            pass
        log(f"    upload '{name}' attempt {i + 1} -> HTTP {code} {detail} "
            f"{proc.stderr.decode(errors='replace')[:200]}")
        if code == "422" and "already_exists" in detail:
            return True
        time.sleep(5 * (i + 1))
    return False


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_of(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_notes(tag, build, url, md5, sha256, size, lastmod) -> str:
    lines = [
        "WeChat for Mac automatic release", "",
        "Download and integrity details are below.", "",
        "Release details", f"- DestVersion: {tag}",
    ]
    if build:
        lines.append(f"- BuildVersion: {build}")
    lines += ["", "Source and checksums",
              f"- DownloadFrom: {url}", f"- Md5: {md5}", f"- Sha256: {sha256}"]
    if size:
        lines.append(f"- ContentLength: {size}")
    if lastmod:
        lines.append(f"- LastModified: {lastmod}")
    lines += ["", APPCLONER_PROMO]
    return "\n".join(lines) + "\n"


def build_sha(tag, build, md5, sha256, size, lastmod, url) -> str:
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    lines = [f"DestVersion: {tag}"]
    if build:
        lines.append(f"BuildVersion: {build}")
    lines += [f"Md5: {md5}", f"Sha256: {sha256}"]
    if size:
        lines.append(f"ContentLength: {size}")
    if lastmod:
        lines.append(f"LastModified: {lastmod}")
    lines += [f"UpdateTime: {ts} (UTC)", f"DownloadFrom: {url}"]
    return "\n".join(lines) + "\n"


def publish_one(item: dict) -> str:
    tag = item["version"]
    build = item["build"]
    path = item["file"]
    if not path or not os.path.exists(path):
        raise RuntimeError(f"local file missing for {tag}: {path}")
    dmg_name = f"WeChatMac-{tag}.dmg"
    sha_name = dmg_name + ".sha256"

    actual = sha256_of(path)
    if item["sha256"] and actual != item["sha256"]:
        raise RuntimeError(f"sha256 mismatch for {tag}: disk={actual} expected={item['sha256']}")
    size = os.path.getsize(path)
    md5 = md5_of(path)
    lastmod = formatdate(os.path.getmtime(path), usegmt=True)
    url = (f"https://github.com/{OWNER}/{REPO}/releases/download/"
           f"{urllib.parse.quote(tag)}/{urllib.parse.quote(dmg_name)}")
    title = f"Wechat For Mac {tag}" + (f" ({build})" if build else "")
    body = build_notes(tag, build, url, md5, item["sha256"], size, lastmod)

    rel = ensure_release(tag, title, body)
    have = {a["name"] for a in rel.get("assets", []) if a.get("state") == "uploaded"}

    if dmg_name in have:
        log(f"    dmg already present: {dmg_name}")
    else:
        log(f"    uploading {dmg_name} ({size / 1e6:.0f} MB) ...")
        if not upload_asset(rel["upload_url"], path, dmg_name, "application/x-apple-diskimage"):
            raise RuntimeError(f"dmg upload failed: {dmg_name}")

    if sha_name in have:
        log(f"    sha already present: {sha_name}")
    else:
        tmp = f"/tmp/{sha_name}"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(build_sha(tag, build, md5, item["sha256"], size, lastmod, url))
        log(f"    uploading {sha_name} ...")
        if not upload_asset(rel["upload_url"], tmp, sha_name, "text/plain; charset=utf-8"):
            raise RuntimeError(f"sha upload failed: {sha_name}")

    return rel["html_url"]


def is_done(tag: str, names: list) -> bool:
    rel = get_release(tag)
    if not rel:
        return False
    have = {a["name"] for a in rel.get("assets", []) if a.get("state") == "uploaded"}
    return all(n in have for n in names)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=5, help="本次发布数量（默认 5）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    items = load_items()
    log(f"唯一版本总数: {len(items)}（最老 -> 最新）")

    done = 0
    for it in items:
        tag = it["version"]
        names = [f"WeChatMac-{tag}.dmg", f"WeChatMac-{tag}.dmg.sha256"]
        if is_done(tag, names):
            log(f"SKIP 已发布: {tag}")
            continue
        if done >= args.count:
            log(f"本批完成 {done} 个；下一个待发布: {tag}")
            break
        log(f"[{done + 1}/{args.count}] 发布 {tag} (build {it['build']}) ...")
        if args.dry_run:
            done += 1
            continue
        html = publish_one(it)
        log(f"    OK -> {html}")
        done += 1

    log(f"本次共发布 {done} 个。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
