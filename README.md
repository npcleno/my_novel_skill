# my-novel：个人小说创作与扒榜技能（安装说明）

> 版本 v1.20.0 ｜ 更新日期 2027-01-01
> 一句话：把 story-* 写作技能按个人规则编排起来的总控层——个人规则库 + 对话写法 + 扒榜规范 + 开书前自检 + 规则同步协议。

---

## 1. 包内是什么

```
my-novel/
├── SKILL.md                    # 总控与路由（入口）
├── README.md                   # 本安装说明
├── references/
│   ├── rulebook.md             # 个人规则库（W/D/S/C/X/Q/G 七区，开工必读）
│   ├── experience-long.md      # 长篇经验库（LE-01~LE-06：完本签约、书名、读者画像、前三章）
│   ├── experience-short.md     # 短篇经验库（SE-01~SE-18：平台口径、导语格式、修改经验、平台分流、逐句通读对齐、驳回与改投口径、节奏重构量化口径、爽点落差引擎与四格卡）
│   ├── experience-overseas.md  # 海外短篇经验库（OE-01~OE-21：人设剧情 + 投稿硬门槛、三方核查、稿费结算、平台红线）
│   ├── dialogue-craft.md       # 对话写法手册（公式、模板、词表）
│   ├── suspense-craft.md       # 悬念写法速查（H-01~H-89：8 类钩子 + 按场景选钩子）
│   ├── ranking-scan.md         # 扒榜输出规范
│   ├── rule-evolution.md       # 反馈→规则的沉淀协议
│   └── changelog.md            # 规则变更日志（只追加）
└── scripts/
    ├── check-dialogue.py       # 对话质量自检脚本（仅用 Python 标准库）
    └── check-setting-refs.py   # 设定条目反查脚本（W-14：索引 × 正文，条目 → 节号＋次数）
```

纯文本 + 两个 Python 脚本，无第三方依赖，不联网，不含任何绝对路径。

## 2. 前置条件（重要）

本技能是**规则层与编排层**，不自己实现写作流程。它需要这些技能同时在位才能完整工作：

- 全套 `story-*`：`story-long-write` / `story-short-write` / `story-long-scan` / `story-short-scan` / `story-long-analyze` / `story-short-analyze` / `story-deslop` / `story-review` / `story-import` / `story-cover` / `story-publish` / `story-setup` / `story`
- `browser-cdp`（抓榜需要登录态时由扫榜技能按需调用）

缺了它们，本技能仍可被加载（规则库、对话手册、自检脚本照常用），但「写小说 / 扒榜 / 拆文」等路由会找不到执行入口。请先把 `story-suite` 技能包解压到同一个 skills 目录，再装本包。

## 3. 安装

把 `my-novel/` 整个文件夹放到对应工具的 skills 目录：

| 工具 | skills 目录 | 解压后应看到 |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/` | `~/.workbuddy/skills/my-novel/SKILL.md` |
| CodeBuddy | `~/.codebuddy/skills/` | `~/.codebuddy/skills/my-novel/SKILL.md` |
| Claude Code 等 Agent Skills 工具 | `~/.claude/skills/` | `~/.claude/skills/my-novel/SKILL.md` |

- Windows 的 `~` 一般是 `C:\Users\<用户名>`。
- 注意只保留**一层** `my-novel/`：不要解成 `my-novel/my-novel/SKILL.md`。
- `SKILL.md` 的 frontmatter 里 `name: my-novel` 必须与文件夹名一致。
- 命令行安装：

```bash
mkdir -p ~/.codebuddy/skills
unzip my-novel-skill.zip -d ~/.codebuddy/skills/   # 资料库「个人写作助手skill」文件夹里的固定包名
# 或先解压到临时目录，再把 my-novel 文件夹整体复制过去
```

## 4. 验证是否装好

1. 检查文件：`ls ~/.codebuddy/skills/my-novel` 应看到 `SKILL.md`、`references/`、`scripts/`、`README.md`。
2. 跑自检脚本（任一 md 文件即可）：

```bash
python3 ~/.codebuddy/skills/my-novel/scripts/check-dialogue.py ~/某章节.md
# 设定反查（改设定前先跑）：
python3 ~/.codebuddy/skills/my-novel/scripts/check-setting-refs.py ~/正文.md ~/设定索引.md
```

3. 对 AI 说 `/my-novel`，能看到四个选项（扒个榜找选题 / 写或接着写小说 / 拆一本书 / 改一段稿），说明加载成功。

## 5. 怎么用

- 写小说：`/my-novel` 或直接说「按我的规则写…」「写篇短篇…」「续写第 N 节」
- 扒榜：说「扒榜 / 扫榜 / 什么火」。未指定平台时默认番茄长篇（阅读榜/新书榜/书库新书）+ 短篇榜单（规则 S-07）
- 拆文、去 AI 味、审稿、封面、发布资料：照常描述即可，自动路由到对应 `story-*`
- 更新规则：说「记住这条 / 以后都…」。AI 会先给候选规则和影响范围，**等你确认后**才写入 `rulebook.md` 并记 `changelog.md`
- 改设定 / 改事实前：作品目录备好 `设定索引.md`（`条目｜类别｜内容｜检索词` 四列），说「跑一下设定反查」或直接跑 `check-setting-refs.py`，列出每条设定出现在哪些节（W-14）

## 6. 规则库速览（详见 `references/rulebook.md`）

| 分区 | 内容 | 编号 |
|---|---|---|
| A 写作总则 | 先读规则库、停点不越界、歧义先复述、揭底后机制须交代、改事实必回查全书、改前读上下文、改后核落地、交付前五项回查与语病自查、概括句落地、信息差与知情边界逐节锁定、回溯引用须核事件本身、设定编号建索引与反查、设定四层分区（正典／当前状态／历史正文／意图） | W-01~W-15 |
| B 对话规则 | 三不三要、万能公式、禁裸标签、语言指纹、口语化、交付前跑脚本与格式体检、改稿留底可回退、按轮次整组回退、交付前脚本必跑 | D-01~D-13 |
| C 扒榜规则 | 单本不算趋势、不跨平台比、不编数据、事实/推断/假设分层、默认番茄 | S-01~S-07 |
| D 交付协作 | 只做授权范围、交付说明写清改动与停点、确认后才改规则库、经本技能编排、派生交付物同回合同步、规范中文标点、短篇平台分流（爽文番茄／悲文盐言）、改版即同步资料库、不承诺过检测、多机 git 同步、改稿留底可回退、数据边界明示 | C-01~C-14 |
| E 禁止项 | 不虚构数据、不照搬模板、不擅自改规则 | X-01~X-03 |
| F 开书前自检 | 防签约驳回 15 项：前三节节奏、爽点密度、冲突不节内化解、机制贯穿、女主输不起、男主不兜底、反派真威胁、揭底后升级、单一基调、段落节奏、导语不泄主反转、节尾悬置问题、冲突升级与动作锚上限、短篇爽点四格结构、短篇爽点引擎与禁用项 | Q-01~Q-15 |
| G 长篇规则 | 心法五篇：主执念立项、开篇三件事、六种落差、不靠降智、三层人格+内在矛盾、锚点配角、成长写心境、感情双向代价、高潮后蓄势、伏笔三层、代价法则、主线不漂移、留白闭环、对抗戏不话疗、叙事不循环、对话占比≤40%、角色时点状态、蓝图先查状态冲突 | L-01~L-18 |
| 经验库（长篇） | 完本签约内投、书名信息量、读者画像与情绪配置、前三章重点与 AI 稿精修、同质化微创新 | LE-01~LE-06 |
| 经验库（短篇） | 番茄短故事与 ONE 口径、番茄粘贴格式与导语、版面节奏、书名口径、签约弱势项、实战校准索引、投稿交付边界、修改经验、平台默认分流、逐句通读对齐清单、七猫驳回与改投番茄口径、节奏重构量化口径、爽点落差引擎与四格卡 | SE-01~SE-18 |
| 经验库（海外短篇） | 海外投稿攻略 2.0 + 2026-12 公开收稿口径：渣苏男主、变心动机、追妻落点、9k5–1w2 字、女主第一人称、开局 300 字、卡点付费感、去中式化、官方／三方核查、签约三问、平台红线 | OE-01~OE-21 |
| 悬念写法库 | 8 类 89 条钩子（开篇/身份/死局/博弈/线索/抉择/视角/反套路）+ 按场景选钩子 + 三条自检 | H-01~H-89 |

## 7. 迁移到新电脑后要注意

- 规则库只记通用写法规矩，不依赖某本书的文件；已有书稿请单独拷贝项目目录（`设定.md` / `小节大纲.md` / `正文.md`）。
- 如果你在新电脑上调整了规则，改完把新版 `my-novel/` 重新打包即可：整个文件夹就是完整技能，无注册表、无隐藏状态。
- 想清空重来：删掉 `my-novel/` 文件夹即可；规则库想保留就备份 `references/rulebook.md` 和 `references/changelog.md`。

## 7.1 多机同步（git）

`my-novel/` 目录本身就是一个 git 仓库（WorkBuddy 下是 `~/.workbuddy/skills/my-novel/`，CodeBuddy / Claude Code 下是各自 skills 目录里的 `my-novel/`），远端是 GitHub 的 `npcleno/my_novel_skill`（`main` 分支）。对应规则 C-11（远端 v1.8 编号为 C-07）。

1. 另一台电脑第一次装（已有旧目录先备份）：
   `mv ~/.codebuddy/skills/my-novel ~/.codebuddy/skills/my-novel.bak`
   `git clone https://github.com/npcleno/my_novel_skill.git ~/.codebuddy/skills/my-novel`
2. 之后每台电脑的日常：
   `git pull` → 改规则 → 升版本号 → `changelog.md` 追加一行 → `git add -A && git commit -m "..." && git push`
3. 约定：改动前先 `git pull`；版本号同时升 `SKILL.md` 的 `version` 和 `rulebook.md` 顶部；changelog 只追加不删；两边撞了同一版本号，合并后升一版、两条记录都保留；推送时要认证就用 GitHub 账号登录，令牌不写进仓库或 `.git/config`。
4. 每次改版后仍按 C-09 打包发资料库，打包要排除 `.git`：
   `zip -r -X my-novel-skill.zip my-novel -x "*.git*" -x "*__pycache__*" -x "*.pyc"`

## 7.2 数据边界（规则 C-14）

- 规则、脚本与自检只在本机读写：不联网、不调用任何模型接口、不采集使用统计。
- 唯一的对外动作是你明确下令后的 `git push`（规则库同步）与资料库打包覆盖；不会自动上传。
- 作品正文只在你自己指定的项目目录里读写，不进分发 zip、不进规则仓库。
- 分发包排除 `.git`、`__pycache__`、`*.pyc`；GitHub 令牌与凭证不写进仓库和 `.git/config`。

## 8. 版本记录

见 `references/changelog.md`。当前 v1.20.0（2027-01-01）：F 区新增 Q-14／Q-15「短篇爽点四格结构」「短篇爽点引擎与禁用项」，`experience-short.md` 新增 SE-18「短篇爽点落差引擎与四格卡」（10 类落差引擎＋四格卡＋三类反面校准），提炼自公众号「长红写作课」《写小说全程要爽：100 种爽点写法》（2026-12-24）；SKILL／README／rulebook 版本号与指针同步。前一版 v1.19.0（2027-01-01）：借鉴 Denova 新增 W-14「设定编号建索引与反查」、W-15「`设定.md` 四层分区」、D-12「改稿按轮次整组回退」、D-13「交付前脚本必跑」、C-14「数据边界明示」；新增 `scripts/check-setting-refs.py` 设定反查脚本；README 增「7.2 数据边界」。前一版 v1.18.0（2026-12-31）：本机与远端同升 v1.17.0 撞号，合并后升 v1.18.0，两条 changelog 均保留（Q-11~Q-13、SE-16／SE-17、suspense-craft、C-13、L-17／L-18、D-11）。
