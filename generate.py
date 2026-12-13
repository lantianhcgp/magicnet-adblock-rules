#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MagicNet 国产广告拦截规则生成器
从 anti-AD 每日更新的域名库里筛出国产广告/推送/统计域名，
转换成 MagicNet 社区规则格式（DOMAIN-SUFFIX,域名）。
由 GitHub Actions 每天定时运行。
"""
import urllib.request
import re
import os
import sys
from datetime import datetime, timezone, timedelta

ANTIAD_URL = "https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/master/anti-ad-domains.txt"

# 国产厂商 / 国内广告 SDK / 推送统计 主域关键词
CN_KEYWORDS = [
    "baidu", "tencent", "miui", "xiaomi", "huawei", "hicloud", "honor",
    "oppo", "vivo", "meizu", "umeng", "getui", "jpush", "baichuan",
    "toutiao", "bytedance", "douyin", "kuaishou", "kwai", "weibo", "sina",
    "alibaba", "taobao", "tmall", "alipay", "jd.com", "jingdong",
    "pinduoduo", "meituan", "dianping", "ele.me", "qihoo", "360.cn",
    "sohu", "ifeng", "netease", "163.com", "126.com", "kugou", "kuwo",
    "migu", "gdt.", "qzs.", "e.qq.com", "mintegral", "mopub", "admob",
    "applovin", "vungle", "unityads", "2345", "sohu", "sogou",
]

# 误伤白名单：这些是正常服务，即使命中关键词也不拦
WHITELIST = {
    "qq.com", "weixin.qq.com", "weibo.com", "taobao.com", "tmall.com",
    "alipay.com", "jd.com", "baidu.com", "mi.com", "xiaomi.com",
    "huawei.com", "honor.com", "vivo.com", "oppo.com", "douyin.com",
}


def fetch_domains():
    req = urllib.request.Request(ANTIAD_URL, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=90).read().decode("utf-8", errors="replace")
    domains = []
    pat = re.compile(r"^(\|\|)?([a-zA-Z0-9][a-zA-Z0-9.\-]*\.[a-zA-Z]{2,})(\^)?$")
    for line in raw.split("\n"):
        line = line.strip()
        if not line or line.startswith("!"):
            continue
        m = pat.match(line)
        if m:
            domains.append(m.group(2).lower())
    return sorted(set(domains))


def core_domain(d):
    parts = d.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else d


def select(domains):
    out = []
    for d in domains:
        if d in WHITELIST or core_domain(d) in WHITELIST:
            continue
        if any(k in d for k in CN_KEYWORDS):
            out.append(d)
    return sorted(set(out))


def main():
    domains = fetch_domains()
    if len(domains) < 10000:
        print(f"ERROR: anti-AD 域名数异常偏少 ({len(domains)})，放弃更新", file=sys.stderr)
        sys.exit(1)
    sel = select(domains)
    if len(sel) < 500:
        print(f"ERROR: 筛选后域名数异常偏少 ({len(sel)})，放弃更新", file=sys.stderr)
        sys.exit(1)

    os.makedirs("rules", exist_ok=True)
    # 文件1：纯域名列表 -> community-ban-domain-suffix.list（MagicNet 自动加 DOMAIN-SUFFIX）
    with open("rules/community-ban-domain-suffix.list", "w", encoding="utf-8") as f:
        f.write("\n".join(sel) + "\n")
    # 文件2：Clash 经典格式 -> community-ban-rules.list
    with open("rules/community-ban-rules.list", "w", encoding="utf-8") as f:
        f.writelines(f"DOMAIN-SUFFIX,{d}\n" for d in sel)
    # 文件3：MagicNet 社区规则 URL 下载格式（payload: + - DOMAIN-SUFFIX,xxx）
    # 与官方 community-ban.yaml 完全同构，CLI 下载后解析 payload 写入规则集
    with open("rules/community-ban.yaml", "w", encoding="utf-8") as f:
        f.write("payload:\n")
        f.writelines(f"- DOMAIN-SUFFIX,{d}\n" for d in sel)

    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S UTC+8")
    with open("rules/INFO.md", "w", encoding="utf-8") as f:
        f.write(f"# MagicNet 国产广告拦截规则\n\n")
        f.write(f"- 自动更新时间：{now}\n")
        f.write(f"- 数据源：anti-AD（每日更新）\n")
        f.write(f"- 上游域名总数：{len(domains)}\n")
        f.write(f"- 国产广告域名（已筛选）：{len(sel)}\n\n")
        f.write("## 用法\n\n")
        f.write("纯域名版 `community-ban-domain-suffix.list` 放到：\n")
        f.write("`/data/adb/modules/MagicNet/.config/magicnet/community-ban-domain-suffix.list`\n\n")
        f.write("或在 MagicNet 的 `block.conf` 里设置：\n")
        f.write("`MAGICNET_BLOCK_URL=https://raw.githubusercontent.com/lantianhcgp/magicnet-adblock-rules/main/rules/community-ban.yaml`\n")

    print(f"OK 上游 {len(domains)} 域名 -> 精选 {len(sel)} 条")
    print(f"输出: rules/community-ban-domain-suffix.list, rules/community-ban-rules.list, rules/INFO.md")


if __name__ == "__main__":
    main()
