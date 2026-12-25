> ⚠️ 为避免项目 & 数据被和谐，且用且珍惜。

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

收集官网 Mac 微信版本并保存至release。

## 在线浏览历史版本

无需翻找 Releases，直接访问网页版**版本下载中心**：

> **https://gitsethub.github.io/WeChatVersions/**

网页自动列出所有历史版本，并提供 `.dmg` 与 `.sha256` 文件的一键下载。

## 微信历史版本仓库

- [Android 微信历史版本](https://github.com/Rodert/wechat-android-versions)
- [Windows 微信历史版本](https://github.com/Rodert/wechat-win-versions)
- [macOS 微信历史版本](https://github.com/gitsethub/WeChatVersions)
- [Linux 微信历史版本](https://github.com/Rodert/wechat-linux-versions)

- [QQ历史版本](https://github.com/Rodert/qq-versions)

## 如何下载历史安装包

本仓库通过 GitHub Releases 保存所有历史版本的微信安装包。按照以下步骤即可下载：

### 使用说明

1. 进入本仓库的 [Releases 页面](https://github.com/gitsethub/WeChatVersions/releases)
2. 在 Releases 列表中找到你需要的版本（按时间倒序排列，最新版本在顶部）
3. 点击进入对应版本的 Release 页面
4. 下载对应的 `.dmg` 安装包文件
5. （可选）同时下载 `.sha256` 文件来验证安装包的完整性

### 操作演示

下面的动图展示了完整的下载流程：

![如何下载历史安装包.gif](如何下载历史安装包.gif)

## 更新日志
* 2026.2.12：使用python重写脚本，移除冗余文件和代码。在`4.0.5`版本后，之前获取精确版本号的规则失效，目前已修复；未来如果继续出现无法获取精确版本号则会自动采用大版本+build的形式（如`4.0.0+build.12345`）。

* 2024.10.1：通过转换dmg为img后解压，获取精确的微信版本号（例如：3.8.9.xx）；在此之前，后两位小版本号无法获取，所以通过添加更新日期后缀来区分大版本中的小版本，需在下载前自行判断。

项目使用 Github Action 每天自动检测微信**官网新版本更新**，计算 Hash/MD5 值并推送至仓库 Release。

项目仅抓取官网的Mac安装包，并不包含App Store中的版本。

各版本更新日志可参见官网 [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true)

相关项目：
- [微信 Windows 64 位 3.0 版本存档](https://github.com/tom-snow/wechat-windows-versions)
- [微信 Windows 32 位 3.0 版本存档](https://github.com/tom-snow/wechat-windows-versions-x86)
- [微信 Mac 3.0 & 4.0 版本存档](https://github.com/gitsethub/WeChatVersions)


*如有问题/侵权，请直接提交 issue 告知。*

## 推荐站点

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) —— 我们的另一个项目
