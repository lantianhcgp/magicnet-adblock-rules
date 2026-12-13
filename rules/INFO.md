# MagicNet 国产广告拦截规则

- 自动更新时间：2026-12-13 22:29:02 UTC+8
- 数据源：anti-AD（每日更新）
- 上游域名总数：111109
- 国产广告域名（已筛选）：1132

## 用法

纯域名版 `community-ban-domain-suffix.list` 放到：
`/data/adb/modules/MagicNet/.config/magicnet/community-ban-domain-suffix.list`

或在 MagicNet 的 `block.conf` 里设置：
`MAGICNET_BLOCK_URL=https://raw.githubusercontent.com/lantianhcgp/magicnet-adblock-rules/main/rules/community-ban-domain-suffix.list`
