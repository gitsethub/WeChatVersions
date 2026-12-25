> ⚠️ Profitez-en tant que c'est disponible — le projet et les données peuvent être retirés à tout moment.

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

Recueille les versions officielles de WeChat pour Mac et les enregistre dans les releases.

## Pourquoi ce dépôt

Le CDN officiel de WeChat ne conserve généralement que le dernier installateur de chaque version majeure ; dès la publication d'une nouvelle version, l'ancienne est écrasée et n'est plus téléchargeable depuis le site officiel. Ce dépôt vérifie le site officiel chaque jour et archive chaque version officielle avec son numéro de build dans les Releases, afin de pouvoir revenir à une version précise ou diagnostiquer un problème à tout moment.

## Consulter les versions historiques en ligne

Pas besoin de parcourir les Releases — rendez-vous sur le **centre de téléchargement** web :

> **https://gitsethub.github.io/WeChatVersions/**

La page liste automatiquement toutes les versions historiques et propose le téléchargement en un clic des fichiers `.dmg` et `.sha256`.

## Dépôts des versions historiques de WeChat

- [Versions historiques de WeChat pour Android](https://github.com/Rodert/wechat-android-versions)
- [Versions historiques de WeChat pour Windows](https://github.com/Rodert/wechat-win-versions)
- [Versions historiques de WeChat pour macOS](https://github.com/gitsethub/WeChatVersions)
- [Versions historiques de WeChat pour Linux](https://github.com/Rodert/wechat-linux-versions)

- [Versions historiques de QQ](https://github.com/Rodert/qq-versions)

## Comment télécharger les anciens installateurs

Ce dépôt conserve tous les anciens installateurs WeChat via GitHub Releases. Pour télécharger une version :

### Utilisation

1. Ouvrez la [page Releases](https://github.com/gitsethub/WeChatVersions/releases) du dépôt.
2. Recherchez la version souhaitée dans la liste des releases (triée par ordre chronologique inverse, la plus récente en haut).
3. Ouvrez la page Release correspondante.
4. Téléchargez le fichier d'installation `.dmg`.
5. (Facultatif) Téléchargez aussi le fichier `.sha256` pour vérifier l'intégrité de l'installateur.

### Démonstration

Le GIF suivant montre le processus complet de téléchargement :

![Comment télécharger les anciens installateurs](如何下载历史安装包.gif)

## Convention des Releases

| Élément | Convention | Exemple |
| --- | --- | --- |
| Tag | Numéro de version à quatre segments (`WeChatBundleVersion`) | `4.2.2.13` |
| Titre | `Wechat For Mac <version> (<build>)` | `Wechat For Mac 4.2.2.13 (270861)` |
| Fichiers | `WeChatMac-<version>.dmg` + `.sha256` | — |
| Corps | Lignes `Key: Value`, lisibles par machine | voir ci-dessous |

Exemple de corps de Release :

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

## Utiliser sans télécharger

Les projets en aval peuvent lire directement `BuildVersion` dans le corps de la dernière Release sans télécharger l'installateur :

```bash
gh release view --repo gitsethub/WeChatVersions --json body --jq .body | grep -E 'DestVersion|BuildVersion'
```

## Journal des modifications
* 2026.02.12 : Réécriture du script en Python et suppression des fichiers et du code redondants. Après la version `4.0.5`, l'ancienne règle d'obtention du numéro de version exact ne fonctionnait plus ; elle est désormais corrigée. Si le numéro de version exact ne peut toujours pas être obtenu, le tag adoptera automatiquement le format version majeure + build (par exemple `4.0.0+build.12345`).

* 2024.10.01 : En convertissant le DMG en IMG puis en l'extrayant, il est désormais possible d'obtenir le numéro de version exact de WeChat (par exemple 3.8.9.xx). Avant cela, les deux derniers chiffres de version mineure ne pouvaient pas être obtenus ; un suffixe de date de mise à jour était donc ajouté pour distinguer les builds mineurs d'une même version majeure. Vérifiez par vous-même avant de télécharger.

Le projet utilise GitHub Actions pour détecter automatiquement chaque jour les nouvelles versions officielles de WeChat, calculer leurs valeurs Hash/MD5 et les publier dans les Releases du dépôt.

Le projet ne récupère que l'installateur Mac officiel et n'inclut pas les versions de l'App Store.

Les journaux de modifications des versions sont disponibles dans le [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true) officiel.

Projets associés :
- [Archive des versions WeChat Windows 64 bits 3.0](https://github.com/tom-snow/wechat-windows-versions)
- [Archive des versions WeChat Windows 32 bits 3.0](https://github.com/tom-snow/wechat-windows-versions-x86)
- [Archive des versions WeChat Mac 3.0 & 4.0](https://github.com/gitsethub/WeChatVersions)


*Pour toute question ou demande liée à une atteinte aux droits, veuillez ouvrir une issue.*

## Sites recommandés

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) — un outil de clonage d'applications macOS qui permet d'exécuter plusieurs instances de WeChat, QQ, WeCom, Chrome, etc.

## Remerciements

Ce projet s'appuie sur le travail des projets open source suivants. Merci :

- [zsbai/wechat-versions](https://github.com/zsbai/wechat-versions) — l'approche globale de récupération et d'archivage
- [Rodert/wechat-mac-versions](https://github.com/Rodert/wechat-mac-versions) — la page web de navigation des versions et le README multilingue
- [gclm/wechat-mac-versions](https://github.com/gclm/wechat-mac-versions) — la structure du README (présentation / convention des Releases / consommation)
