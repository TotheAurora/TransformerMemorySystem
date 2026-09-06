"""换机网络修复脚本(入库副本) —— 本文件仅作"存档/可重建",不直接生效。

生效方式:复制到当前 venv 的 site-packages 下并改名 sitecustomize.py:
    copy scripts\\sitecustomize_net_fix.py .venv\\Lib\\site-packages\\sitecustomize.py
(python 启动时自动 import sitecustomize,由此全局生效。)

解决的问题(见 docs/env/SETUP_env_rebuild.md §5.2.1):
1) 本机 IPv6 路由黑洞 → 过滤 socket.getaddrinfo 只留 IPv4。
2) Windows 注册表系统代理 127.0.0.1:7890 干扰 python(httpx/urllib 读到,模型下载 SSL EOF)
   → 把 urllib.request.getproxies 打成返回 {} ,让 httpx/urllib 都认为"无代理",走 IPv4 直连。

撤销:删除 .venv/Lib/site-packages/sitecustomize.py 即可。
"""
import socket
import urllib.request

# --- 1) 强制 IPv4 ---
_orig_getaddrinfo = socket.getaddrinfo


def _ipv4_only_getaddrinfo(*args, **kwargs):
    family = kwargs.get("family")
    if family is None and len(args) >= 4:
        family = args[3]
    if family == socket.AF_INET6:
        return _orig_getaddrinfo(*args, **kwargs)  # 尊重显式 IPv6 请求
    results = _orig_getaddrinfo(*args, **kwargs)
    return [r for r in results if r[0] != socket.AF_INET6]


socket.getaddrinfo = _ipv4_only_getaddrinfo

# --- 2) 屏蔽注册表/系统代理 ---
urllib.request.getproxies = lambda: {}
urllib.request.getproxies_environment = lambda: {}
