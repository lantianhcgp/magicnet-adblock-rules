# MagicNet 国产广告拦截规则

给 [MagicNet](https://github.com/LIghtJUNction/MagicNet) 用的国产广告域名拦截规则，由 GitHub Actions 每天自动更新。

## 规则文件

| 文件 | 格式 | 用途 |
|------|------|------|
| `rules/community-ban.yaml` | `payload:` + `- DOMAIN-SUFFIX,域名` | **URL 自动更新用**。与官方 community-ban.yaml 同构，CLI 下载后解析 |
| `rules/community-ban-domain-suffix.list` | 纯域名，每行一个 | 手动放文件用，MagicNet 自动加 `DOMAIN-SUFFIX,` |
| `rules/community-ban-rules.list` | `DOMAIN-SUFFIX,域名` | Clash 经典格式，备用 |
| `rules/INFO.md` | 更新时间和统计 | 查看当前规则版本 |

## 数据来源

从 [anti-AD](https://github.com/privacy-protection-tools/anti-AD)（每日更新的广告域名库，11 万+ 域名）里，按国产厂商和广告 SDK 主域关键词筛选出约 1100 条国产广告/推送/统计域名，误伤极低。

## 在 MagicNet 里怎么用

### 方式 A：填 URL（推荐，配合自动更新）

在 MagicNet 的 `.config/magicnet/block.conf` 里设置：

```
MAGICNET_BLOCK_ENABLED=1
MAGICNET_BLOCK_COMMUNITY_ENABLED=1
MAGICNET_BLOCK_URL=https://raw.githubusercontent.com/lantianhcgp/magicnet-adblock-rules/main/rules/community-ban.yaml
```

注意：三个变量必须都在，否则整份配置作废用默认值。

### 方式 B：直接放文件

把 `rules/community-ban-domain-suffix.list` 复制到：

```
/data/adb/modules/MagicNet/.config/magicnet/community-ban-domain-suffix.list
```

## 自动更新

GitHub Actions 每天北京时间 00:00 自动重新抓取、筛选、生成并提交。也可以到 Actions 页面手动点 "Run workflow" 立即更新。

## 手动重新生成

```bash
python generate.py
```

## 误伤处理

如果某个正常 App 的资源被拦，把它的主域加到 `generate.py` 的 `WHITELIST` 集合里即可。
