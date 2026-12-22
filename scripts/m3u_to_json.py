#!/usr/bin/env python3
import json, re, sys, urllib.request
from collections import OrderedDict

M3U_URL = "https://raw.githubusercontent.com/sm-monirulislam/SM-IPTV/refs/heads/main/Combined_Live_TV.m3u"
OUT_FILE = "data/channels.json"

def guess_link_type(url: str) -> str:
    u = url.lower()
    if "opplex" in u: return "opplex"
    if "aynaott" in u: return "aynaott"
    if "ncare" in u: return "ncare"
    if "jagobd" in u: return "jagobd"
    if "yupp" in u or "akamaized" in u: return "cdn"
    if "tangotv" in u: return "tangotv"
    if "pishow" in u: return "pishow"
    if "sofast" in u: return "sofast"
    return "none"

def norm_group(g: str) -> str:
    g = (g or "").strip()
    # fix common typos in the source playlist
    fixes = {"Bnagla": "Bangla", "Discover Pikstan": "Discover Pakistan"}
    return fixes.get(g, g) or "Other"

def parse_m3u(text: str):
    channels = OrderedDict()  # key: (group, name) -> dict
    lines = text.splitlines()
    i = 0
    extinf_re = re.compile(r'#EXTINF:-1(.*),(.*)$')
    attr_re = re.compile(r'([\w-]+)="([^"]*)"')

    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("#EXTINF"):
            m = extinf_re.match(line)
            if not m:
                i += 1; continue
            attrs = dict(attr_re.findall(m.group(1)))
            name = (attrs.get("tvg-name") or m.group(2)).strip()
            logo = attrs.get("tvg-logo", "").strip()
            group = norm_group(attrs.get("group-title", "Other"))

            # find next non-comment line = URL
            i += 1
            url = ""
            while i < len(lines):
                nxt = lines[i].strip()
                if nxt and not nxt.startswith("#"):
                    url = nxt; break
                i += 1

            if not url:
                i += 1; continue

            key = (group, name.lower())
            if key not in channels:
                channels[key] = {
                    "channel_name": name,
                    "channel_logo": logo,
                    "group_title": group,
                    "channel_links": []
                }
            # avoid duplicate URLs
            if all(l["channel_url"] != url for l in channels[key]["channel_links"]):
                channels[key]["channel_links"].append({
                    "link_title": name,
                    "channel_url": url,
                    "link_type": guess_link_type(url)
                })
        i += 1

    return list(channels.values())

def main():
    print(f"Fetching {M3U_URL} ...")
    req = urllib.request.Request(M3U_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = r.read().decode("utf-8", errors="ignore")

    data = parse_m3u(text)
    print(f"Parsed {len(data)} channels, {sum(len(c['channel_links']) for c in data)} links")

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Wrote {OUT_FILE}")

if __name__ == "__main__":
    main()
