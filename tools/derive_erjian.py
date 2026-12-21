#!/usr/bin/env python3
"""按《第二次汉字简化方案（草案）》的偏旁类推规则，在已编码的汉字里找类推字形，生成 data/derived.tsv。

用法:
  python3 derive_erjian.py <IDS.TXT> <雾凇 cn_dicts 目录> <输出 derived.tsv> [已有对照 tsv ...]

IDS.TXT: https://www.babelstone.co.uk/CJK/IDS.TXT（Andrew West 维护的汉字结构描述）

做法: 把每个字按 IDS 递归拆到最底层部件，把规则里的规范偏旁换成二简偏旁，再在全部
已编码汉字里找结构完全相同的字。二简偏旁本身（如 𰀈、卆）当作整体，不再往下拆，
避免和拆开后同形的别的字撞上（如「具」的二简 𰋙 拆开后与「央」相同）。

结果只收：唯一匹配、且不与另一个 8105 常用字同形（如「埸」类推出来就是「场」，不收）。
含有「二简形式无码位」偏旁（隹、皿、雨……）的字，类推结果标为「部分」。
"""
import itertools
import re
import sys
from collections import defaultdict
from pathlib import Path

IDC = set(chr(c) for c in range(0x2FF0, 0x3000)) | {'\u31ef'}

# (编号, 规范偏旁, 二简偏旁)
T1_RULES = [  # 第一表「可作简化偏旁用的简化字」
    ('1.2:001', '鼻', '𢍂'), ('1.2:002', '察', '𰌵'), ('1.2:003', '感', '𫹯'), ('1.2:004', '冀', '丠'),
    ('1.2:005', '具', '𰋙'), ('1.2:006', '留', '畄'), ('1.2:007', '眉', '𠃜'), ('1.2:008', '蒙', '𰰡'),
    ('1.2:009', '面', '𫩑'), ('1.2:010', '囊', '𰀉'), ('1.2:011', '青', '𰀈'), ('1.2:012', '桑', '𰗑'),
    ('1.2:013', '属', '𰍱'), ('1.2:014', '堂', '坣'), ('1.2:015', '易', '𠃓'), ('1.2:016', '婴', '𰋷'),
    ('1.2:017', '展', '𰍰'), ('1.2:018', '真', '𰅴'), ('1.2:019', '直', '𰅰'), ('1.2:020', '卒', '卆'),
    ('1.2:021', '尊', '𰃝'),
]
T2_RULES = [  # 第二表「简化偏旁」中二简形式有码位的
    ('2.8:001', '敢', '攼'), ('2.8:002', '既', '旡'), ('2.8:004', '旁', '㝑'), ('2.8:014', '舟', '𠔾'),
    ('2.8:019', '柬', '𫠣'), ('2.8:024', '家', '𡦼'), ('2.8:025', '爿', '丬'), ('2.8:026', '豸', '犭'),
    ('2.8:027', '厥', '夬'), ('2.8:028', '阑', '兰'), ('2.8:029', '廴', '辶'), ('2.8:030', '衤', '礻'),
    ('2.8:031', '𠦝', '车'), ('2.8:031', '龺', '车'), ('2.8:032', '尞', '了'), ('2.8:037', '灬', '一'),
    ('2.8:038', '𥝢', '利'), ('2.8:040', '㣺', '尒'), ('2.8:040', '𠇍', '尒'), ('2.8:040', '氺', '尒'),
    ('2.8:040', '𱥯', '尒'),
]
# 草案只对列出的字类推的规则
RESTRICT = {'2.8:038': set('黎藜'), '2.8:040': set('恭慕添舔黍傣黎藜')}
# 二简形式没有码位的偏旁：含这些偏旁的字，类推结果只能算「部分简化」
BLOCKING = {'2.8:003': '鬼', '2.8:005': '喜', '2.8:006': '叟', '2.8:007': '舀', '2.8:008': '皿',
            '2.8:009': '血', '2.8:010': '商', '2.8:011': '南', '2.8:012': '耳', '2.8:013': '角',
            '2.8:015': '雨', '2.8:016': '弟', '2.8:017': '高', '2.8:018': '亥', '2.8:020': '票',
            '2.8:021': '要', '2.8:022': '其', '2.8:023': '身', '2.8:033': '尃', '2.8:034': '啇',
            '2.8:035': '臽', '2.8:036': '隹'}


def load_ids(path):
    by_char = {}
    for line in open(path, encoding='utf-8-sig'):
        if line.startswith('U+'):
            f = line.rstrip('\r\n').split('\t')
            by_char[f[1]] = [(m.group(1), m.group(2)) for m in
                             (re.match(r'\^(.*)\$\(([A-Z]*)\)', x) for x in f[2:]) if m]
    return by_char


def dict_body_lines(path):
    text = Path(path).read_text(encoding='utf-8')
    return [l for l in text.split('\n...\n', 1)[-1].splitlines() if l and not l.startswith('#')]


def main(ids_path, cn_dicts, out_path, *explicit_tsvs):
    by_char = load_ids(ids_path)

    def pref(ch):
        alts = by_char.get(ch)
        if not alts:
            return None
        return next((s for s, src in alts if 'G' in src), alts[0][0])

    atomic = {e for _, _, e in T1_RULES + T2_RULES}
    memo = {}

    def full(ch, depth=0):
        if ch not in memo:
            s = pref(ch)
            if ch in atomic or s is None or s == ch or depth > 12 or '？' in s:
                memo[ch] = ch
            else:
                memo[ch] = ''.join(c if c in IDC else full(c, depth + 1) for c in s)
        return memo[ch]

    index = defaultdict(set)
    for ch, alts in by_char.items():
        index[full(ch)].add(ch)
        for s, _ in alts:
            if '？' not in s:
                index[''.join(c if c in IDC else full(c) for c in s)].add(ch)

    c8105 = {l.split('\t')[0] for l in dict_body_lines(Path(cn_dicts) / '8105.dict.yaml')}
    chars = set()
    for p in Path(cn_dicts).glob('*.dict.yaml'):
        for l in dict_body_lines(p):
            chars.update(c for c in l.split('\t')[0] if ord(c) >= 0x3400)

    # 已有明确条目的字不再类推（只用于报告，过滤在构建时做）
    explicit = set()
    for t in explicit_tsvs:
        for line in Path(t).read_text(encoding='utf-8').splitlines():
            if line and not line.startswith('#'):
                cols = line.split('\t')
                k = cols[1] if cols[0] in ('1', '2') and len(cols) > 2 else cols[0]
                if len(k) == 1:
                    explicit.add(k)

    rule_src = {x for _, x, _ in T1_RULES + T2_RULES}
    rules = [(ref, full(x), e, x, 1) for ref, x, e in T1_RULES] + \
            [(ref, full(x), e, x, 2) for ref, x, e in T2_RULES]
    rows, skipped = [], []
    for c in sorted(chars):
        f, shallow = full(c), pref(c) or ''
        hits = [r for r in rules if r[1] in f and c != r[3] and c not in rule_src
                and (r[0] not in RESTRICT or c in RESTRICT[r[0]])
                and (r[4] == 1 or c in c8105)            # 第二表偏旁只在常用字范围内类推
                and (r[3] != '灬' or '灬' in shallow)]   # 不认「魚」「馬」「鳥」里的四点
        if not hits:
            continue
        blocked = [ref for ref, x in BLOCKING.items() if full(x) in f and c != x]
        for level in (1, 2):
            usable = [r for r in hits if r[4] <= level]
            found = None
            for n in range(len(usable), 0, -1):          # 先试全部规则，再试较少的组合
                for combo in itertools.combinations(usable, n):
                    g = f
                    for r in combo:
                        g = g.replace(r[1], r[2])
                    cands = sorted(index.get(g, set()) - {c})
                    if cands:
                        found = (cands, combo, n == len(usable) and (level == 1 or not blocked))
                        break
                if found:
                    break
            if not found:
                continue
            cands, combo, complete = found
            refs = ','.join(sorted({r[0] for r in combo}))
            if len(cands) != 1 or (cands[0] in c8105 and cands[0] != c):
                skipped.append((level, c, '/'.join(cands), refs))
                continue
            rows.append((level, c, cands[0], refs, '完整' if complete else '部分', pref(cands[0]) or '',
                         '' if c not in explicit else '已有条目'))

    with open(out_path, 'w', encoding='utf-8') as out:
        out.write('# 由 tools/derive_erjian.py 按偏旁类推规则生成，请勿手改（校正写进 supplement.tsv）\n')
        out.write('# 格式: 级别<TAB>规范字<TAB>二简字<TAB>所用规则<TAB>完整/部分<TAB>二简字结构<TAB>备注\n')
        out.write('# 级别 1 = 只用第一表时的结果；2 = 两表时的结果。构建时已有明确条目的字以明确条目为准。\n')
        for r in rows:
            out.write('\t'.join(map(str, r)) + '\n')
        out.write('# 以下类推结果未收录（与另一个常用字同形，或结果不唯一）:\n')
        for level, c, to, refs in skipped:
            out.write('# %d\t%s\t%s\t%s\n' % (level, c, to, refs))
    print('候选字 %d，类推结果 %d 条（其中已有明确条目 %d 条），跳过 %d 条'
          % (len(chars), len(rows), sum(1 for r in rows if r[6]), len(skipped)))


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
