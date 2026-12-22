#!/usr/bin/env python3
"""生成雾凇拼音用的二简字转换表和词库。

用法:
  python3 build_erjian.py opencc <data目录> <输出目录>
      合成 data/ 下的对照数据，生成 OpenCC 转换表 erjian1.txt / erjian2.txt 和对应的 .json
  python3 build_erjian.py dict <opencc目录> <雾凇 cn_dicts 目录> <输出目录> [1|2]
      把雾凇词库逐条转成二简字（默认按两表），生成 ej1_*/ej2_*.dict.yaml

data/ 下的数据，优先级从低到高:
  erjian-convert-1.tsv / -2.tsv  Honoka55/erjian-convert 的第一表、第二表（MIT）
  derived.tsv                    tools/derive_erjian.py 按偏旁类推找到的已编码字形，只补空缺
  supplement.tsv                 人工校正和补充，覆盖以上两者
"""
import json
import re
from datetime import date
import sys
from pathlib import Path


# ---------- 读取对照数据 ----------

def _rows(path):
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if line and not line.startswith('#'):
            yield line.split('\t')


def read_data(data_dir: str) -> dict:
    d = Path(data_dir)
    return {
        'base': {n: dict((r[0], r[1]) for r in _rows(d / ('erjian-convert-%d.tsv' % n))) for n in (1, 2)},
        'supplement': [(int(r[0]), r[1], r[2]) for r in _rows(d / 'supplement.tsv')],
        'derived': {n: {r[1]: r[2] for r in _rows(d / 'derived.tsv') if int(r[0]) == n} for n in (1, 2)},
    }


def compose(data: dict, level: int) -> dict:
    """合成 OpenCC 用的「最长匹配」映射。level=1 只用第一表；level=2 第一表 + 第二表。

    原转换器是按顺序做字符串替换（先第一表再第二表）。这里化成一步到位的字典：
      - 单字：两表的明确条目 → 人工校正覆盖 → 类推结果补空缺。
      - 词组：词组规则给出的结果里，凡是没被词组规则改动的字，再套用单字规则
        （例如「真雕」→「真𳐀」→「𰅴𳐀」）。
    """
    chars, phrases = {}, {}
    for n in range(1, level + 1):
        for k, v in data['base'][n].items():
            (chars if len(k) == 1 else phrases)[k] = v
    for n, k, v in data['supplement']:
        if n <= level:
            target = chars if len(k) == 1 else phrases
            if v == '-':
                target.pop(k, None)
            else:
                target[k] = v
    explicit = set(chars) | {k for n, k, v in data['supplement'] if n <= level and len(k) == 1}
    for k, v in data['derived'][level].items():
        if k not in explicit:
            chars[k] = v

    def char_map(c):
        v = chars.get(c, c)
        return v if len(v) == 1 else c

    for k, v in chars.items():               # 两表叠加时不应出现链式映射
        assert len(v) != 1 or chars.get(v, v) == v or v == k, (k, v, chars.get(v))

    out = {}
    for k in chars:
        v = char_map(k)
        if v != k:
            out[k] = v
    for k, v in phrases.items():
        if len(k) == len(v):
            v = ''.join(char_map(vc) if vc == kc else vc for kc, vc in zip(k, v))
        if v != k:
            out[k] = v

    # 第二表只把鸟名里的「雕」（鵰）简作「𳐀」，用「林雕」「海雕」等词组规则实现。
    # 最长匹配时它们会吃掉「园林雕塑」「老雕虫」里雕刻义的「雕」（应作「刁」），这里加保护词条。
    for k in list(phrases):
        if len(k) == 2 and k[1] == '雕' and k in out:
            for y in CARVE_WORDS:
                g = k + y
                out.setdefault(g, ''.join(char_map(c) for c in g))  # 雕刻义的雕按单字规则走（第二表作「刁」）
    return out


# 「雕」作「雕刻」讲时的常见搭配（去掉「雕」的后半）
CARVE_WORDS = list('塑刻像琢花版梁饰工漆砌凿镂虫龙栏印绘章弓')


# ---------- OpenCC 输出 ----------

OPENCC_JSON = {
    "name": "Simplified Chinese to Erjian (2nd round simplification) %s",
    "segmentation": {"type": "mmseg", "dict": {"type": "text", "file": "%s"}},
    "conversion_chain": [{"dict": {"type": "text", "file": "%s"}}],
}


def write_opencc(data_dir: str, outdir: str):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    data = read_data(data_dir)
    for level, label in ((1, 'Table 1'), (2, 'Tables 1+2')):
        m = compose(data, level)
        txt = 'erjian%d.txt' % level
        # 词组在前，单字在后，按码位排序，方便比对
        keys = sorted(m, key=lambda k: (len(k) == 1, k))
        (out / txt).write_text(''.join('%s\t%s\n' % (k, m[k]) for k in keys), encoding='utf-8')
        cfg = json.loads(json.dumps(OPENCC_JSON))
        cfg['name'] %= label
        cfg['segmentation']['dict']['file'] = txt
        cfg['conversion_chain'][0]['dict']['file'] = txt
        (out / ('erjian%d.json' % level)).write_text(
            json.dumps(cfg, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        n_char = sum(1 for k in m if len(k) == 1)
        print('erjian%d: %d 单字, %d 词组' % (level, n_char, len(m) - n_char))


# ---------- 词库转换 ----------

def load_opencc_txt(path) -> dict:
    m = {}
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if line and not line.startswith('#'):
            k, v = line.split('\t', 1)
            m[k] = v.split(' ')[0]
    return m


def make_converter(m: dict):
    maxlen = max(len(k) for k in m)

    def conv(s: str) -> str:
        i, out = 0, []
        while i < len(s):
            for n in range(min(maxlen, len(s) - i), 0, -1):
                v = m.get(s[i:i + n])
                if v is not None:
                    out.append(v)
                    i += n
                    break
            else:
                out.append(s[i])
                i += 1
        return ''.join(out)
    return conv


DICT_FILES = ['8105', '41448', 'base', 'ext', 'tencent', 'others']


def extra_chars(m: dict, cn_dicts: str, have: set) -> list:
    """词组规则产生、但字表里没有的字，按原词的读音补成单字词条。"""
    codes = {}
    for name in DICT_FILES:
        p = Path(cn_dicts) / (name + '.dict.yaml')
        if not p.exists():
            continue
        text = p.read_text(encoding='utf-8').split('\n...\n', 1)[1]
        for line in text.splitlines():
            cols = line.split('\t')
            if len(cols) >= 2 and not line.startswith('#'):
                codes.setdefault(cols[0], cols[1])
    lines = ['', '# 词组规则产生的二简字']
    added = set()
    for k, v in m.items():
        if len(k) < 2 or len(k) != len(v) or k not in codes:
            continue
        syl = codes[k].split(' ')
        for i, (kc, vc) in enumerate(zip(k, v)):
            if kc != vc and vc not in have and (vc, syl[i]) not in added:
                added.add((vc, syl[i]))
                lines.append('%s\t%s\t1' % (vc, syl[i]))
    return lines + [''] if added else []


def write_dicts(opencc_dir: str, cn_dicts: str, outdir: str, level: int):
    m = load_opencc_txt(Path(opencc_dir) / ('erjian%d.txt' % level))
    conv = make_converter(m)
    prefix = 'ej%d_' % level
    out = Path(outdir) / 'cn_dicts'
    out.mkdir(parents=True, exist_ok=True)
    total_changed = 0
    for name in DICT_FILES:
        src = Path(cn_dicts) / (name + '.dict.yaml')
        if not src.exists():
            continue
        lines = src.read_text(encoding='utf-8').split('\n')
        body_start = lines.index('...') + 1
        header = []
        for line in lines[:body_start]:
            if line.startswith('name:'):
                line = 'name: %s%s' % (prefix, name)
            header.append(line)
        header.insert(0, '# 由 build_erjian.py 从雾凇拼音 cn_dicts/%s.dict.yaml 转换为二简字（%s），%s 生成'
                      % (name, '第一表' if level == 1 else '第一表+第二表', date.today().isoformat()))
        if name == '8105':
            header.insert(1, '# 末尾补充了只由词组规则产生的二简字（如 𳐀 diao），否则不带编码的词条无法自动编码')
        seen, body, changed = set(), [], 0
        for line in lines[body_start:]:
            if not line or line.startswith('#'):
                body.append(line)
                continue
            cols = line.split('\t')
            new = conv(cols[0])
            if new != cols[0]:
                changed += 1
                cols[0] = new
            key = (cols[0], cols[1] if len(cols) > 1 else '')
            if key in seen:      # 例如「芭蕉」「巴蕉」转换后重复，保留排在前面（权重高）的那条
                continue
            seen.add(key)
            body.append('\t'.join(cols))
        if name == '8105':
            body += extra_chars(m, cn_dicts, {k for k, _ in seen if len(k) == 1})
        (out / (prefix + name + '.dict.yaml')).write_text('\n'.join(header + body), encoding='utf-8')
        total_changed += changed
        print('%s%s: 转换 %d 条' % (prefix, name, changed))
    print('合计转换 %d 条' % total_changed)

    # 主词典：照抄 rime_ice.dict.yaml，只改名字和 import_tables 路径
    main = (Path(cn_dicts).parent / 'rime_ice.dict.yaml').read_text(encoding='utf-8')
    main = re.sub(r'^name: rime_ice$', 'name: rime_ice_ej%d' % level, main, flags=re.M)
    main = re.sub(r'cn_dicts/(%s)\b' % '|'.join(DICT_FILES), r'cn_dicts/%s\1' % prefix, main)
    (Path(outdir) / ('rime_ice_ej%d.dict.yaml' % level)).write_text(main, encoding='utf-8')


if __name__ == '__main__':
    if sys.argv[1] == 'opencc':
        write_opencc(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'dict':
        write_dicts(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 2)
    else:
        sys.exit(__doc__)
