# surge-rules

把 mihomo 规则集每天转换成 Surge 规则集：域名列表输出 DOMAIN-SET，IP 列表输出 RULE-SET，生成结果提交到 `master` 分支的 `data/` 目录。

数据源：

- [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)：geosite、geoip、geo-lite
- 手动维护：my-direct、my-proxy、tailscale、tailscale-cidr，已从 [MaxMaoSu/clash-rules](https://github.com/MaxMaoSu/clash-rules) 搬入本仓库，不参与每日转换

GitHub Actions 每天北京时间 06:30 构建一次，也可以在 Actions 页面手动触发。

## 规则文件地址

域名规则集输出为 DOMAIN-SET，IP 规则集输出为 RULE-SET。`cdn.jsdelivr.net` 有 CDN 缓存，规则更新后可能延迟一段时间才生效。

my-direct、my-proxy、tailscale、tailscale-cidr 为手动维护，文件直接放在 [`data/`](data/) 下，构建不会改动。

### DOMAIN-SET

| 规则集 | 地址 |
| --- | --- |
| private | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/private.txt` |
| my-direct | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/my-direct.txt` |
| my-proxy | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/my-proxy.txt` |
| apple | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/apple.txt` |
| google-fcm | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/google-fcm.txt` |
| google-cn | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/google-cn.txt` |
| microsoft | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/microsoft.txt` |
| game-download | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/game-download.txt` |
| spotify | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/spotify.txt` |
| openai | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/openai.txt` |
| anthropic | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/anthropic.txt` |
| gfw | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/gfw.txt` |
| tld-not-cn | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/tld-not-cn.txt` |
| tailscale | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/tailscale.txt` |

### RULE-SET

| 规则集 | 地址 |
| --- | --- |
| apple-cidr | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/apple-cidr.txt` |
| telegram-cidr | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/telegram-cidr.txt` |
| private-cidr | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/private-cidr.txt` |
| cn-cidr | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/cn-cidr.txt` |
| tailscale-cidr | `https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/tailscale-cidr.txt` |

## 在 Surge 中使用

下面这段规则与原始 Clash 配置的 `rules` 顺序一致。`PROXY`、`US-PROXY` 是占位策略名，需要在 `[Proxy]` 或 `[Proxy Group]` 里创建同名策略；也可以按自己的分组改名。原配置里「规则之外」是独立的 select 组，这里并入 `PROXY`，需要单独分组时把对应行的策略改成自己的组名。

```ini
[Rule]
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/private.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/my-direct.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/my-proxy.txt,PROXY
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/apple.txt,DIRECT
RULE-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/apple-cidr.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/google-fcm.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/google-cn.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/game-download.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/spotify.txt,US-PROXY
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/openai.txt,US-PROXY
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/anthropic.txt,US-PROXY
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/gfw.txt,PROXY
RULE-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/telegram-cidr.txt,PROXY
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/microsoft.txt,DIRECT
DOMAIN-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/domain-set/tld-not-cn.txt,PROXY
RULE-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/private-cidr.txt,DIRECT
RULE-SET,https://cdn.jsdelivr.net/gh/MaxMaoSu/surge-rules@master/data/ruleset/cn-cidr.txt,DIRECT
AND,((PROTOCOL,UDP), (NOT,((PROTOCOL,QUIC)))),DIRECT
FINAL,PROXY
```

域名列表用 DOMAIN-SET，IP 列表用 RULE-SET；同一个地址不能同时作为 RULE-SET 和 DOMAIN-SET 使用。

## 维护

- 增删自动转换的规则集：修改 [`config/rules.yaml`](config/rules.yaml)，`name` 决定输出文件名。
- 修改手动列表：直接编辑 [`data/domain-set/my-direct.txt`](data/domain-set/my-direct.txt)、[`data/domain-set/my-proxy.txt`](data/domain-set/my-proxy.txt)、[`data/domain-set/tailscale.txt`](data/domain-set/tailscale.txt)、[`data/ruleset/tailscale-cidr.txt`](data/ruleset/tailscale-cidr.txt)。
- 本地构建：`pip install pyyaml && python scripts/build.py`，结果写入 `data/`。
- `data/.generated.json` 记录自动生成的文件清单，构建前据此清理旧文件，不要手动修改。
- 修改后推送 `master` 会自动触发构建，也可以手动运行 Actions 里的 `Update Surge rules`。

## 许可证

代码使用 MIT 许可证。规则数据版权归上游项目所有。
