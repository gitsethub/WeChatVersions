> ⚠️ Treasure it while it lasts — the project & data may be taken down at any time.

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

Collects official WeChat for Mac versions and saves them to releases.

## Why This Repository

WeChat's official CDN usually keeps only the latest installer of each major version; once a new version is published, the old one is overwritten and can no longer be downloaded from the official site. This repository checks the official site every day and archives every official version together with its build number into Releases, so you can roll back to a specific version or troubleshoot at any time.

## Browse Historical Versions Online

No need to dig through Releases — visit the web-based **download center**:

> **https://gitsethub.github.io/WeChatVersions/**

The page automatically lists all historical versions and offers one-click downloads of the `.dmg` and `.sha256` files.

## WeChat Historical Version Repositories

- [Android WeChat historical versions](https://github.com/Rodert/wechat-android-versions)
- [Windows WeChat historical versions](https://github.com/Rodert/wechat-win-versions)
- [macOS WeChat historical versions](https://github.com/gitsethub/WeChatVersions)
- [Linux WeChat historical versions](https://github.com/Rodert/wechat-linux-versions)

- [QQ historical versions](https://github.com/Rodert/qq-versions)

## How to Download Historical Installers

This repository stores all historical WeChat installers through GitHub Releases. To download a version:

### Usage

1. Open the repository [Releases page](https://github.com/gitsethub/WeChatVersions/releases).
2. Find the version you need in the release list (sorted in reverse chronological order, newest at the top).
3. Open the corresponding Release page.
4. Download the `.dmg` installer file.
5. (Optional) Also download the `.sha256` file to verify installer integrity.

### Demo

The following GIF shows the complete download flow:

![How to download historical installers](如何下载历史安装包.gif)

## Release Convention

| Item | Convention | Example |
| --- | --- | --- |
| Tag | Four-segment version (`WeChatBundleVersion`) | `4.2.2.13` |
| Title | `Wechat For Mac <version> (<build>)` | `Wechat For Mac 4.2.2.13 (270861)` |
| Assets | `WeChatMac-<version>.dmg` + `.sha256` | — |
| Body | `Key: Value` lines, machine-readable | see below |

Example release body:

```text
Release details
- DestVersion: 4.2.2.13
- BuildVersion: 270861

Source and checksums
- DownloadFrom: https://dldir1.qq.com/...
- Md5: ...
- Sha256: ...
- ContentLength: ...
- LastModified: ...
```

## Consuming Without Downloading

Downstream projects can read `BuildVersion` directly from the latest release body without downloading the installer:

```bash
gh release view --repo gitsethub/WeChatVersions --json body --jq .body | grep -E 'DestVersion|BuildVersion'
```

## Changelog
* 2026.02.12: Rewrote the script in Python and removed redundant files and code. After version `4.0.5`, the previous rule for obtaining the exact version number stopped working; this has been fixed. If the exact version number cannot be obtained in the future, the tag will automatically fall back to the major version + build format (e.g. `4.0.0+build.12345`).

* 2024.10.01: By converting the DMG to IMG and extracting it, the exact WeChat version number (e.g. 3.8.9.xx) can now be obtained. Before that, the last two minor version digits could not be obtained, so an update-date suffix was added to distinguish minor builds under the same major version; please judge for yourself before downloading.

The project uses GitHub Actions to automatically detect new official WeChat releases every day, calculate their Hash/MD5 values, and push them to repository Releases.

The project only fetches the official Mac installer and does not include versions from the App Store.

Version changelogs are available in the official [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true).

Related projects:
- [WeChat Windows 64-bit 3.0 version archive](https://github.com/tom-snow/wechat-windows-versions)
- [WeChat Windows 32-bit 3.0 version archive](https://github.com/tom-snow/wechat-windows-versions-x86)
- [WeChat Mac 3.0 & 4.0 version archive](https://github.com/gitsethub/WeChatVersions)


*If you have any questions or concerns about infringement, please open an issue.*

## Recommended Sites

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) — a macOS app cloning tool that lets you run multiple instances of WeChat, QQ, WeCom, Chrome and more

## Acknowledgments

This project builds on the work of the following open-source projects. Many thanks:

- [zsbai/wechat-versions](https://github.com/zsbai/wechat-versions) — the overall scraping and archiving approach
- [Rodert/wechat-mac-versions](https://github.com/Rodert/wechat-mac-versions) — the web version browser and multilingual README
- [gclm/wechat-mac-versions](https://github.com/gclm/wechat-mac-versions) — the README structure (value proposition / release convention / consumption)
