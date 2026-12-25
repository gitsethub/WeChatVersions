> ⚠️ プロジェクトとデータが削除される可能性があります。今のうちにご活用ください。

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

公式サイトの Mac 版 WeChat を収集し、release に保存します。

## このリポジトリが必要な理由

WeChat 公式 CDN は通常、各大版本の最新インストーラーのみを保持しており、新バージョンが公開されると旧バージョンは上書きされ、公式サイトからダウンロードできなくなります。本リポジトリは毎日公式サイトを確認し、各公式バージョンをビルド番号とともに Releases に保存するため、いつでも特定のバージョンへ戻したり、問題の切り分けに利用できます。

## 過去バージョンをオンラインで閲覧

Releases を探す必要はありません。Web 版の**ダウンロードセンター**にアクセスしてください：

> **https://gitsethub.github.io/WeChatVersions/**

すべての過去バージョンを自動で一覧表示し、`.dmg` と `.sha256` ファイルをワンクリックでダウンロードできます。

## WeChat 過去バージョンのリポジトリ

- [Android 版 WeChat の過去バージョン](https://github.com/Rodert/wechat-android-versions)
- [Windows 版 WeChat の過去バージョン](https://github.com/Rodert/wechat-win-versions)
- [macOS 版 WeChat の過去バージョン](https://github.com/gitsethub/WeChatVersions)
- [Linux 版 WeChat の過去バージョン](https://github.com/Rodert/wechat-linux-versions)

- [QQ の過去バージョン](https://github.com/Rodert/qq-versions)

## 過去のインストーラーをダウンロードする方法

このリポジトリは GitHub Releases を通じて、すべての過去バージョンの WeChat インストーラーを保存しています。次の手順でダウンロードできます：

### 使い方

1. このリポジトリの [Releases ページ](https://github.com/gitsethub/WeChatVersions/releases) を開きます。
2. Releases 一覧から必要なバージョンを探します（新しい順に並んでおり、最新バージョンが一番上に表示されます）。
3. 該当バージョンの Release ページを開きます。
4. `.dmg` インストーラーファイルをダウンロードします。
5. （任意）`.sha256` ファイルもダウンロードして、インストーラーの整合性を確認します。

### 操作デモ

次の GIF は、ダウンロードの流れ全体を示しています。

![過去のインストーラーをダウンロードする方法](如何下载历史安装包.gif)

## Release 規約

| 項目 | 規約 | 例 |
| --- | --- | --- |
| Tag | 4 段のバージョン番号（`WeChatBundleVersion`） | `4.2.2.13` |
| タイトル | `Wechat For Mac <バージョン> (<ビルド番号>)` | `Wechat For Mac 4.2.2.13 (270861)` |
| アセット | `WeChatMac-<バージョン>.dmg` + `.sha256` | — |
| 本文 | `Key: Value` 行、機械可読 | 下記参照 |

Release 本文の例：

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

## ダウンロードせずに利用する

下流のプロジェクトはインストーラーをダウンロードせずに最新 Release 本文の `BuildVersion` を直接読み取れます：

```bash
gh release view --repo gitsethub/WeChatVersions --json body --jq .body | grep -E 'DestVersion|BuildVersion'
```

## 更新履歴
* 2026.02.12：Python でスクリプトを書き直し、不要なファイルとコードを削除しました。`4.0.5` 以降、正確なバージョン番号を取得する従来のルールが機能しなくなっていましたが、現在は修正済みです。今後も正確なバージョン番号を取得できない場合は、自動的にメジャーバージョン + build の形式（例：`4.0.0+build.12345`）を採用します。

* 2024.10.01：DMG を IMG に変換して展開することで、正確な WeChat のバージョン番号（例：3.8.9.xx）を取得できるようになりました。それ以前は末尾 2 桁の小バージョン番号を取得できなかったため、同じメジャーバージョン内の細かな差分を区別するために更新日のサフィックスを付けていました。ダウンロード前にご自身でご確認ください。

このプロジェクトは GitHub Actions を使い、毎日 WeChat **公式サイトの新バージョン**を自動検出し、Hash/MD5 値を計算してリポジトリの Release にプッシュします。

このプロジェクトは公式サイトの Mac インストーラーのみを取得し、App Store 版は含みません。

各バージョンの更新履歴は公式の [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true) を参照してください。

関連プロジェクト：
- [WeChat Windows 64bit 3.0 バージョンアーカイブ](https://github.com/tom-snow/wechat-windows-versions)
- [WeChat Windows 32bit 3.0 バージョンアーカイブ](https://github.com/tom-snow/wechat-windows-versions-x86)
- [WeChat Mac 3.0 & 4.0 バージョンアーカイブ](https://github.com/gitsethub/WeChatVersions)


*ご質問や権利侵害に関するご連絡は、issue を作成してお知らせください。*

## おすすめサイト

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) —— macOS アプリの多開（クローン）ツール。WeChat、QQ、WeCom、Chrome などのアプリを複数同時に起動できます

## 謝辞

本プロジェクトは以下のオープンソースプロジェクトの成果を活用しています。感謝します：

- [zsbai/wechat-versions](https://github.com/zsbai/wechat-versions) — 取得とアーカイブの全体的なアプローチ
- [Rodert/wechat-mac-versions](https://github.com/Rodert/wechat-mac-versions) — Web 版バージョン閲覧ページと多言語 README
- [gclm/wechat-mac-versions](https://github.com/gclm/wechat-mac-versions) — README の構成（価値説明 / Release 規約 / 利用方法）
