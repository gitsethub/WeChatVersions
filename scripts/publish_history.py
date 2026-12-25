#!/usr/bin/env python3
"""把本机 + 三家竞品整合去重后的唯一版本，按 destVersionForMac.py 的 Release 格式
发布到 GitHub Releases。

特性：
  - 可断点续传：已存在的 tag 且资产齐全则跳过；缺资产则补齐后继续。
  - 并发上传：批内多个版本并行（--jobs），上传时实时打印进度与速度，不再空等。
  - 一次分页拉取全部 Release，本地判定已完成项，避免逐个空查。
  - 单文件一次读取同时算出 md5+sha256，省一遍磁盘读。
  - 顺序：按四段版本号数值从小到大（最老 -> 最新）。

用法：
  python3 scripts/publish_history.py --count 10 --jobs 3    # 并发发布接下来 10 个
  python3 scripts/publish_history.py --count 10 --dry-run
  python3 scripts/publish_history.py --count 20 --jobs 4    # 加大并发

依赖：/tmp/.ghtoken（GitHub Token）、/tmp/local_verified.json（本机核验结果）。
"""

import argparse
import datetime
import hashlib
import http.client
import json
import os
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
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

_PRINT_LOCK = threading.Lock()


def log(msg: str) -> None:
    with _PRINT_LOCK:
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


def list_existing() -> dict:
    """一次分页拉取全部 Release，返回 {tag: set(已上传资产名)}。"""
    result = {}
    page = 1
    while True:
        code, data = api("GET", f"{RELEASES}?per_page=100&page={page}")
        if code != 200 or not isinstance(data, list):
            break
        if not data:
            break
        for r in data:
            names = {a["name"] for a in r.get("assets", []) if a.get("state") == "uploaded"}
            result[r["tag_name"]] = names
        if len(data) < 100:
            break
        page += 1
    return result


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


def upload_asset(upload_url: str, path: str, name: str, ctype: str,
                 label: str = "", retries: int = 5) -> bool:
    """流式上传资产，实时打印进度与速度（每 2 秒一行），带重试。"""
    base = upload_url.split("{")[0]
    u = urllib.parse.urlsplit(base)
    target = u.path + "?name=" + urllib.parse.quote(name)
    size = os.path.getsize(path)
    for attempt in range(retries):
        start = time.time()
        try:
            ctx = ssl.create_default_context()
            conn = http.client.HTTPSConnection(u.netloc, timeout=180, context=ctx)
            conn.putrequest("POST", target, skip_accept_encoding=True)
            conn.putheader("Authorization", f"token {token()}")
            conn.putheader("Accept", "application/vnd.github+json")
            conn.putheader("Content-Type", ctype)
            conn.putheader("Content-Length", str(size))
            conn.putheader("User-Agent", "wechat-history-publisher")
            conn.endheaders()
            sent = 0
            last = start
            with open(path, "rb") as fh:
                while True:
                    chunk = fh.read(262144)
                    if not chunk:
                        break
                    conn.send(chunk)
                    sent += len(chunk)
                    now = time.time()
                    if now - last >= 2 and size:
                        el = max(now - start, 1e-6)
                        pct = sent * 100.0 / size
                        log(f"    {label} {pct:5.1f}%  {sent/1e6:7.1f}/{size/1e6:.0f}MB  "
                            f"{sent/el/1e6:5.2f} MB/s")
                        last = now
            resp = conn.getresponse()
            code = resp.status
            body = resp.read().decode(errors="replace")
            conn.close()
        except Exception as exc:
            log(f"    {label} 上传异常 attempt {attempt + 1}: {exc}")
            time.sleep(5 * (attempt + 1))
            continue
        if code == 201:
            el = max(time.time() - start, 1e-6)
            log(f"    {label} 100%  {size/1e6:.0f}MB  用时 {el:.1f}s  均速 {size/el/1e6:.2f} MB/s")
            return True
        if code == 422 and "already_exists" in body:
            return True
        log(f"    {label} attempt {attempt + 1} -> HTTP {code} {body[:300]}")
        time.sleep(5 * (attempt + 1))
    return False


def digests(path: str) -> tuple:
    """一次读取同时算 md5 与 sha256，返回 (md5, sha256)。"""
    h256 = hashlib.sha256()
    hmd5 = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h256.update(chunk)
            hmd5.update(chunk)
    return hmd5.hexdigest(), h256.hexdigest()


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

    md5, actual = digests(path)
    if item["sha256"] and actual != item["sha256"]:
        raise RuntimeError(f"sha256 mismatch for {tag}: disk={actual} expected={item['sha256']}")
    size = os.path.getsize(path)
    lastmod = formatdate(os.path.getmtime(path), usegmt=True)
    url = (f"https://github.com/{OWNER}/{REPO}/releases/download/"
           f"{urllib.parse.quote(tag)}/{urllib.parse.quote(dmg_name)}")
    title = f"Wechat For Mac {tag}" + (f" ({build})" if build else "")
    body = build_notes(tag, build, url, md5, item["sha256"], size, lastmod)

    rel = ensure_release(tag, title, body)
    have = {a["name"] for a in rel.get("assets", []) if a.get("state") == "uploaded"}

    if dmg_name in have:
        log(f"    [{tag}] dmg 已存在: {dmg_name}")
    else:
        log(f"    [{tag}] 开始上传 {dmg_name} ({size / 1e6:.0f} MB) ...")
        if not upload_asset(rel["upload_url"], path, dmg_name,
                            "application/x-apple-diskimage", label=tag):
            raise RuntimeError(f"dmg upload failed: {dmg_name}")

    if sha_name in have:
        log(f"    [{tag}] sha 已存在: {sha_name}")
    else:
        tmp = f"/tmp/{sha_name}"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(build_sha(tag, build, md5, item["sha256"], size, lastmod, url))
        if not upload_asset(rel["upload_url"], tmp, sha_name,
                            "text/plain; charset=utf-8", label=tag):
            raise RuntimeError(f"sha upload failed: {sha_name}")

    return rel["html_url"]


def process(item: dict):
    tag = item["version"]
    try:
        return tag, "OK", publish_one(item), None
    except Exception as exc:
        return tag, "FAIL", None, str(exc)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=10, help="本次发布数量（默认 10）")
    ap.add_argument("--jobs", type=int, default=3, help="并发上传的版本数（默认 3）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    items = load_items()
    log(f"唯一版本总数: {len(items)}（最老 -> 最新）")

    existing = list_existing()
    log(f"线上已有 Release: {len(existing)}")

    pending = []
    for it in items:
        tag = it["version"]
        names = {f"WeChatMac-{tag}.dmg", f"WeChatMac-{tag}.dmg.sha256"}
        if names.issubset(existing.get(tag, set())):
            continue
        pending.append(it)
        if len(pending) >= args.count:
            break

    if not pending:
        log("没有待发布项，全部已发布完毕。")
        return 0

    next_tag = pending[0]["version"]
    log(f"本批 {len(pending)} 个（并发 {args.jobs}），首个: {next_tag}")
    for it in pending:
        log(f"    - {it['version']} (build {it['build']})")

    if args.dry_run:
        return 0

    done = 0
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        futs = {ex.submit(process, it): it for it in pending}
        for fut in as_completed(futs):
            tag, status, html, err = fut.result()
            if status == "OK":
                done += 1
                log(f"OK   {tag} -> {html}")
            else:
                log(f"FAIL {tag}: {err}")

    log(f"本次成功发布 {done}/{len(pending)} 个。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
