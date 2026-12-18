# 01 · 仓库级 SEO

> 目标：让人在 GitHub 搜索、Google 搜索、以及"别人推荐"这三个入口都能撞见你。

## 1. About 描述（最高权重，5 分钟见效）

**公式**：`[它是什么]：[三个核心能力，顿号分隔] | [English one-liner]`

```
AI 中转站 API 验真取证工具：模型验真 · 系统提示词提取 · 上下游供应链溯源 | LLM relay API forensics: verify models, extract system prompts, trace upstream supply chains
```

- **前 100 字符决定生死**：GitHub 搜索结果与 profile 仓库卡片只显示描述的前 ~100 字符，后面全部折叠。核心检索词必须压进前 100 字符内
- 前 80 字符必须能独立成句（移动端会截断）
- 上限 350 字符（API 限制），但实用区间 100–160；中文占比高时字母数更少，够用
- 不写"最好用""一站式"——写**可验证的功能名词**
- 中英双语：GitHub 的英文用户占比高，但中文用户搜中文词

```bash
curl -s -X PATCH https://api.github.com/repos/{owner}/{repo} \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -d '{"description":"..."}'
# 注意是 PATCH；PUT 会 404
```

> 权限坑：GitHub App 的 user token（`ghu_`）通常没有 `Administration: write`，
> 改 description / topics / 改名都会 `403 Resource not accessible by integration`。
> 遇到就交给用户在网页操作——不要让 AI 死磕。

## 2. Topics（GitHub 搜索流量的直接入口，上限 20）

四类词各占 4–6 个，**不要堆同义词**：

| 类别 | 作用 | 例子 |
|---|---|---|
| 生态词 | 被"技术栈 + 需求"检索到 | `python` `cli-tool` `developer-tools` `terminal` |
| 领域大词 | 被泛需求检索到 | `security` `ai-security` `llm` `observability` |
| 竞品关联词 | 搜竞品的人撞到你 | `openai-api` `chatgpt` `claude` `deepseek` |
| 功能词 | 被精确需求检索到 | `forensics` `prompt-extraction` `api-testing` |

````bash
curl -s -X PUT https://api.github.com/repos/{owner}/{repo}/topics \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/vnd.github.mercy-preview+json" \
  -d '{"names":["python","cli-tool","llm","ai-security","openai-api","deepseek"]}'
````

选词判断：**这个词在 GitHub 搜索框里打出来，前 20 个结果里有你的竞品吗？** 有 → 值得占。

## 3. 命名一致性（长期收益最大）

`仓库名 = 包名 = 命令名 = 文档里的产品名`。

- Python：`name = "xh-forensics"` + `[project.scripts] xh = ...`
- 旧命令保留为兼容别名（`api-detective = ...`），老用户脚本不断
- 改名后 GitHub 保留 **301**：`github.com/old/repo` 与 `raw.githubusercontent.com/old/...` 都还能用
- 但**像素里的名字不会自动跳转**——README 里的图片、宣传片片尾、社交预览图都需要重做

## 4. 徽章矩阵（≤ 8 枚，别变成圣诞树）

必备 5 枚：

```
CI      https://github.com/{o}/{r}/actions/workflows/ci.yml/badge.svg
License https://img.shields.io/badge/license-MIT-{color}.svg
Runtime https://img.shields.io/badge/python-3.10%2B-blue.svg
Stars   https://img.shields.io/github/stars/{o}/{r}?style=social
Version https://img.shields.io/badge/version-1.2.3-blue.svg
```

可选：Downloads、Docs、Discord。**每多一枚，首屏的可读性就下降一点。**

## 5. 社交预览图（唯一必须手动的一步）

- 规格：**1280×640（2:1）、JPG、<1 MB**
- GitHub **没有公开 API**（REST/GraphQL 都不暴露）——只能 Settings → Social preview → Upload
- 制作：设计一张 16:9 主图，再用 `scripts/crop_social_preview.py` 居中裁成 2:1
- 图里放：产品名 + 一句话 + 一个数字；**不要放小字**（在信息流里只有拇指大
- 素材本身存 `assets/social_preview.jpg` 入库，方便下次换

## 6. GitHub 站内搜索到底索引什么（实测结论，别猜）

**默认搜索只索引 `name` / `description` / `topics` 三个字段，不索引 README 正文。**

| 查询 | 结果 |
|---|---|
| `obsidian canvas mcp` | 不命中我们的仓库（README 里写满了这几个词） |
| `obsidian canvas mcp in:readme` | 命中——但要用户主动加 `in:readme` 才会搜 README |

验证方法（自己复现，不要凭感觉）：

```bash
# 默认搜索：看前 5 名靠什么排上去的
gh api "search/repositories?q=$(python3 -c "import urllib.parse;print(urllib.parse.quote('obsidian canvas mcp'))")&per_page=5" \
  --jq '.[] | "\(.full_name) | topics=\(.topics|join(",")) | \(.description[0:60])"'
```

你几乎一定会看到：**排名靠前的每一个，description 和 topics 里都密集出现了查询词，没有一个是靠 README 排上去的。**
→ **README 写得再漂亮，对默认搜索的贡献是 0。这是一个只靠写文档永远无法解决的结构性盲区。**

### 选 topic 前先量竞争量

同一个词，仓库数差一万倍。加上 `topic:xxx` 查 `total_count` 再决定主攻哪个词：

```bash
gh api "search/repositories?q=topic%3Ajson-canvas&per_page=1" --jq '.total_count'
```

实测一例（2026-12）：

| topic | 仓库数 | 判断 |
|---|---|---|
| `thinking-canvas` | 1 | 几乎无人占，但可能也没人搜 |
| `json-canvas` | 55 | 标准名 + 低竞争 → **必加** |
| `obsidian-canvas` | 51 | 低竞争 → **必加** |
| `visual-thinking` | 74 | 低竞争 → 加 |
| `infinite-canvas` | 616 | 中等 → 可加 |
| `model-context-protocol` | 57,553 | 大池，只做归类 |
| `ai-agents` | 543,417 | 特大池，纯分类 |

**重点看「多词组合」的竞争量**，那才是能真正挤进去的战场：

```bash
# 三词组合只有 23 个仓库 → 这是可以争夺的排名位
gh api "search/repositories?q=topic%3Aobsidian%20mcp%20canvas&per_page=1" --jq '.total_count'
```

选词策略：**2–3 个低竞争的精准 topic 做主攻（挤进前 10 可行），2–3 个大池 topic 做归类（让算法知道你在哪个领域）。**

## 7. 搜索排序的真实因素（按影响排序）

1. 仓库名与描述里的关键词匹配（**前 100 字符权重最高**）
2. Topics 覆盖（尤其低竞争精准词）
3. Star / fork / 最近更新时间
4. ~~README 是否包含用户搜索的原句~~ → **默认搜索不索引 README**，只有用户加 `in:readme` 才生效。README 影响的是「进站后的转化」，不是「能不能被搜到」
5. 外部链接（awesome-list、博客、HN/Reddit 帖子）—— **搜索引擎发现新仓库的唯一可靠途径**
6. Release 与 CHANGELOG 的更新频率

> 结论：**描述和 topics 是你能立刻改的 40%，且这 40% 决定「能不能被搜到」；剩下 60% 靠外链与分发。**

## 8. 为什么搜索引擎（Google/Bing）也搜不到（补充机制）

- GitHub 的 `robots.txt` 只暴露 `sitemap_marketing.xml` 一个 sitemap，**没有任何逐仓库 sitemap**
- 仓库页本身可抓取（有 `<meta name="description">`、无 `noindex`），但**没有主动推送通道**
- 因此新仓库被外部搜索引擎发现，几乎只能靠**别处有链接指向它**（backlink）
- IndexNow 这类主动推送工具**只对自有域名有效**，`github.com` 不是你的域名，无法提交
- → 想让 Google/Bing 收录：要么自己建一个项目主页站点（如 `xxx.pages.dev`）并向它提交 IndexNow，要么去外部写文章/提 awesome-list PR 拿到反链

**自查当前是否已被搜索引擎收录**（不要用受限环境下的搜索结果当证据）：

```bash
# 查 GitHub 是否给了 noindex
curl -sI https://github.com/{owner}/{repo} | grep -i x-robots
```

## 9. 验收

- [ ] `curl /repos/{o}/{r}` 返回的 `description` 长度 40–160
- [ ] **description 前 100 字符内含至少 1 个目标检索词**（搜索结果/卡片只显示这一段）
- [ ] `/topics` 返回 ≥ 10 个，四类齐全
- [ ] 至少有 2 个 topic 通过 `topic:xxx` 查到 `total_count < 100`（低竞争可争夺）
- [ ] `homepage` 字段非空
- [ ] 社交预览图已上传（**必须人工确认**，API 查不到）
- [ ] README 首屏图片、徽章、GIF 全部 200
- [ ] 改名后旧地址 301 仍然有效
- [ ] **实测验证**：用目标词在 GitHub 搜索框里搜，自己出现在前 20 名

> 最后一条是唯一算数的验收标准。前 8 条都做完但第 9 条不过，说明词选错了或缺外链，不要宣布成功。
