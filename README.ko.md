> ⚠️ 프로젝트와 데이터가 삭제될 수 있으니, 있을 때 아껴 쓰세요.

# Wechat For Macos Version Archive

<sub>语言 / Languages: [简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Русский](README.ru.md) · [한국어](README.ko.md)</sub>

공식 사이트의 Mac용 WeChat 버전을 수집하여 release에 저장합니다.

## 이 저장소가 필요한 이유

WeChat 공식 CDN은 보통 각 메이저 버전의 최신 설치 패키지만 보관하며, 새 버전이 공개되면 이전 버전은 덮어써져 공식 사이트에서 더 이상 내려받을 수 없습니다. 이 저장소는 매일 공식 사이트를 확인하여 각 공식 버전을 빌드 번호와 함께 Releases에 보관하므로, 언제든 특정 버전으로 되돌리거나 문제를 진단할 수 있습니다.

## 이전 버전 온라인으로 보기

Releases를 찾아볼 필요 없이 웹 버전 **다운로드 센터**에 접속하세요:

> **https://gitsethub.github.io/WeChatVersions/**

모든 이전 버전을 자동으로 나열하고 `.dmg`와 `.sha256` 파일을 클릭 한 번으로 내려받을 수 있습니다.

## WeChat 이전 버전 저장소

- [Android용 WeChat 이전 버전](https://github.com/Rodert/wechat-android-versions)
- [Windows용 WeChat 이전 버전](https://github.com/Rodert/wechat-win-versions)
- [macOS용 WeChat 이전 버전](https://github.com/gitsethub/WeChatVersions)
- [Linux용 WeChat 이전 버전](https://github.com/Rodert/wechat-linux-versions)

- [QQ 이전 버전](https://github.com/Rodert/qq-versions)

## 이전 설치 패키지 다운로드 방법

이 저장소는 GitHub Releases를 통해 모든 이전 버전의 WeChat 설치 패키지를 보관합니다. 다음 단계에 따라 다운로드할 수 있습니다.

### 사용 방법

1. 이 저장소의 [Releases 페이지](https://github.com/gitsethub/WeChatVersions/releases)를 엽니다.
2. Releases 목록에서 필요한 버전을 찾습니다(최신순으로 정렬되어 있으며 최신 버전이 맨 위에 있습니다).
3. 해당 버전의 Release 페이지를 엽니다.
4. `.dmg` 설치 패키지 파일을 다운로드합니다.
5. (선택) `.sha256` 파일도 함께 다운로드하여 설치 패키지의 무결성을 확인합니다.

### 데모

아래 GIF는 전체 다운로드 과정을 보여 줍니다.

![이전 설치 패키지 다운로드 방법](如何下载历史安装包.gif)

## Release 규칙

| 항목 | 규칙 | 예시 |
| --- | --- | --- |
| Tag | 네 자리 버전 번호(`WeChatBundleVersion`) | `4.2.2.13` |
| 제목 | `Wechat For Mac <버전> (<빌드 번호>)` | `Wechat For Mac 4.2.2.13 (270861)` |
| 자산 | `WeChatMac-<버전>.dmg` + `.sha256` | — |
| 본문 | `Key: Value` 행, 기계 판독 가능 | 아래 참조 |

Release 본문 예시:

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

## 다운로드 없이 사용하기

다운스트림 프로젝트는 설치 패키지를 내려받지 않고 최신 Release 본문의 `BuildVersion`을 바로 읽을 수 있습니다:

```bash
gh release view --repo gitsethub/WeChatVersions --json body --jq .body | grep -E 'DestVersion|BuildVersion'
```

## 변경 로그
* 2026.02.12: 스크립트를 Python으로 다시 작성하고 불필요한 파일과 코드를 제거했습니다. `4.0.5` 버전 이후 정확한 버전 번호를 가져오는 기존 규칙이 작동하지 않았으며, 현재 수정되었습니다. 앞으로도 정확한 버전 번호를 가져올 수 없으면 자동으로 메이저 버전 + build 형식(예: `4.0.0+build.12345`)을 사용합니다.

* 2024.10.01: DMG를 IMG로 변환한 뒤 압축을 풀어 정확한 WeChat 버전 번호(예: 3.8.9.xx)를 가져올 수 있게 되었습니다. 그 이전에는 마지막 두 자리 마이너 버전 번호를 가져올 수 없어, 같은 메이저 버전 안의 세부 빌드를 구분하기 위해 업데이트 날짜 접미사를 추가했습니다. 다운로드하기 전에 직접 확인해 주세요.

이 프로젝트는 GitHub Actions를 사용하여 매일 WeChat **공식 사이트의 새 버전**을 자동으로 감지하고, Hash/MD5 값을 계산하여 저장소 Release에 푸시합니다.

이 프로젝트는 공식 사이트의 Mac 설치 패키지만 가져오며, App Store 버전은 포함하지 않습니다.

각 버전의 변경 로그는 공식 [changelog](https://weixin.qq.com/cgi-bin/readtemplate?lang=zh_CN&t=weixin_faq_list&head=true)를 참고하세요.

관련 프로젝트:
- [WeChat Windows 64비트 3.0 버전 아카이브](https://github.com/tom-snow/wechat-windows-versions)
- [WeChat Windows 32비트 3.0 버전 아카이브](https://github.com/tom-snow/wechat-windows-versions-x86)
- [WeChat Mac 3.0 & 4.0 버전 아카이브](https://github.com/gitsethub/WeChatVersions)


*질문이나 권리 침해 관련 문제가 있으면 issue로 알려 주세요.*

## 추천 사이트

- [AppCloner](https://github.com/gitsethub/AppCloner/releases) — macOS 앱 복제(다중 실행) 도구로, WeChat·QQ·WeCom·Chrome 등의 앱을 여러 개 동시에 실행할 수 있습니다

## 감사의 글

이 프로젝트는 다음 오픈소스 프로젝트의 성과를 활용했습니다. 감사합니다:

- [zsbai/wechat-versions](https://github.com/zsbai/wechat-versions) — 수집 및 보관 전반의 접근 방식
- [Rodert/wechat-mac-versions](https://github.com/Rodert/wechat-mac-versions) — 웹 버전 열람 페이지와 다국어 README
- [gclm/wechat-mac-versions](https://github.com/gclm/wechat-mac-versions) — README 구성(가치 설명 / Release 규칙 / 사용 방법)
