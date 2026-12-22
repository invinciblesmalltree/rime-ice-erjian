# 雾凇拼音 · 二简字

让[雾凇拼音](https://github.com/iDvel/rime-ice)（rime-ice）打出《第二次汉字简化方案（草案）》（1977）的二简字。提供两种用法，任选其一，也可以同时装。

| | A. 二简开关（推荐） | B. 二简词库版 |
|---|---|---|
| 原理 | OpenCC 转换，挂在雾凇原词库上 | 把雾凇词库逐条转成二简字 |
| 切换 | 方案菜单里「规范字 / 二简字」一键切换 | 作为独立方案「雾凇拼音·二简」 |
| 候选显示 | `亍辺〔街道〕`，注明规范字 | `亍辺`，直接是二简字 |
| 雾凇更新后 | 无需处理 | 需重新运行脚本生成 |
| 用户词 | 与雾凇共用 | 单独的用户词典 |
| 获取 | 本仓库 / AUR `rime-ice-erjian` | [Releases](https://github.com/invinciblesmalltree/rime-ice-erjian/releases) 下载（约 15 MB） |

## A. 二简开关

### 安装

**Arch Linux**：从 AUR 安装，文件装到 `/usr/share/rime-data`。

```sh
paru -S rime-ice-erjian    # 或 yay -S rime-ice-erjian
```

**其他系统**：把下面这些文件复制到 Rime 用户文件夹（和雾凇拼音放在一起）：

```
rime_ice_erjian.yaml
opencc/erjian1.json  opencc/erjian1.txt
opencc/erjian2.json  opencc/erjian2.txt
```

常见的用户文件夹：小狼毫 `%APPDATA%\Rime`，鼠须管 `~/Library/Rime`，Fcitx5 `~/.local/share/fcitx5/rime`，IBus `~/.config/ibus/rime`，同文输入法 `/sdcard/rime`。

### 启用

在用户文件夹的 `rime_ice.custom.yaml` 里加入下面这行（没有这个文件就新建一个）：

```yaml
patch:
  __include: rime_ice_erjian:/patch
```

已经有 `rime_ice.custom.yaml` 的，只要在 `patch:` 下面加 `__include` 这一行，其他设置不用动。用双拼的话，加在对应方案的文件里，如 `double_pinyin_flypy.custom.yaml`。

> **注意**：同一个 `patch:` 里有 `__include` 时，以 `/+` 结尾的键（如 `"speller/algebra/+"`）会从「追加」变成「整个替换」。比如在双拼方案里这样追加简拼规则，双拼原有的拼写规则会被全部换掉，退化成全拼。处理办法：
>
> - 只追加一项：改用 `@next`，如 `"speller/algebra/@next": abbrev/^(.).+$/$1/`。
> - 追加多项：不用 `__include`，把 `rime_ice_erjian.yaml` 里 `patch:` 下的几项直接复制进你的 custom 文件。
>
> 原因：Rime 会先把 `patch:` 里的其他键合并进 `__include` 引用的内容，这一步就把 `/+` 消耗掉了，到真正打补丁时它已经是一个普通的覆盖。`@next` 是列表位置而不是操作符，不受影响。

重新部署后，方案菜单（Ctrl+` 或 F4）里会多一个「规范字 / 二简字」开关。

### 设置

在同一个文件里、`__include` 下面接着写：

```yaml
patch:
  __include: rime_ice_erjian:/patch
  erjian/opencc_config: erjian1.json   # 只用第一表（1978 年实际试用过的那批）；默认 erjian2.json 是两表
  erjian/tips: none                    # 不显示〔规范字〕注释；char 只给单字注释；默认 all
```

想让开关状态在切换窗口后保留，在 `default.custom.yaml` 里加：

```yaml
patch:
  switcher/save_options/+:
    - erjian
```

> 以前用压缩包里那份完整 `rime_ice.custom.yaml` 的，可以继续用，也可以换成上面的一行 `__include`，效果相同。

## B. 二简词库版

从 [Releases](https://github.com/invinciblesmalltree/rime-ice-erjian/releases) 下载 `rime-ice-erjian-dict-*.zip`，把 `dict_ej2/` 里的内容复制到用户文件夹（`cn_dicts/ej2_*.dict.yaml` 放进 `cn_dicts/`），然后在 `default.custom.yaml` 的 `schema_list` 里加上 `- schema: rime_ice_ej2`，重新部署。它通过 `__include` 沿用雾凇的全部设置，只把词库换成二简版，所以雾凇本体要在同一个文件夹里。

雾凇更新后可以自己重新生成（需要 Python 3，无第三方依赖）：

```sh
python3 tools/build_erjian.py dict opencc <雾凇目录>/cn_dicts dict_ej2 2   # 2 = 两表，1 = 只用第一表
```

只用第一表时会生成 `rime_ice_ej1.dict.yaml` 和 `cn_dicts/ej1_*`，方案文件里的 `rime_ice_ej2` 相应改成 `rime_ice_ej1`。

## 字体

转换表里一共用到 532 个不同的二简字形：基本区和扩展 A 273 个，扩展 B–F 128 个，扩展 G 116 个，扩展 H/I 7 个，扩展 J 8 个。系统字体通常显示不了扩展 G 以后的字，会变成方框。建议按喜欢的风格装其中一种，两种都支持到 Unicode 17.0：

- **[遍黑体](https://github.com/Fitzgerald-Porthmouth-Koenigsegg/Plangothic_Project/releases)（Plangothic）**：黑体，适合和思源黑体 / Noto Sans CJK 搭配。扩展 B 以后的二简字全有，基本区和扩展 A 的字由系统的中文字体显示。P1、P2 两个文件都要装；Arch 上是 archlinuxcn 源的 `ttf-plangothic`。
- **[字云](https://kamichikoichi.github.io/jigmo/)（Jigmo）**：宋体（明朝体），转换表里的字全有。三个文件都要装；Arch 上是官方源的 `ttf-jigmo`。

较新的 Windows 自带 SimSun-ExtG（`SimsunExtG.ttf`），转换表里扩展 G/H/I 的字它全有。BabelStone Han（16.0.3）缺 𦿾、𮦦 两个字。这两种字体都没有 Unicode 17.0 新收的 9 个二简字，要显示下面这些字，还是得装遍黑体或字云：

> 雕（鸟名）𳐀、鹰 𳐊、衮滚磙 𬺤、警儆 𲟱、螟 𲾙、隅 𳈛、南 𲓜、蜴 𲾍、楝 𲥲

其中「南」很常用。不想转换某个字，就在用户文件夹的 `opencc/erjian2.txt`（只用第一表时是 `erjian1.txt`）里删掉对应的那一行，再重新部署。从 AUR 安装的，先把 `/usr/share/rime-data/opencc/erjian*` 复制到用户文件夹的 `opencc/` 里再改，用户文件夹里的优先。

Unicode 还没收录的约 200 个二简字形（IRG N2921，2026 年 3 月的预提案），本方案打不出来，对应的字保持规范字，例如 霸、避、翻、繁、遥、疑、德、等、鬼、要、身、高，以及「隹」「灬」以外大部分第二表偏旁的类推字。

## 收字范围和数据来源

只用第一表时，表里有 295 个单字、9 个词组。用两表时有 612 个单字、285 个词组（其中 240 条是「雕」字的保护词条）。这些条目来自三层数据，按优先级从低到高：

1. **erjian-convert 原始数据**（`data/erjian-convert-*.tsv`）：[Honoka55/erjian-convert](https://github.com/Honoka55/erjian-convert)（MIT），包括两表的单字、草案列出的类推字和词组规则（如「哔叽→毕几」「蚯蚓→丘引」「双雕→双𩾗」）。
2. **偏旁类推**（`data/derived.tsv`，由 `tools/derive_erjian.py` 生成）：草案规定，可作偏旁的简化字和简化偏旁「所有包含这个偏旁的字都应该同样简化」，但它只在 4500 个常用字里列了一部分。脚本用 [BabelStone IDS](https://www.babelstone.co.uk/CJK/IDS.TXT)（Unicode 16.0）的字形结构数据，把雾凇词库里每个字的偏旁按规则替换，再在全部 9.7 万个已编码汉字里找结构完全相同的字，只收能对上码位的。这一层补了 25 个（只用第一表）/ 69 个（两表）草案没列出、但 Unicode 能打的字，例如 淬→㳃、猝→𤝊、萃→𦬡、蕨→芵、蒡→𫟐、貔貅→𤠞㹯、瞭→𭾙、褥→𥛑、乾→䢀。
   - 第一表的 21 个偏旁用于词库里的全部汉字；第二表的偏旁只用于 8105 个通用规范字，「𥝢→利」「𠇍→尒」只用于草案列出的字。
   - 类推结果如果和另一个常用字同形，就不收，例如 埸 会变成「场」、袪 会变成「祛」。草案自己也避免这种混淆，见「渲」的注释。跳过的条目列在 `derived.tsv` 末尾。
3. **人工校正**（`data/supplement.tsv`）：对照草案扫描件、[BabelStone Erjian 字表](https://www.babelstone.co.uk/Fonts/Erjian.html)、维基文库的草案原文和 IRG N2921 逐条核对后的改动：
   - 雪→𫜹：Unicode 15.0 起它和「彐」分开编码了。
   - 「涡蜗窝莴→呙」：原数据把「蜗」误作「娲」，导致「女娲」被转成「女呙」。
   - 补上 漏→屚、繐→𬜨，以及现代写法的词组「嘹亮→辽亮」。
   - 补上 Unicode 17.0（2025 年）新收的 9 个二简字形：雕（鸟名）→𳐀、鹰→𳐊、衮滚磙→𬺤、警儆→𲟱、螟→𲾙、隅→𳈛、南→𲓜，以及类推的 蜴→𲾍、楝→𲥲。原数据对其中几个用的是近似字（𩾗、𪈠、衮、警），已换成准确的。上面的偏旁类推脚本用的 IDS.TXT 只到 Unicode 16.0，17.0 和 18.0 新收的字改用 [yi-bai/ids](https://github.com/yi-bai/ids) 的结构数据逐字比对，结果写在这一层。18.0 只新收了 1 个汉字，与二简字无关。

核对时发现 BabelStone 字表把「精」的码位写成了 U+30AAB（结构是 米+专），正确的是 U+30AB1 𰪱（米+𰀈），本表用的是正确的。

**近似和部分简化的字**：有些字的准确二简字形还没有码位，原始数据用了最接近的已编码字。这些字照样收了，但要知道它们不是草案的原样字形：

- 部件写法不同：绽→𥿕（糹占）、涨胀→涱（氵長）、瞧→𥋊（目喬）、韩→𨊣（車卜）、插锸→臿（下部应为「田」）
- 只做了其中一步：嚼→噍、赢→盈、艇→𦨍、霞→雫、藤→滕、搜嗖飕→叟、第→弟、嚏→涕、斓→阑，以及类推的 黎→𪏭、藜→𦿾、霾→𮦦、褴→𱵥、襦→𥜗

## 转换规则说明

- 原转换器是按顺序做字符串替换。这里改成 OpenCC 的最长匹配，并做了两处修正：
  - 第二表叠加在第一表之上时，词组规则里没被改动的字也套用第一表（如「真雕」→「𰅴𳐀」）。
  - 第二表里，鸟名的「雕」作「𳐀」，雕刻义的「雕」作「刁」。原数据的「林雕」「海雕」「老雕」等鸟名规则会误伤「园林雕塑」「老雕虫」，这里加了保护词条。
- 多个规范字简化成同一个二简字时（如 芭、笆、粑 → 巴，尊、遵 → 𰃝），开关版由 uniquifier 去重，词库版保留权重最高的一条。
- 词库版额外把只由词组规则产生的字（如 𳐀 diao）补进字表，否则没标拼音的词条无法编码。

## 重新生成

```sh
# 偏旁类推（需要先下载 https://www.babelstone.co.uk/CJK/IDS.TXT）
python3 tools/derive_erjian.py IDS.TXT <雾凇目录>/cn_dicts data/derived.tsv data/erjian-convert-1.tsv data/erjian-convert-2.tsv data/supplement.tsv
# OpenCC 转换表
python3 tools/build_erjian.py opencc data opencc
# 词库版
python3 tools/build_erjian.py dict opencc <雾凇目录>/cn_dicts dict_ej2 2
```

## 文件

```
rime_ice_erjian.yaml      用法 A 的补丁，由 custom 文件 __include 引用
opencc/erjian1.*          第一表（304 条：295 单字 + 9 词组）
opencc/erjian2.*          第一表 + 第二表（897 条：612 单字 + 285 词组，含保护词条）
dict_ej2/                 用法 B 的方案文件；词库由脚本生成，不在仓库里，见 Releases
data/                     对照数据：erjian-convert 原始数据、类推结果、人工校正
tools/build_erjian.py     生成转换表和词库
tools/derive_erjian.py    按偏旁类推查找已编码字形
aur/                      AUR 打包文件
```

已在 librime 1.10（含 librime-lua）上部署并实测：两个方案都无部署错误，候选转换正确；开关版放在用户文件夹或系统 rime-data 目录都能用。

## 许可

- 本项目以 GPL-3.0 发布（见 `LICENSE`），与雾凇拼音一致。
- `data/erjian-convert-*.tsv` 来自 Honoka55/erjian-convert，MIT 许可（见 `data/LICENSE-erjian-convert`）；生成的转换表包含这部分数据。
- Releases 里的词库版由雾凇拼音词库转换而来，雾凇拼音为 GPL-3.0；文件头注明了来源和生成日期。v1.1.0 基于 rime-ice `a324536`（2026-12-14）生成。
- 仓库不包含 BabelStone 的 IDS.TXT 和任何字体，需要时请自行下载。
