> ⚠️ Aprovéchalo mientras puedas: el proyecto y los datos pueden desaparecer en cualquier momento.

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

Recopila las versiones oficiales de WeChat para Mac y las guarda en releases.

## Por qué este repositorio

El CDN oficial de WeChat suele conservar solo el instalador más reciente de cada versión principal; cuando se publica una nueva versión, la anterior se sobrescribe y ya no puede descargarse desde el sitio oficial. Este repositorio comprueba el sitio oficial cada día y archiva cada versión oficial junto con su número de compilación en Releases, para poder volver a una versión concreta o solucionar problemas en cualquier momento.

## Consultar las versiones históricas en línea

No hace falta buscar en los Releases: visita el **centro de descargas** web:

> **https://gitsethub.github.io/WeChatVersions/**

La página lista automáticamente todas las versiones históricas y ofrece la descarga con un solo clic de los archivos `.dmg` y `.sha256`.

## Repositorios de versiones históricas de WeChat

- [Versiones históricas de WeChat para Android](https://github.com/Rodert/wechat-android-versions)
- [Versiones históricas de WeChat para Windows](https://github.com/Rodert/wechat-win-versions)
- [Versiones históricas de WeChat para macOS](https://github.com/gitsethub/WeChatVersions)
- [Versiones históricas de WeChat para Linux](https://github.com/Rodert/wechat-linux-versions)

- [Versiones históricas de QQ](https://github.com/Rodert/qq-versions)

## Cómo descargar instaladores históricos

Este repositorio guarda todos los instaladores históricos de WeChat mediante GitHub Releases. Para descargar una versión:

### Uso

1. Abre la [página Releases](https://github.com/gitsethub/WeChatVersions/releases) del repositorio.
2. Busca la versión que necesitas en la lista de releases (ordenada de más reciente a más antigua, con la más nueva arriba).
3. Abre la página Release correspondiente.
4. Descarga el archivo instalador `.dmg`.
5. (Opcional) Descarga también el archivo `.sha256` para verificar la integridad del instalador.

### Demostración

El siguiente GIF muestra el flujo completo de descarga:

![Cómo descargar instaladores históricos](如何下载历史安装包.gif)

## Convención de Releases

| Elemento | Convención | Ejemplo |
| --- | --- | --- |
| Tag | Número de versión de cuatro segmentos (`WeChatBundleVersion`) | `4.2.2.13` |
| Título | `Wechat For Mac <versión> (<compilación>)` | `Wechat For Mac 4.2.2.13 (270861)` |
| Archivos | `WeChatMac-<versión>.dmg` + `.sha256` | — |
| Cuerpo | Líneas `Key: Value`, legibles por máquina | ver abajo |

Ejemplo de cuerpo de Release:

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

## Consumir sin descargar

Los proyectos posteriores pueden leer `BuildVersion` directamente del cuerpo de la última Release sin descargar el instalador:

```bash
gh release view --repo gitsethub/WeChatVersions --json body --jq .body | grep -E 'DestVersion|BuildVersion'
```

## Registro de cambios
* 2026.02.12: Se reescribió el script en Python y se eliminaron archivos y código redundantes. Después de la versión `4.0.5`, la regla anterior para obtener el número de versión exacto dejó de funcionar; ya se ha corregido. Si en el futuro no se puede obtener el número de versión exacto, la etiqueta adoptará automáticamente el formato versión principal + build (por ejemplo `4.0.0+build.12345`).

* 2024.10.01: Al convertir el DMG a IMG y extraerlo, ahora se puede obtener el número de versión exacto de WeChat (por ejemplo 3.8.9.xx). Antes, no se podían obtener los dos últimos dígitos de la versión menor, por lo que se agregaba un sufijo con la fecha de actualización para distinguir las builds menores dentro de la misma versión principal. Compruébalo tú mismo antes de descargar.

El proyecto usa GitHub Actions para detectar automáticamente cada día las nuevas versiones oficiales de WeChat, calcular sus valores Hash/MD5 y publicarlos en los Releases del repositorio.

El proyecto solo obtiene el instalador Mac oficial y no incluye las versiones de la App Store.

Los registros de cambios de cada versión están disponibles en el [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true) oficial.

Proyectos relacionados:
- [Archivo de versiones de WeChat Windows 64 bits 3.0](https://github.com/tom-snow/wechat-windows-versions)
- [Archivo de versiones de WeChat Windows 32 bits 3.0](https://github.com/tom-snow/wechat-windows-versions-x86)
- [Archivo de versiones de WeChat Mac 3.0 & 4.0](https://github.com/gitsethub/WeChatVersions)


*Si tienes preguntas o inquietudes sobre infracción de derechos, abre una issue.*

## Sitios recomendados

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) — una herramienta de clonación de apps para macOS que permite ejecutar varias instancias de WeChat, QQ, WeCom, Chrome y más

## Agradecimientos

Este proyecto se basa en el trabajo de los siguientes proyectos de código abierto. Muchas gracias:

- [zsbai/wechat-versions](https://github.com/zsbai/wechat-versions) — el enfoque general de captura y archivado
- [Rodert/wechat-mac-versions](https://github.com/Rodert/wechat-mac-versions) — la página web de navegación de versiones y el README multilingüe
- [gclm/wechat-mac-versions](https://github.com/gclm/wechat-mac-versions) — la estructura del README (presentación / convención de Releases / consumo)
