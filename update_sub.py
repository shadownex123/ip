import base64
import os
import requests

ips_url = "https://raw.githubusercontent.com/rqzbeh/rqzbeh-wp/refs/heads/main/clean-ips.json"

base_config = (
    "vless://34283924-b06e-4bc8-866a-2bad50ad5c93@{host_ip}"
    "?path=%2F&security=tls&encryption=none&insecure=0"
    "&host=revecity.pages.dev&fp=chrome&type=ws&allowInsecure=0"
    "&sni=revecity.pages.dev#CF%E5%AE%98%E6%96%B9%E4%BC%98%E9%80%89-{index}"
)

resp = requests.get(ips_url, timeout=30)
resp.raise_for_status()
data = resp.json()

# پشتیبانی از لیست ساده یا لیست دیکشنری
raw_ips = data if isinstance(data, list) else data.get("ips", [])

configs = []
for i, item in enumerate(raw_ips, start=1):
    ip = item.get("ip") if isinstance(item, dict) else item
    if not ip:
        continue
    ip = str(ip).strip()
    host_ip = f"[{ip}]" if ":" in ip else ip
    configs.append(base_config.format(host_ip=host_ip, index=i))

if not configs:
    raise RuntimeError("No valid IPs found in clean-ips.json")

full_text = "\n".join(configs)
encoded_sub = base64.b64encode(full_text.encode("utf-8")).decode("ascii")

os.makedirs("sub", exist_ok=True)
with open("sub/config", "w", encoding="utf-8") as f:
    f.write(encoded_sub)
