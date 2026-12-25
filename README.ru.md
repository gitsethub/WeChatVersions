> ⚠️ Пользуйтесь, пока есть возможность — проект и данные могут быть удалены в любой момент.

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

Собирает официальные версии WeChat для Mac и сохраняет их в releases.

## Зачем этот репозиторий

Официальный CDN WeChat обычно хранит только последний установщик каждой основной версии; при выпуске новой версии старая перезаписывается и больше не доступна для загрузки с официального сайта. Этот репозиторий ежедневно проверяет официальный сайт и сохраняет каждую официальную версию вместе с номером сборки в Releases, чтобы можно было в любой момент откатиться к нужной версии или заняться диагностикой.

## Просмотр исторических версий онлайн

Не нужно искать в Releases — откройте веб-версию **центра загрузок**:

> **https://gitsethub.github.io/WeChatVersions/**

Страница автоматически отображает все исторические версии и предлагает загрузку файлов `.dmg` и `.sha256` в один клик.

## Репозитории исторических версий WeChat

- [Исторические версии WeChat для Android](https://github.com/Rodert/wechat-android-versions)
- [Исторические версии WeChat для Windows](https://github.com/Rodert/wechat-win-versions)
- [Исторические версии WeChat для macOS](https://github.com/gitsethub/WeChatVersions)
- [Исторические версии WeChat для Linux](https://github.com/Rodert/wechat-linux-versions)

- [Исторические версии QQ](https://github.com/Rodert/qq-versions)

## Как скачать старые установщики

Этот репозиторий хранит все исторические установщики WeChat через GitHub Releases. Чтобы скачать версию:

### Использование

1. Откройте [страницу Releases](https://github.com/gitsethub/WeChatVersions/releases) этого репозитория.
2. Найдите нужную версию в списке releases (отсортирован в обратном хронологическом порядке, самая новая версия сверху).
3. Откройте страницу соответствующего Release.
4. Скачайте установочный файл `.dmg`.
5. (Необязательно) Скачайте также файл `.sha256`, чтобы проверить целостность установщика.

### Демонстрация

Следующий GIF показывает полный процесс загрузки:

![Как скачать старые установщики](如何下载历史安装包.gif)

## Соглашения о Releases

| Элемент | Соглашение | Пример |
| --- | --- | --- |
| Тег | Четырёхсегментный номер версии (`WeChatBundleVersion`) | `4.2.2.13` |
| Заголовок | `Wechat For Mac <версия> (<сборка>)` | `Wechat For Mac 4.2.2.13 (270861)` |
| Файлы | `WeChatMac-<версия>.dmg` + `.sha256` | — |
| Тело | Строки `Key: Value`, машиночитаемые | см. ниже |

Пример тела Release:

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

## Использование без загрузки

Проекты-потребители могут читать `BuildVersion` прямо из тела последнего Release, не скачивая установщик:

```bash
gh release view --repo gitsethub/WeChatVersions --json body --jq .body | grep -E 'DestVersion|BuildVersion'
```

## Журнал изменений
* 2026.02.12: Скрипт переписан на Python, удалены лишние файлы и код. После версии `4.0.5` прежнее правило получения точного номера версии перестало работать; это исправлено. Если точный номер версии в дальнейшем получить не удастся, тег автоматически примет формат основная версия + build (например `4.0.0+build.12345`).

* 2024.10.01: Благодаря конвертации DMG в IMG и его распаковке теперь можно получить точный номер версии WeChat (например 3.8.9.xx). Ранее последние две цифры минорной версии получить не удавалось, поэтому добавлялся суффикс с датой обновления, чтобы различать минорные сборки в пределах одной основной версии. Перед загрузкой проверяйте это самостоятельно.

Проект использует GitHub Actions, чтобы ежедневно автоматически определять новые официальные версии WeChat, вычислять их Hash/MD5 и публиковать в Releases репозитория.

Проект получает только официальный установщик для Mac и не включает версии из App Store.

Журнал изменений версий доступен в официальном [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true).

Связанные проекты:
- [Архив версий WeChat для Windows 64 бит 3.0](https://github.com/tom-snow/wechat-windows-versions)
- [Архив версий WeChat для Windows 32 бит 3.0](https://github.com/tom-snow/wechat-windows-versions-x86)
- [Архив версий WeChat для Mac 3.0 и 4.0](https://github.com/gitsethub/WeChatVersions)


*Если у вас есть вопросы или претензии по поводу нарушения прав, создайте issue.*

## Рекомендуемые сайты

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) — инструмент клонирования приложений macOS: позволяет запускать несколько экземпляров WeChat, QQ, WeCom, Chrome и других

## Благодарности

Этот проект основан на работе следующих open-source проектов. Большое спасибо:

- [zsbai/wechat-versions](https://github.com/zsbai/wechat-versions) — общий подход к сбору и архивированию
- [Rodert/wechat-mac-versions](https://github.com/Rodert/wechat-mac-versions) — веб-страница просмотра версий и многоязычный README
- [gclm/wechat-mac-versions](https://github.com/gclm/wechat-mac-versions) — структура README (описание ценности / соглашения о Releases / способ использования)
