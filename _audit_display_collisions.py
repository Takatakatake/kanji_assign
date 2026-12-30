# -*- coding: utf-8 -*-
# [J] 描画の一意性 監査 (2026-07-26 第9レンズで新設)
#
# §9契約が保証するのは【字+識別子 → 語根】=分節1個の一意復号。しかし読者が読むのは『語』
# なので、**異なる語が完全に同じ漢字列に描画されていないか**を語単位で検査する必要がある。
# これは [A] の id重複=0 でも [E] でも [F] でも捕捉できない層。
#
# 判定:
#   両版それぞれで、⟦⟧内の描画文字列が完全一致する見出し語の組を集める。
#   ★同一形態素の二重見出し(辞書が接辞定義行 `-ism-` と語根行 `ism/o` を別に持つ等)は
#     見出しからハイフン/スラッシュ/末尾語尾を落とすと一致するので自動除外(衝突ではない)。
#   残りが「真の同形異義」= 既知(KNOWN)にない新規が出たら fail。
#
# 既知の内訳(2026-07-26 実測。いずれも意味的に隣接し誤読を招かないと判断):
#   (a) 同義語の綴り変種   … 同じ物を指す別綴りが同じ描画になるのは正しい
#   (b) 意図的な同源統一   … meso-(希mesos) と mez(中央) は同源ゆえ 中 に統一(方針の設計)
#   (c) 語義scoped の借用  … 同綴別語の第2義が別語根のmasterを借用(ledgerのamb категория)
import io, os, re, sys
from collections import defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
INJ = [('学習者版', '漢字注入_学習者版_20260620.txt'), ('学術版', '漢字注入_学術版_20260620.txt')]
ENDSET = set(['ojn','ajn','oj','aj','on','an','en','as','is','os','us','o','a','e','i','u','j','n'])
CJK = lambda c: '一' <= c <= '鿿'

# 既知の真の同形異義(描画文字列)。値は理由。
KNOWN = {
    '中/o':       '(b) mez/o まん中 ↔ meso/o 腹膜ひだ。meso-(希mesos)は mez と同源ゆえ 中 に統一する設計(_inject_final.ps1 L140)',
    '中/肠ᴱ/o':   '(a) mes/enter/o ・ meso/enter/o ・ mez/enter/o = すべて腸間膜(mesentero)の綴り変種',
    '内ᴱᴰ/渗/o':  '(a) end/osmoz/o ・ endo/osmoz/o = ともに内方浸透(endosmosis)',
    '马ᴴ/栗/o':   '(a) hipo/kas^tan/o ・ hipo/kastan/o = ともにマロニエ',
    '币/o':       '(c) valut/o 通貨 ↔ dur/o ドゥーロ銀貨(【史】)。ともに貨幣領域で隣接',
    '草/o':       '(c) herb/o 草 ↔ po/o イチゴツナギ属(Poa=イネ科)。Poaは草そのものなので隣接',
    '侧柏/o':     '(c) tuj/o クロベ属 ↔ tujan/o ツヤン C10H18。テルペンは Thuja 由来で隣接(学術版のみ)',
}

def morphkey(head):
    h = head.strip().strip('-')
    parts = [x for x in h.split('/') if x]
    while parts and parts[-1] in ENDSET: parts = parts[:-1]
    return ''.join(parts)

total_new = 0
lines_out = []
for ed, path in INJ:
    d = defaultdict(list)
    n_target = 0
    for n, line in enumerate(io.open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        m = re.match(r'^([^⟦]*)⟦([^⟧]*)⟧:(.*)$', line)
        if not m: continue
        head, disp, gloss = m.group(1), m.group(2), m.group(3)
        if not any(CJK(c) for c in disp): continue     # 全ラテン語は対象外
        n_target += 1
        d[disp].append((head, n, gloss[:60]))
    real, dbl = [], 0
    for k, v in d.items():
        seen = {}
        for x in v:
            if x[0] not in seen: seen[x[0]] = x
        if len(seen) < 2: continue
        if len(set(morphkey(h) for h in seen)) == 1:
            dbl += 1                                    # 同一形態素の二重見出し=衝突でない
        else:
            real.append((k, sorted(seen.values(), key=lambda z: z[1])))
    new = [x for x in real if x[0] not in KNOWN]
    total_new += len(new)
    lines_out.append("[J] %s: 対象語=%d / 完全一致の衝突=%d種 (同一形態素の二重見出し%d種を除く真の同形異義=%d種 / うち★新規=%d種)"
                     % (ed, n_target, len(real) + dbl, dbl, len(real), len(new)))
    for k, v in sorted(new):
        lines_out.append("    ★新規の同形異義: 描画「%s」" % k)
        for head, n, gl in v:
            lines_out.append("        L%-6d %-30s %s" % (n, head, gl))

# ================================================================
# 第2パス(2026-08-01 第26レンズで新設): 表面キー=スラッシュ除去の同形検査
#
# 上のパスは disp をスラッシュ込みで比較するため、粒度差の表面同形
# (c^ia⟦全a⟧=1分節 vs integr/a⟦全/a⟧=2分節 → 配信面ではどちらも「全a」)を
# 原理的に検出できない(第26レンズが同定したキー設計の盲点)。
# ここでは単語見出し(空白なし)の disp からスラッシュを落とした「配信表面」で
# 全数照合し、既知台帳 _known_surface_homographs.txt に無い新規が出たら fail。
# 台帳の大半は第23レンズ類型1(完全衝突166対=同義対中心)で列挙・裁定済みの面。
# ================================================================
SURF_BASELINE = "_known_surface_homographs.txt"
known_surf = set()
if os.path.exists(SURF_BASELINE):
    for line in io.open(SURF_BASELINE, encoding='utf-8-sig'):
        line = line.split('#', 1)[0].strip()
        if line:
            p = line.split('\t')
            if len(p) >= 2:
                known_surf.add((p[0], p[1]))
# 2026-10-20: the approved automatic root shares its visible form only
# with the existing same-meaning mem/mov/a. Do not whitelist a third head.
APPROVED_SURFACE_HEADS = {
    # 2026-12-30: the two spellings for linguistics deliberately share a reading.
    ('学習者版', '语学ᴵo'): {'lingvistik/o','lingv/ik/o'},
    ('学術版', '语学ᴵo'): {'lingvistik/o','lingv/ik/o'},
    ('学習者版', '足球o'): {'futbal/o', 'pied/pilk/o'},
    ('学習者版', '足球家o'): {'futbal/ist/o', 'pied/pilk/ist/o'},
    ('学習者版', '足球所o'): {'futbal/ej/o', 'pied/pilk/ej/o'},
    ('学術版', '足球o'): {'futbal/o', 'pied/pilk/o'},
    ('学術版', '足球家o'): {'futbal/ist/o', 'pied/pilk/ist/o'},
    ('学術版', '足球所o'): {'futbal/ej/o', 'pied/pilk/ej/o'},
    ('学習者版', '网球o'): {'ret/pilk/o', 'tenis/o'},
    ('学術版', '网球o'): {'ret/pilk/o', 'tenis/o'},
    ('学習者版', '鼻炎o'): {'koriz/o', 'naz/katar/o'},
    ('学術版', '鼻炎o'): {'koriz/o', 'naz/katar/o'},
    ('学習者版', '海象o'): {'mar/elefant/o', 'rosmar/o'},
    ('学術版', '海象o'): {'mar/elefant/o', 'rosmar/o'},
    # Whole roots and their existing compound readings may share an unmarked spelling.
    ('学習者版', '原兽o'): {'pra/best/o', 'tripanosom/o'},
    ('学習者版', '海狮o'): {'mar/leon/o', 'otari/o'},
    ('学習者版', '神主义o'): {'deism/o', 'di/ism/o'},
    ('学習者版', '神家o'): {'deist/o', 'di/ist/o'},
    ('学術版', '原兽o'): {'pra/best/o', 'tripanosom/o'},
    ('学術版', '海狮o'): {'mar/leon/o', 'otari/o'},
    ('学術版', '神主义o'): {'deism/o', 'di/ism/o'},
    ('学術版', '神家o'): {'deist/o', 'di/ist/o'},
    ('学術版', '十二面ᴱo'): {'dek/du/edr/o', 'dodekaedr/o'},
    ('学習者版','自动a'): {'au^tomat/a','mem/mov/a'},
    ('学術版','自动a'): {'au^tomat/a','mem/mov/a'},
    # 2026-10-25: preserve the approved root and the existing decomposed word.
    # Exactly these two heads may share this surface; do not admit a third.
    ('学習者版','船底o'): {'karen/o','s^ip/fund/o'},
    ('学術版','船底o'): {'karen/o','s^ip/fund/o'},
    # 2026-11-07: only this adopted rail-component root and existing compound.
    ('学習者版','轨叉o'): {'rel/fork/o','frog/o'},
    ('学術版','轨叉o'): {'rel/fork/o','frog/o'},
    # Same-sense variants only. Any third reading still requires review.
    ('学習者版','内ᴱᴰ渗o'): {'end/osmoz/o','endo/osmoz/o'},
    ('学術版','内ᴱᴰ渗o'): {'endosmoz/o','endo/osmoz/o'},
    ('学習者版','省ᴾ主义o'): {'provinc/ism/o','provincialism/o'},
    ('学術版','省ᴾ主义o'): {'provinc/ism/o','provincialism/o'},
}
new_surf_total = 0
surf_counts = {}
gen_lines = []
for ed, path in INJ:
    d = defaultdict(dict)
    for n, line in enumerate(io.open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        m = re.match(r'^([^⟦]*)⟦([^⟧]*)⟧:(.*)$', line)
        if not m:
            continue
        head, disp, gloss = m.group(1), m.group(2), m.group(3)
        if ' ' in head:
            continue
        if not any(CJK(c) for c in disp):
            continue
        surf = disp.replace('/', '')
        d[surf].setdefault(morphkey(head), (head, n, gloss[:50]))
    groups = {k: v for k, v in d.items() if len(v) >= 2}
    surf_counts[ed] = len(groups)
    new = [
        (k, v) for k, v in sorted(groups.items())
        if (ed, k) not in known_surf or (
            (ed, k) in APPROVED_SURFACE_HEADS
            and {head for head, _, _ in v.values()} != APPROVED_SURFACE_HEADS[ed, k]
        )
    ]
    new_surf_total += len(new)
    for k, v in new:
        lines_out.append("    ★新規の表面同形(%s): 「%s」" % (ed, k))
        for head, n, gl in sorted(v.values(), key=lambda z: z[1]):
            lines_out.append("        L%-6d %-26s %s" % (n, head, gl))
    for k, v in sorted(groups.items()):
        mem = ' / '.join(h for h, _, _ in sorted(v.values(), key=lambda z: z[1]))
        gen_lines.append("%s\t%s\t# %s" % (ed, k, mem))
lines_out.append("[J] 表面同形(スラッシュ除去キー): %s / ★新規=%d (0が正。台帳=%s)" %
                 (' '.join('%s %d群' % (ed, surf_counts[ed]) for ed, _ in INJ),
                  new_surf_total, SURF_BASELINE))
if not os.path.exists(SURF_BASELINE) or os.environ.get('SURF_REGEN') == '1':
    with io.open(SURF_BASELINE + ('.gen' if os.path.exists(SURF_BASELINE) else ''),
                 'w', encoding='utf-8', newline='') as f:
        f.write("# [J]第2パスの既知表面同形台帳(版\\t表面)。#以降はコメント\n")
        f.write("# 初版 2026-08-01(続60): 第26レンズcensusを初期基線として登録。\n")
        f.write("#   大半は第23レンズ類型1で列挙済みの同義対・裁定済み同形。\n")
        f.write("#   全a/全o/无o(相関詞の語尾母音融合 vs integr/sen)は続60で新規同定・据置推奨。\n")
        for gl in gen_lines:
            f.write(gl + "\n")

out = '\n'.join(lines_out)
out += "\n[J] ★新規合計=%d (0が正)" % (total_new + new_surf_total)
try:
    sys.stdout.write(out + "\n")
except Exception:
    sys.stdout.write(out.encode('ascii', 'replace').decode('ascii') + "\n")
sys.exit(1 if (total_new or new_surf_total) else 0)
