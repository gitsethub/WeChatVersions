#!/usr/bin/env python3

import datetime
import hashlib
import html.parser
import os
import plistlib
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

WEBSITE_URL = "https://mac.weixin.qq.com/?t=mac&lang=zh_CN"
APPCAST_URL = "https://dldir1.qq.com/weixin/mac/mac-release.xml"
SPARKLE_NS = "http://www.andymatuschak.org/xml-namespaces/sparkle"
XML_LANG_ATTR = "{http://www.w3.org/XML/1998/namespace}lang"
BASE_DIR = Path.cwd() / "WeChatMac"
TEMP_DIR = BASE_DIR / "temp"
# WeChat.app 内 Info.plist 的固定路径：必须且只能取这一个文件，绝不匹配其它同名文件。
INFO_PLIST_INNER_PATH = "WeChat.app/Contents/Info.plist"
# 每个 Release 描述末尾追加的推荐项目（Mac 应用克隆器），中英文一行。
APPCLONER_PROMO = (
    "推荐工具：[Mac应用克隆器](https://github.com/gitsethub/AppCloner/releases)"
    " ｜ Recommended: [AppCloner for Mac](https://github.com/gitsethub/AppCloner/releases)"
)

class DownloadLinkParser(html.parser.HTMLParser):
    """
    从微信 Mac 官方网站的 HTML 中解析下载链接。
    """

    def __init__(self) -> None:
        super().__init__()
        self.link = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a" or self.link:
            return
        attrs_dict = {key: value or "" for key, value in attrs}
        classes = attrs_dict.get("class", "").split()
        if "download-button" in classes:
            self.link = attrs_dict.get("href", "").strip()

def run(
    cmd: list[str], check: bool = True, capture: bool = True
) -> subprocess.CompletedProcess:
    """
    运行子进程命令的辅助函数，默认捕获输出并检查返回码。

    Args:
        cmd (list[str]): 要执行的命令列表。
        check (bool, optional): 是否检查命令返回码。默认为 True。
        capture (bool, optional): 是否捕获命令输出。默认为 True。

    Returns:
        subprocess.CompletedProcess: 子进程执行结果。
    """
    return subprocess.run(
        cmd,
        check=check,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
    )

def log(message: str) -> None:
    """
    打印日志信息并立即刷新输出缓冲区。

    Args:
        message (str): 要打印的日志信息。
    """
    print(message, flush=True)

def fetch_download_link() -> str:
    """
    从微信 Mac 官方网站获取最新的下载链接

        Raises:
            RuntimeError: 如果在网站上未找到下载链接

        Returns:
            str: 下载链接 URL
    """
    # Fetch HTML and extract the first download link on the page.
    with urllib.request.urlopen(WEBSITE_URL) as response:
        html = response.read().decode("utf-8", errors="replace")
    parser = DownloadLinkParser()
    parser.feed(html)
    if not parser.link:
        raise RuntimeError("Download link not found on website.")
    return parser.link

def strip_leading_h2(text: str) -> str:
    """
    去掉更新说明块首的 <h2>...</h2> 版本标题。

    微信的更新说明每个语言块都会自带一个版本标题，合并多语言时需要去重。

    Args:
        text (str): 单个语言块的说明文本

    Returns:
        str: 去掉块首标题后的文本
    """
    return re.sub(
        r"^\s*<h2>.*?</h2>\s*", "", text, count=1, flags=re.IGNORECASE | re.DOTALL
    )

def extract_appcast_notes(item: ET.Element) -> str:
    """
    从 appcast 条目中提取更新说明（release notes），同时包含简体中文与英文。

    说明内容（含 <li> 条目数）完全按原文提取，不依赖固定行数；各语言块自带的版本标题会被去掉。

    Args:
        item (ET.Element): appcast 的 <item> 元素

    Returns:
        str: 更新说明文本（可能为空字符串）
    """
    descriptions: dict[str, str] = {}
    first = ""
    for desc in item.findall("description"):
        text = (desc.text or "").strip()
        if not text:
            continue
        if not first:
            first = text
        lang = (desc.get(XML_LANG_ATTR) or "").strip().lower()
        if lang and lang not in descriptions:
            descriptions[lang] = text

    # 简体中文在前、英文在后；都没有则回退到第一个非空 description。
    blocks = [descriptions[lang] for lang in ("zh-hans", "en") if lang in descriptions]
    if not blocks and first:
        blocks = [first]
    if not blocks:
        return ""

    # 去掉所有语言块自带的版本标题，避免与 Release details 中的 DestVersion 重复。
    bodies = [body for body in (strip_leading_h2(block).strip() for block in blocks) if body]
    return "\n\n".join(bodies)

def fetch_appcast() -> dict[str, str] | None:
    """
    从微信官方 appcast（mac-release.xml）获取最新版本信息。

    这是获取版本信息的优先方式；如果请求或解析失败则返回 None，由调用方回退到官网抓取。

    Returns:
        dict[str, str] | None: 包含 version/url/length/md5/pub_date/notes 的字典；失败时返回 None
    """
    try:
        request = urllib.request.Request(APPCAST_URL)
        with urllib.request.urlopen(request) as response:
            xml_text = response.read().decode("utf-8", errors="replace")
        root = ET.fromstring(xml_text)
    except Exception as exc:
        log(f"Failed to fetch appcast: {exc}")
        return None

    # 只在带 enclosure 下载链接的条目中选择版本号最高的一条。
    best: dict[str, str] | None = None
    best_key: tuple[int, ...] = ()
    for item in root.findall("./channel/item"):
        enclosure = item.find("enclosure")
        url = (enclosure.get("url") if enclosure is not None else "") or ""
        if not url.strip():
            continue
        short_version = (
            item.findtext(f"{{{SPARKLE_NS}}}shortVersionString") or ""
        ).strip()
        title = (item.findtext("title") or "").strip()
        version = short_version or title
        if not version:
            continue
        version_key = tuple(int(part) for part in re.findall(r"\d+", version))
        if best is None or version_key > best_key:
            best_key = version_key
            best = {
                "version": version,
                "build": (item.findtext(f"{{{SPARKLE_NS}}}version") or "").strip(),
                "url": url.strip(),
                "length": (enclosure.get("length") or "").strip(),
                "md5": (enclosure.get(f"{{{SPARKLE_NS}}}md5") or "").strip(),
                "pub_date": (item.findtext("pubDate") or "").strip(),
                "notes": extract_appcast_notes(item),
            }
    if best is None:
        log("No usable item found in appcast.")
        return None
    return best

def fetch_head_metadata(url: str) -> dict[str, str]:
    """
    使用 HEAD 请求从直接文件链接读取元数据。
    Args:
        url (str): 文件的直接下载链接
    Returns:
        dict[str, str]: 从 HEAD 响应中提取的元数据字典，键为小写字符串，值为对应的响应头值
    """
    # Use HEAD request to read metadata from the direct file link.
    attempts = 2
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(request) as response:
                return {key.lower(): value.strip() for key, value in response.headers.items()}
        except Exception as exc:
            last_error = exc
            if attempt < attempts:
                log(f"HEAD request failed (attempt {attempt}). Waiting before retry...")
                time.sleep(10)
    if last_error:
        log(f"HEAD request failed after {attempts} attempts: {last_error}")
        return {}

def download_with_retry(url: str, dest: Path) -> None:
    """
    下载软件包

    Args:
        url (str): 文件的直接下载链接
        dest (Path): 目标文件路径
    """
    # Keep temp files under current working directory for debugging.
    dest.parent.mkdir(parents=True, exist_ok=True)
    attempts = 2
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            run(
                [
                    "wget",
                    "--quiet",
                    "--tries",
                    "5",
                    "--waitretry",
                    "5",
                    "--retry-connrefused",
                    url,
                    "-O",
                    str(dest),
                ]
            )
            return
        except Exception as exc:
            last_error = exc
            if attempt < attempts:
                log(f"Download failed (attempt {attempt}). Waiting before retry...")
                time.sleep(10)
    if last_error:
        raise last_error

def extract_info_plist(dmg_path: Path) -> Path:
    """
    使用 7z 从 dmg 镜像中抽取 WeChat.app 的 Info.plist。

    7-Zip 内置了 DMG + APFS 的完整读取链路（>=22.00 支持 APFS，>=24.01 支持镜像内的 XZ/LZMA
    数据块），无需挂载即可在 Linux 上读取，用于替代 macOS 专用的 hdiutil。

    Args:
        dmg_path (Path): dmg 镜像文件路径

    Raises:
        RuntimeError: 7z 无法读取镜像，或镜像中未找到 Info.plist

    Returns:
        Path: 抽取出的 Info.plist 路径
    """
    extract_dir = TEMP_DIR / "dmg_extract"
    shutil.rmtree(extract_dir, ignore_errors=True)
    extract_dir.mkdir(parents=True, exist_ok=True)

    # 按写死的固定路径精确抽取：只抽出这一个文件，镜像里的其它同名文件不会被匹配。
    result = run(
        ["7z", "x", str(dmg_path), f"-o{extract_dir}", "-y", INFO_PLIST_INNER_PATH],
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to extract Info.plist from DMG: {result.stdout}")

    info_plist = extract_dir / INFO_PLIST_INNER_PATH
    if not info_plist.is_file():
        raise RuntimeError("Info.plist was not extracted from DMG.")
    return info_plist

def get_tag_from_plist(plist_path: Path) -> str:
    """
    解析 Info.plist 构建 Tag 标签

    如果 WeChatBundleVersion 存在则直接使用，否则使用 CFBundleShortVersionString 和 CFBundleVersion 组合的形式。

    Args:
        plist_path (Path): Info.plist 文件路径

    Raises:
        RuntimeError: 如果 Info.plist 文件未找到
        RuntimeError: 如果 CFBundleShortVersionString 未找到
        RuntimeError: 如果 CFBundleVersion 未找到

    Returns:
        str: 构建标签
    """
    if not plist_path.exists():
        raise RuntimeError("Info.plist not found.")
    with plist_path.open("rb") as handle:
        data = plistlib.load(handle)
    short_version = str(data.get("CFBundleShortVersionString", "")).strip()
    build = str(data.get("CFBundleVersion", "")).strip()
    version = str(data.get("WeChatBundleVersion", "")).strip()

    if not short_version:
        raise RuntimeError("CFBundleShortVersionString not found.")
    if not build:
        raise RuntimeError("CFBundleVersion not found.")
    if version:
        tag = version
    else:
        tag = f"{short_version}+build.{build}"
    return tag

def get_build_version_from_plist(plist_path: Path) -> str:
    """
    解析 Info.plist 提取构建号（BuildVersion）

    Args:
        plist_path (Path): Info.plist 文件路径

    Returns:
        str: CFBundleVersion，未找到时返回空字符串
    """
    if not plist_path.exists():
        return ""
    with plist_path.open("rb") as handle:
        data = plistlib.load(handle)
    return str(data.get("CFBundleVersion", "")).strip()

def compute_sha256(file_path: Path) -> str:
    """
    计算文件的 sha256

    Args:
        file_path (Path): 文件路径

    Returns:
        str: 文件的 sha256 值
    """
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def compute_md5(file_path: Path) -> str:
    """
    计算文件的 md5

    Args:
        file_path (Path): 文件路径

    Returns:
        str: 文件的 md5 值
    """
    digest = hashlib.md5()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def parse_release_body(body: str) -> dict[str, str]:
    """
    从 GitHub release 的 body 文本中解析出键值对信息，返回一个字典。

    Args:
        body (str): GitHub release 的 body 文本，预期包含多行 "Key: Value" 格式的内容。

    Returns:
        dict[str, str]: 从 body 中解析出的键值对字典.
    """
    info: dict[str, str] = {}
    for line in body.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        info[key.lstrip("- ").strip()] = value.strip()
    return info

def get_latest_release_info() -> dict[str, str]:
    """
    获取最新 GitHub release 的信息，返回一个包含键值对的字典。

    Returns:
        dict[str, str]: 包含最新 release 信息的字典
    """
    result = run(
        ["gh", "release", "view", "--json", "body", "--jq", ".body"], check=False
    )
    if result.returncode != 0 or not result.stdout:
        return {}
    return parse_release_body(result.stdout)

def matches_latest_head_metadata(
    download_link: str,
    remote_size: str,
    remote_last_modified: str,
    latest_info: dict[str, str],
) -> bool:
    """
    下载前预检：比对下载链接、ContentLength 与 LastModified 是否与最新 release 完全一致。
    三项必须均非空且完全相同才返回 True，用于在下载前直接跳过。

    Args:
        download_link (str): 当前下载链接
        remote_size (str): HEAD 响应中的 Content-Length
        remote_last_modified (str): HEAD 响应中的 Last-Modified
        latest_info (dict[str, str]): 最新 release 的信息字典

    Returns:
        bool: 是否可以判定为同一文件并跳过下载
    """
    latest_download_link = latest_info.get("DownloadFrom", "")
    latest_size = latest_info.get("ContentLength", "")
    latest_last_modified = latest_info.get("LastModified", "")
    return bool(
        download_link
        and latest_download_link
        and remote_size
        and latest_size
        and remote_last_modified
        and latest_last_modified
        and download_link == latest_download_link
        and remote_size == latest_size
        and remote_last_modified == latest_last_modified
    )

def tag_exists(tag: str) -> bool:
    """
    检查指定的 Git 标签是否已经存在于远程仓库中。

    Args:
        tag (str): Git 标签名称

    Returns:
        bool: 指定的 Git 标签是否存在
    """
    result = run(["gh", "release", "view", tag, "--json", "tagName"], check=False)
    return result.returncode == 0

def build_release_notes(
    tag: str,
    build_version: str,
    download_link: str,
    remote_md5: str,
    sha256_sum: str,
    remote_size: str,
    remote_last_modified: str,
    notes: str = "",
) -> str:
    """
    构建 Release 发布信息

    Args:
        tag (str): 构建版本号
        build_version (str): 构建号（BuildVersion）
        download_link (str): 下载链接
        remote_md5 (str): 远端md5的值
        sha256_sum (str): sha256的值
        remote_size (str): 文件大小
        remote_last_modified (str): 最后修改时间
        notes (str, optional): appcast 提供的更新说明。默认为空字符串

    Returns:
        str: 最终的发布信息
    """
    lines = [
        "WeChat for Mac automatic release",
        "",
        "Download and integrity details are below.",
        "",
        "Release details",
        f"- DestVersion: {tag}",
    ]
    if build_version:
        lines.append(f"- BuildVersion: {build_version}")
    lines.extend(
        [
            "",
            "Source and checksums",
            f"- DownloadFrom: {download_link}",
            f"- Md5: {remote_md5}",
            f"- Sha256: {sha256_sum}",
        ]
    )
    if remote_size:
        lines.append(f"- ContentLength: {remote_size}")
    if remote_last_modified:
        lines.append(f"- LastModified: {remote_last_modified}")
    if notes:
        # appcast 的更新说明是裸 <li>...</li>。逐条提取并转成 Markdown 列表项（"- " 前缀），
        # 与上方 Release details / Source and checksums 的 "- Key: Value" 风格保持统一。
        items = re.findall(r"<li>(.*?)</li>", notes, flags=re.IGNORECASE | re.DOTALL)
        items = [item.strip() for item in items if item.strip()]
        if not items:
            # 兜底：万一说明不是 <li> 结构，按非空行逐行处理。
            items = [line.strip() for line in notes.splitlines() if line.strip()]
        lines.extend(["", "Release Notes（更新说明）"] + [f"- {item}" for item in items])
    lines.extend(["", APPCLONER_PROMO])
    return "\n".join(lines) + "\n"

def write_sha_file(
    sha_file: Path,
    tag: str,
    build_version: str,
    download_link: str,
    sha256_sum: str,
    remote_md5: str,
    remote_size: str,
    remote_last_modified: str,
) -> None:
    """
    写入 SHA 文件

    Args:
        sha_file (Path): SHA 文件路径
        tag (str): 构建标签
        build_version (str): 构建号（BuildVersion）
        download_link (str): 下载链接
        sha256_sum (str): sha256的值
        remote_md5 (str): 远端md5的值
        remote_size (str): 文件大小
        remote_last_modified (str): 最后修改时间
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    lines = [
        f"DestVersion: {tag}",
    ]
    if build_version:
        lines.append(f"BuildVersion: {build_version}")
    lines.extend(
        [
            f"Md5: {remote_md5}",
            f"Sha256: {sha256_sum}",
        ]
    )
    if remote_size:
        lines.append(f"ContentLength: {remote_size}")
    if remote_last_modified:
        lines.append(f"LastModified: {remote_last_modified}")
    lines.extend(
        [
            f"UpdateTime: {timestamp} (UTC)",
            f"DownloadFrom: {download_link}",
        ]
    )
    sha_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main() -> int:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    try:
        force_release = os.environ.get("FORCE_RELEASE", "").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        log(f"Force release: {'true' if force_release else 'false'}")

        # Step 1: resolve download link and version, preferring the official appcast.
        log("Resolving download link from appcast...")
        appcast = fetch_appcast()
        if appcast:
            download_link = appcast["url"]
            appcast_tag = appcast["version"]
            appcast_build = appcast.get("build", "")
            log(f"Appcast version: {appcast_tag}, build: {appcast_build or 'n/a'}")
        else:
            log("Appcast unavailable, falling back to website scraping.")
            download_link = fetch_download_link()
            appcast_tag = ""
            appcast_build = ""
        log(f"Download link: {download_link}")
        appcast_notes = appcast.get("notes", "") if appcast else ""

        # Step 2: read metadata from HEAD response.
        log("Fetching HEAD metadata...")
        headers = fetch_head_metadata(download_link)
        remote_md5 = headers.get("x-cos-meta-md5", "") or (
            appcast.get("md5", "") if appcast else ""
        )
        remote_size = headers.get("content-length", "")
        remote_last_modified = headers.get("last-modified", "")
        log(
            "HEAD metadata: "
            f"md5={remote_md5 or 'n/a'}, "
            f"size={remote_size or 'n/a'}, "
            f"last_modified={remote_last_modified or 'n/a'}"
        )

        # Step 3: pre-download dedup. Fetch the latest release metadata once and use it
        # for every check — version tag (appcast), MD5, and HEAD metadata
        # (DownloadFrom/ContentLength/LastModified) — all decided before downloading.
        log("Fetching latest GitHub release info...")
        latest_info = get_latest_release_info()
        latest_md5 = latest_info.get("Md5", "")
        latest_sha256 = latest_info.get("Sha256", "")
        log(
            "Latest release: "
            f"md5={latest_md5 or 'n/a'}, "
            f"sha256={latest_sha256 or 'n/a'}, "
            f"size={latest_info.get('ContentLength') or 'n/a'}, "
            f"last_modified={latest_info.get('LastModified') or 'n/a'}"
        )

        skip_reason = ""
        if appcast_tag and tag_exists(appcast_tag):
            skip_reason = f"Version {appcast_tag} already released."
        elif remote_md5 and latest_md5 and remote_md5.lower() == latest_md5.lower():
            skip_reason = "MD5 matches the latest release."
        elif matches_latest_head_metadata(
            download_link, remote_size, remote_last_modified, latest_info
        ):
            skip_reason = (
                "HEAD metadata (DownloadFrom, ContentLength, LastModified) "
                "matches the latest release."
            )

        if skip_reason:
            if force_release:
                log(f"{skip_reason} But force release is enabled, continuing.")
            else:
                log(f"{skip_reason} Skipping download.")
                return 0
        elif appcast_tag:
            log(f"Version {appcast_tag} is not released yet.")

        # Step 4: download DMG with retry.
        log("Downloading DMG...")
        dmg_path = TEMP_DIR / "WeChatMac.dmg"
        download_with_retry(download_link, dmg_path)
        log(f"Downloaded DMG to {dmg_path}")

        # Step 5: resolve tag and build version. Use the appcast values when available,
        # otherwise extract Info.plist via 7z.
        if appcast_tag:
            tag = appcast_tag
            build_version = appcast_build
            log(f"Using tag from appcast: {tag}, build: {build_version or 'n/a'}")
        else:
            log("Extracting Info.plist from DMG with 7z...")
            plist_path = extract_info_plist(dmg_path)
            tag = get_tag_from_plist(plist_path)
            build_version = get_build_version_from_plist(plist_path)
            log(f"Detected tag: {tag}, build: {build_version or 'n/a'}")

        # Step 6: prepare release assets in workspace.
        log("Preparing release assets...")
        version_dir = BASE_DIR / tag
        version_dir.mkdir(parents=True, exist_ok=True)
        final_dmg = version_dir / f"WeChatMac-{tag}.dmg"
        shutil.copy2(dmg_path, final_dmg)

        sha256_sum = compute_sha256(final_dmg)
        log(f"Computed SHA256: {sha256_sum}")
        if not remote_md5:
            remote_md5 = compute_md5(final_dmg)
            log(f"Remote MD5 unavailable, computed local MD5: {remote_md5}")
        sha_file = version_dir / f"WeChatMac-{tag}.dmg.sha256"
        write_sha_file(
            sha_file,
            tag,
            build_version,
            download_link,
            sha256_sum,
            remote_md5,
            remote_size,
            remote_last_modified,
        )

        # SHA256 兜底去重：作为最后一道防线，两条路径都生效。真正避免重复下载靠
        # Step 3 的版本号 / MD5 / HEAD 元数据预检，这里只在下载后确认文件确实相同。
        if latest_sha256 and sha256_sum.lower() == latest_sha256.lower():
            if force_release:
                log("SHA256 matches latest release, but force release is enabled.")
            else:
                log("No new version detected by SHA256. Skipping release.")
                return 0

        if tag_exists(tag):
            suffix = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
            tag = f"{tag}_{suffix}"
        log(f"Release tag: {tag}")

        title = f"Wechat For Mac {tag}"
        if build_version:
            title = f"Wechat For Mac {tag} ({build_version})"
        notes_content = build_release_notes(
            tag,
            build_version,
            download_link,
            remote_md5,
            sha256_sum,
            remote_size,
            remote_last_modified,
            appcast_notes,
        )
        notes_file = TEMP_DIR / "release_notes.txt"
        notes_file.write_text(notes_content, encoding="utf-8")
        log(f"Release notes written to {notes_file}")

        # Step 7: publish release with assets and notes.
        log("Creating GitHub release...")
        run(
            [
                "gh",
                "release",
                "create",
                tag,
                str(final_dmg),
                str(sha_file),
                "-F",
                str(notes_file),
                "-t",
                title,
            ]
        )
        log("GitHub release created.")

        return 0
    finally:
        # Always cleanup to keep workspace tidy.
        shutil.rmtree(BASE_DIR, ignore_errors=True)
        log("Cleanup completed.")

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
