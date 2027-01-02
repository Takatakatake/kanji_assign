"""Read-only guard for the approved 2026-10-17 internal-identifier migration.

The manifest records decisions, not new root decompositions. No source text or
meaning is inferred here. Bare contextual aliases retain their approved form.
"""
from pathlib import Path
import argparse,collections,csv,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parent
MANIFEST='_mirror_identifier_sync_20261017.json'
def uni(s):
    for a,b in zip('cghjsuCGHJSU','ĉĝĥĵŝŭĈĜĤĴŜŬ'):s=s.replace(a+'^',b)
    return s
# Historical checks below compare each approval against its own generation.
# Validate current primary rows, generated records and edition proofs first.
# For superseded readings only, expose the ledger's previous values to older
# assertions. Files on disk are never rewritten by this audit.
def read_rows(name,delimiter='\t'):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter=delimiter))

# The current assertions are checked against the released tables first.
# Older approvals below use their own historical spellings in memory.
# The current assertions are checked against the released tables first.
# Older approvals below use their own historical spellings in memory.
def load_wing2():
    raw=(ROOT/'_wing2_20270103.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='49a7c250c9d68d3715e92a9013cdc043e7b05c820605006fd860b1c406006fb5', 'Unexpected kiwi and narwhal metadata'
    return json.loads(raw)

wing2=load_wing2()
wing2_changes={e['root']:e for e in wing2['changes']}

def check_wing2(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in wing2_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(wing2_changes)==2 and len(p)==10470
    for k,v in wing2_changes.items():
        assert master[k][:3]==[wing2['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==wing2['expected_priority_rows'][k],k
    for name,sha in wing2['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in wing2_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in wing2['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    def label(k):
        return sc[k]['disp']
    assert label('narval')=='一角鲸'
    assert label('apterig')=='无ᴬ'+label('pterig')=='无ᴬ翅ᴾᴳ'
    assert (label('sen'),label('pter'),label('balen'),label('bird'))==('无','翅','鲸','鸟')
    assert not {'鲸ᴺ','鸟ᴬᴾ'} & {r['disp'] for r in sc.values()}
    print('[MIRROR] PASS narval and apterig')

def load_prof4():
    raw=(ROOT/'_prof4_20270102.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='547fc320234f6c020e0ca9760af84d5b6d8ed4f0240758e081f8c30f348d066d', 'Unexpected prophylaxis metadata'
    return json.loads(raw)

prof4=load_prof4()
prof4_changes={e['root']:e for e in prof4['changes']}

def check_prof4(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in prof4_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(prof4_changes)==4 and len(p)==10470
    for k,v in prof4_changes.items():
        assert master[k][:3]==[prof4['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==prof4['expected_priority_rows'][k],k
    for name,sha in prof4['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in prof4_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in prof4['verification_controls'].items():
        if k in wing2_changes:
            assert k in prof4['pending_decisions'] and v==wing2_changes[k]['old_disp'] and sc[k]==wing2_changes[k]['new_row'],k
        else:
            assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    def label(k):
        return sc[k]['disp']
    assert (label('defend'),label('prevent'),label('profilakt'))==('防','防ᴾ','防ᴾᶠ')
    assert label('profilaktik')==label('profilakt')+label('ik')=='防ᴾᶠ学ᴵ'
    assert label('civiliz')==label('civil')+label('iz')=='民ᶜ化'
    assert label('generator')==label('gener')+label('ator')=='生ᴳᴿ具ᴬ'
    assert label('civilizaci')==label('civiliz')+'态ᴬ' and label('dinam')=='发电'
    assert not any(r['sense_key']=='civiliz.teach' for r in read_rows('_context_identifier_sidecar.tsv'))
    print('[MIRROR] PASS profilakt, profilaktik, civiliz and generator')

def load_inter3():
    raw=(ROOT/'_inter3_20270102.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='afbd4ad6b2015c74d0b2bc4f19a59da5637c2b9a0a078448318f7286bea06c61', 'Unexpected composition metadata'
    return json.loads(raw)

inter3=load_inter3()
inter3_changes={e['root']:e for e in inter3['changes']}

def check_inter3(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in inter3_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(inter3_changes)==3 and len(p)==10470
    for k,v in inter3_changes.items():
        assert master[k][:3]==[inter3['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==inter3['expected_priority_rows'][k],k
    for name,sha in inter3['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in inter3_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in inter3['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['interpol']['disp']==sc['inter']['disp']+'插ᴾ'=='间插ᴾ'
    assert sc['filantrop']['disp']=='爱ᶠ'+sc['antrop']['disp']=='爱ᶠ人ᴬ'
    assert sc['filantropi']['disp']==sc['filantrop']['disp']+'i'
    assert not any(sc[k]['id'] for k in inter3_changes)
    assert sc['inciziv']['disp']=='切ᴵ能ᴵ' and sc['sporangi']['disp']=='胞子脉ᴬᴺ' and sc['simetri']['disp']=='称ˢ'
    print('[MIRROR] PASS interpol, filantrop and filantropi')

def load_flower8():
    raw=(ROOT/'_flower8_20270101.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='74139b07e3bcd84768c4301fdb96d0e353bba0fec8f3f9eca366658e2ecb2624', 'Unapproved daylily or label migration'
    return json.loads(raw)

flower8=load_flower8()
flower8_changes={e['root']:e for e in flower8['changes']}

def check_flower8(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in flower8_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(flower8_changes)==8 and len(p)==10470
    for k,v in flower8_changes.items():
        assert master[k][:3]==[flower8['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==flower8['expected_priority_rows'][k],k
    for name,sha in flower8['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in flower8_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in flower8['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['hemerokal']['disp']=='花ᴴ' and sc['hemerokalid']['disp']=='花ᴴᴰ'
    assert len(flower8['identifier_only_roots'])==len(flower8['versioned_readings'])==6
    for k in flower8['identifier_only_roots']:
        assert sc[k]['id']==k[:2] and sc[k]['kanji']==flower8_changes[k]['old_k']
        assert flower8['versioned_readings'][sc[k]['disp']+'o']['current']==k+'o'
    assert sc['inciziv']['disp']=='切ᴵ能ᴵ' and sc['sporangi']['disp']=='胞子脉ᴬᴺ'
    print('[MIRROR] PASS daylilies and six active identifiers')

def load_tet6():
    raw=(ROOT/'_tet6_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='897bb074aecb4989d2fae1e12253b206863a803ca6ca409f4994733a32b609e4', 'Unapproved inheritance migration'
    return json.loads(raw)

tet6=load_tet6()
tet6_changes={e['root']:e for e in tet6['changes']}

def check_tet6(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in tet6_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(tet6_changes)==6 and len(p)==10470
    for k,v in tet6_changes.items():
        assert master[k][:3]==[tet6['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==tet6['expected_priority_rows'][k],k
    for name,sha in tet6['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in tet6_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in tet6['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['tetragoni']['disp']=='四ᵀᴬ角ᴳ' and sc['zantoksil']['disp']=='黄木ᴷ'
    assert sc['krokiz']['disp']=='草ᴷᶻ' and sc['kalitrik']['disp']=='草ᴷᴷ'
    assert sc['mangostan']['disp']=='木ᴹˢ' and sc['santal']['disp']=='木ˢᵀ'
    assert tet6['versioned_readings']['草ᴷᴷo']=={'current':'kalitriko','legacy':'krokizo'}
    assert tet6['explicit_keep']=={'cinoglos':'草ᶜᴳ','kenopodi':'草ᴷᴺ','simetri':'称ˢ'} and not tet6['pending_decisions']
    print('[MIRROR] PASS Tetragonia and Zanthoxylum and four identifier updates')

def load_mei2():
    raw=(ROOT/'_mei2_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='ee90a95dde02fe97c6ab2e583026e8b5359c01ca47f28621d4013f31aef3e6d0', 'Unapproved inheritance migration'
    return json.loads(raw)

mei2=load_mei2()
mei2_changes={e['root']:e for e in mei2['changes']}

def check_mei2(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in mei2_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(mei2_changes)==2 and len(p)==10470
    for k,v in mei2_changes.items():
        assert master[k][:3]==[mei2['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==mei2['expected_priority_rows'][k],k
    for name,sha in mei2['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in mei2_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in mei2['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['superstiĉ']['disp']=='迷信' and sc['zelot']['disp']=='迷'
    assert sc['kred']['disp']=='信' and sc['meloman']['disp']=='乐迷'
    assert mei2['versioned_readings']['迷o']=={'current':'zeloto','legacy':'superstiĉo'}
    assert mei2['reverse_compatibility']['迷ᶻ']=='zelot'
    assert not mei2['pending_decisions']
    print('[MIRROR] PASS superstition and the single unmarked fan')

def load_fen1():
    raw=(ROOT/'_fen1_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='d2e3d72ebebf19359394835a75846eccf3b9ade2e8d0278cd8d18de39a3c8eef', 'Unapproved inheritance migration'
    return json.loads(raw)

fen1=load_fen1()
fen1_changes={e['root']:e for e in fen1['changes']}

def check_fen1(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in fen1_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(fen1_changes)==1 and len(p)==10470
    for k,v in fen1_changes.items():
        assert master[k][:3]==[fen1['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==fen1['expected_priority_rows'][k],k
    for name,sha in fen1['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in fen1_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in fen1['verification_controls'].items():
        if k in mei2_changes:
            assert k in ('superstiĉ','zelot') and v==mei2_changes[k]['old_disp']
            assert sc[k]==mei2_changes[k]['new_row']
        else:
            assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['fenikur']['disp']==sc['ruĝ']['disp']+sc['vost']['disp']=='红尾'
    assert sc['bird']['disp']=='鸟'
    print('[MIRROR] PASS redstart and inherited displays for red and tail')

def load_mem6():
    raw=(ROOT/'_mem6_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='64f723828c17c807131c5e2ca63b2f277599b7efe973456a49deacdfec879bc9', 'Unapproved inheritance migration'
    return json.loads(raw)

mem6=load_mem6()
mem6_changes={e['root']:e for e in mem6['changes']}

def check_mem6(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in mem6_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(mem6_changes)==6 and len(p)==10470
    for k,v in mem6_changes.items():
        assert master[k][:3]==[mem6['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==mem6['expected_priority_rows'][k],k
    for name,sha in mem6['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in mem6_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in mem6['verification_controls'].items():
        if k in mei2_changes:
            assert k in ('superstiĉ','zelot') and v==mei2_changes[k]['old_disp']
            assert sc[k]==mei2_changes[k]['new_row']
        elif k in fen1_changes:
            assert k=='fenikur' and v==fen1_changes[k]['old_disp']
            assert sc[k]==fen1_changes[k]['new_row']
        else:
            assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert [sc[k]['disp'] for k in ('permeabl','diafan','perfor','penetr','tra')]==['透ᴾ','透','穿ᴾᴿ','穿ᴾ','穿']
    assert [sc[k]['disp'] for k in ('centau^ri','melampir','cinar')]==['草ᶜᴺ','草ᴹᴾ','菊ᶜᴵ']
    assert sc['litosperm']['disp']==sc['kokolit']['disp'][-3:]+sc['angiosperm']['disp'][-3:]=='石ᴸᵀ种ˢᴿ'
    assert sc['menisperm']['disp']==sc['lun']['disp']+sc['endosperm']['disp'][-3:]=='月种ˢᴿ'
    for spelling,current,legacy in [('穿ᴾᴿo','perforo','permeablo'),('草ᶜᴺo','centaŭrio','cinaro'),('草ᴹᴾo','melampiro','menispermo')]:
        assert mem6['versioned_readings'][spelling]=={'current':current,'legacy':legacy}
    print('[MIRROR] PASS permeability, stone and moon seeds, three identifier reassignments')

def load_sap4():
    raw=(ROOT/'_sap4_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='1083fd9dc3fb28f5a3f5e09a3fbca35dd61b4e2778db81fb20bd2c0406d4665f', 'Unapproved inheritance migration'
    return json.loads(raw)

sap4=load_sap4()
sap4_changes={e['root']:e for e in sap4['changes']}

def check_sap4(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in sap4_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(sap4_changes)==4 and len(p)==10470
    for k,v in sap4_changes.items():
        assert master[k][:3]==[sap4['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==sap4['expected_priority_rows'][k],k
    for name,sha in sap4['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in sap4_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in sap4['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['sapind']['disp']==sc['sap']['disp']+sc['arb']['disp']=='皂树'
    assert sc['ksifi']['disp']==sc['glav']['disp']+sc['fiŝ']['disp']=='剑鱼'
    assert sc['stratiot']['disp']=='草ˢᴼ' and sc['strelici']['disp']=='草ˢᵀᴿ'
    assert sap4['versioned_readings']['皂树o']=={'current':'sapindo','legacy':'saparbo'}
    assert sap4['versioned_readings']['剑鱼o']=={'current':'ksifio','legacy':'glavfiŝo'}
    print('[MIRROR] PASS two independent roots and two shorter identifiers')

def load_om8():
    raw=(ROOT/'_om8_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='f0a7c59d52b9a6480b069c300e89db7f0273e6f5da249cb637698699702df911', 'Unapproved inheritance migration'
    return json.loads(raw)

om8=load_om8()
eight_changes={e['root']:e for e in om8['changes']}

def check_om8(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in eight_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(eight_changes)==8 and len(p)==10470
    for k,v in eight_changes.items():
        assert master[k][:3]==[om8['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==om8['expected_priority_rows'][k],k
    for name,sha in om8['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in eight_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in om8['verification_controls'].items():
        if k in sap4_changes:
            assert k in ('stratiot','strelici') and v==sap4_changes[k]['old_disp']
            assert sc[k]==sap4_changes[k]['new_row']
            continue
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    context={r['sense_key']:r['disp'] for r in read_rows('_context_identifier_sidecar.tsv')}
    assert context['om.tumor']=='瘤ᴼᴹ'
    for k in ('sarkom','ksantom'):
        assert sc[k]['disp']==eight_changes[k]['old_disp'][:-1]+context['om.tumor']
    assert [sc[k]['disp'] for k in ('hesperid','hidrastid','hidrokarit','hormin')]==['草ᴴᴾ','草ᴴᴰ','草ᴴᴵ','草ᴴᴼ']
    assert [sc[k]['disp'] for k in ('centau^re','cinerari','cirsi','cinar')]==['菊ᶜ','菊ᶜᴺ','菊ᶜᴿ','菊ᶜᴵ']
    assert sc['saponari']['disp']==sc['sap']['disp']+sc['herb']['disp']=='皂草'
    assert om8['versioned_readings']['皂草o']=={'current':'saponario','legacy':'sapherbo'}
    print('[MIRROR] PASS 8 approved spellings with 4 reused identifiers')

def load_om19():
    raw=(ROOT/'_om19_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='5dad08524addd90c584855967f737c134caf193827b8747c01b2812ad7828c45', 'Unapproved inheritance migration'
    return json.loads(raw)

om19=load_om19()
om_changes={e['root']:e for e in om19['changes']}

def check_om19(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in om_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(om_changes)==19 and len(p)==10470
    for k,v in om_changes.items():
        assert master[k][:3]==[om19['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==om19['expected_priority_rows'][k],k
    for name,sha in om19['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in om_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in om19['verification_controls'].items():
        if k in eight_changes:
            assert k in ('sarkom','ksantom') and v==eight_changes[k]['old_disp']
            assert sc[k]==eight_changes[k]['new_row']
            continue
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    context={r['sense_key']:r['disp'] for r in read_rows('_context_identifier_sidecar.tsv')}
    assert context['end.endo']==sc['endo']['disp']=='内ᴱᴰ'
    assert sc['endosmoz']['disp']==context['end.endo']+sc['osmoz']['disp']
    assert sc['ornitorink']['disp']==sc['ornit']['disp']+context['rink.beak']
    assert sc['sialogen']['disp']==context['sial.saliva']+sc['gen']['disp']
    assert sc['citrat']['disp']==context['citr.citrus']+'盐ᴬ'
    assert sc['provincialism']['disp']==sc['provinc']['disp']+sc['ism']['disp']
    assert sc['eu^roparlament']['disp']=='欧'+sc['parlament']['disp']
    assert context['om.tumor']=='瘤ᴼᴹ' and sc['veruk']['disp']=='瘤' and sc['onk']['disp']=='瘤ᴼ'
    tumors=[v for v in om_changes.values() if v['old_disp'].endswith('瘤')]
    assert len(tumors)==13
    assert all(v['new_disp']==v['old_disp']+'ᴼᴹ' for v in tumors)
    assert len(om19['component_changes'])==24
    print('[MIRROR] PASS 19 approved spellings and active components')

def load_lip8():
    raw=(ROOT/'_lip8_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='cd3f96d8dc91fbc68624d30942f60dbad9bac53b51494c5eeb057ca0b104f13c', 'Unapproved inheritance migration'
    return json.loads(raw)

lip8=load_lip8()
lip_changes={e['root']:e for e in lip8['changes']}

def check_lip8(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in lip_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(lip_changes)==8 and len(p)==10470
    for k,v in lip_changes.items():
        if k in om_changes:
            assert k=='lipom' and om_changes[k]['old_row']==v['new_row']
            assert master[k][2]==om_changes[k]['new_k'] and p[k]==om19['expected_priority_rows'][k]
            continue
        assert master[k][:3]==[lip8['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==lip8['expected_priority_rows'][k],k
    for name,sha in lip8['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in lip_changes.items():
        if k in om_changes:
            assert k=='lipom' and sc[k]==om_changes[k]['new_row']
            continue
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in lip8['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    fat,=[r for r in read_rows('_context_identifier_sidecar.tsv') if r['sense_key']=='lip.lipid']
    assert fat['disp']=='脂ᴸᴵ' and sc['lip']['disp']=='唇'
    for root,last in [('lipoliz',sc['liz']['disp']),('lipom','瘤ᴼᴹ'),('lipoprotein',sc['protein']['disp'])]:
        assert sc[root]['disp']==fat['disp']+last
    assert sc['kardiografi']['disp']==sc['kardiograf']['disp']+'i'
    assert sc['lingvistik']['disp']==sc['lingv']['disp']+sc['ik']['disp']
    assert sc['interlingvistik']['disp']==sc['inter']['disp']+sc['lingvistik']['disp']
    assert sc['hipurid']['disp']=='马ᴴ尾' and sc['pirakant']['disp']=='火ᴾ刺ᴬ'
    print('[MIRROR] PASS eight plant names and compound spellings')

def load_xyl5():
    raw=(ROOT/'_xyl5_20261230.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='6532ed1d041b02e95e427f8685377529b031216f26b59a17484f3c5659dffe77', 'Unapproved inheritance migration'
    return json.loads(raw)

xyl5=load_xyl5()
xyl_changes={e['root']:e for e in xyl5['changes']}

def check_xyl5(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in xyl_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(xyl_changes)==8 and len(p)==10470
    for k,v in xyl_changes.items():
        assert master[k][:3]==[xyl5['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==xyl5['expected_priority_rows'][k],k
    for name,sha in xyl5['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in xyl_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in xyl5['verification_controls'].items():
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    for root,first in [('hematoksil','hemat'),('eritroksil','eritr')]:
        assert sc[root]['disp']==sc[first]['disp']+sc['ksil']['disp']
    for owner,old in [('hortensi','hematoksil'),('eŭkalipt','eritroksil'),('palisandr','podokarp')]:
        assert sc[owner]['disp']==xyl_changes[old]['old_disp']
    assert sc['podokarp']['disp']==sc['pod']['disp']+'果'
    assert sc['artokarp']['disp']==sc['pan']['disp']+'果'
    assert sc['latimeri']['disp']==sc['celakant']['disp']+'ᴸ'
    print('[MIRROR] PASS five genera and three reassigned identifiers')

def load_fag29():
    raw=(ROOT/'_fag29_20261229.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='cf512b1fe43e3e6c419440019df6091c26ce158f782053208c49727291d9b2e3', 'Unapproved inheritance migration'
    return json.loads(raw)

fag29=load_fag29()
fag_changes={e['root']:e for e in fag29['changes']}

def check_fag29(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in fag_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(fag_changes)==29 and len(p)==10470
    for k,v in fag_changes.items():
        assert master[k][:3]==[fag29['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==fag29['expected_priority_rows'][k],k
    for name,sha in fag29['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in fag_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
    for k,v in fag29['verification_controls'].items():
        if k in om_changes:
            assert k in ('ornitorink','endosmoz','sialogen') and v==om_changes[k]['old_disp']
            assert sc[k]==om_changes[k]['new_row']
            continue
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['akantias']['disp']=='鲨ᴬ' and sc['arkiteu^t']['disp']=='鱼ᴬᴷ'
    assert len(fag29['literal_i_roots'])==11
    for k in fag29['literal_i_roots']:
        expected=sc[k[:-1]]['disp']+'i' if k!='neu^rokirurgi' else '神经ᴺᵁ̆'+sc['kirurgi']['disp']
        assert sc[k]['disp']==expected,k
    assert sc['mirmekofag']['disp']=='蚁吞ᶠᴳ'
    assert sc['hektar']['disp']==sc['hekto']['disp']+'亩'
    print('[MIRROR] PASS fag, uri, inherited i, hectare and 6 shortened identifiers')

def load_photo3():
    raw=(ROOT/'_photo3_20261229.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='85dbedbdbfc1bde2f3f0eb5c93736e9a4df94e067b648b78fe4e8a38c13e043c', 'Unapproved inheritance migration'
    return json.loads(raw)

photo3=load_photo3()
photo_changes={e['root']:e for e in photo3['changes']}

def check_photo3(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in photo_changes:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(photo_changes)==3 and len(p)==10470
    for k,v in photo_changes.items():
        assert master[k][:3]==[photo3['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==photo3['expected_priority_rows'][k],k
    for name,sha in photo3['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in photo_changes.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],''),k
    for k,v in photo3['verification_controls'].items():
        if k in fag_changes:
            assert fag_changes[k]['old_disp']==v and sc[k]==fag_changes[k]['new_row'],k
            continue
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert sc['ilumin']['disp']=='照' and sc['iluminaci']['disp']=='照ᴵᶜ'
    assert sc['fotograf']['disp']==sc['fot']['disp']+sc['graf']['disp']
    assert sc['neornit']['disp']==sc['neo']['disp']+sc['ornit']['disp']
    print('[MIRROR] PASS photo and modern birds, with active light identifiers')

def load_hipo9():
    raw=(ROOT/'_hipo9_20261229.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='ec085d9da1e7d31cde6ad8018b15fde8082ee4303aea1dab03e6a14dec47187b', 'Unapproved inheritance migration'
    return json.loads(raw)

hipo9=load_hipo9()
primary9={e['root']:e for e in hipo9['changes']}

def check_hipo9(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in primary9:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(primary9)==9 and len(p)==10470
    for k,v in primary9.items():
        assert master[k][:3]==[hipo9['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==hipo9['expected_priority_rows'][k],k
    for name,sha in hipo9['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in primary9.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],''),k
    for k,v in hipo9['verification_controls'].items():
        if k in fag_changes:
            assert fag_changes[k]['old_disp']==v and sc[k]==fag_changes[k]['new_row'],k
            continue
        if k in photo_changes:
            assert photo_changes[k]['old_disp']==v and sc[k]==photo_changes[k]['new_row'],k
            continue
        assert sc[k]['disp']==v,k
    assert len({r['disp'] for r in sc.values()})==len(sc)
    owners=collections.Counter(r['groupkey'] for r in sc.values() if not r['id'])
    assert all(owners[r['groupkey']]==1 for r in sc.values())
    assert not any(r['disp']=='马ᴴ' for r in sc.values())
    assert [(r['token'],r['segment']) for r in csv.DictReader((l for l in (ROOT/'_inline_tokens.tsv').read_text(encoding='utf-8-sig').splitlines() if l and not l.startswith('#')),delimiter='\t') if r.get('token')=='马ᴴ']==[('马ᴴ','hipo')]
    print('[MIRROR] PASS 9 approved forms with exactly one unmarked root per group')

def load_arke8():
    raw=(ROOT/'_arke8_20261229.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='90d3852a4709edb70a70bfce8d7cd7565928da9a278501476376ef615b53d1ec', 'Unapproved Archaea migration'
    return json.loads(raw)

arke8=load_arke8()
primary8={e['root']:e for e in arke8['changes']}

def check_arke8(inputs_only):
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        row=line.split('\t')
        if len(row)>=3 and row[1] in primary8:
            assert row[1] not in master
            master[row[1]]=row
    p={r['root']:r for r in read_rows('_p_work.csv',',')}
    assert len(master)==len(primary8)==7 and len(p)==10470
    for k,v in primary8.items():
        assert master[k][:3]==[arke8['expected_master_classification'][k],k,v['new_k']],k
        assert p[k]==arke8['expected_priority_rows'][k],k
    for name,sha in arke8['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name
    if inputs_only:return
    sc={r['root']:r for r in read_rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in read_rows('_gas_identifier_out.csv',',')}
    assert len(sc)==10470 and sc.keys()==gas.keys()==p.keys()
    for k,v in primary8.items():
        assert sc[k]==v['new_row'] and (gas[k]['k'],gas[k]['id'])==(v['new_k'],''),k
    for k,v in arke8['verification_controls'].items():
        if k in fag_changes:
            assert fag_changes[k]['old_disp']==v and sc[k]==fag_changes[k]['new_row'],k
            continue
        if k in photo_changes:
            assert photo_changes[k]['old_disp']==v and sc[k]==photo_changes[k]['new_row'],k
            continue
        assert sc[k]['disp']==v,k
    assert not any(v['disp']=='菌ᴬ' for v in sc.values())
    senses=read_rows('_homonym_disp.tsv')
    assert {(v['segment'],v['type'],v['disc']) for v in senses if v['overrideDisp']=='菌ᴬ'}=={('arke','sep','arke/oj'),('arke','amb','古細菌')}
    assert [(v['disc'],v['overrideDisp']) for v in senses if v['segment']=='arke' and v['type']=='sep']==[('arke/tip/o','原ᴬ'),('arke/oj','菌ᴬ')]
    assert all(v['overrideDisp']!='菌ᴬᴷ' for v in senses)
    print('[MIRROR] PASS seven inherited forms and one Archaea sense')

def read_approval_114():
    b=(ROOT/'_free114_20261229.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(b).hexdigest()=='4b83f401b8678ff3b3e82dc7731cc5eaf837e0e6ec2e2f415c158e82eea36789', 'Unapproved 2026-12-29 identifier migration'
    return json.loads(b)
current114=read_approval_114()
changed114={e['root']:e for e in current114['changes']}
assert len(changed114)==113 and len(current114['identifier_only_roots'])==81
assert len(current114['linked_roots'])==26 and len(current114['assignment_roots'])==6

def rows(name,delimiter='\t'):
    data=read_rows(name,delimiter)
    if name not in ('_identifier_sidecar.tsv','_p_work.csv','_gas_identifier_out.csv'):
        return data
    for row in data:
        v=changed114.get(row['root']) if row['root'] in (xyl_changes.keys() | lip_changes.keys()) and row['root'] in changed114 else lip_changes.get(row['root']) or xyl_changes.get(row['root']) or fag_changes.get(row['root']) or photo_changes.get(row['root']) or primary9.get(row['root']) or primary8.get(row['root']) or changed114.get(row['root']) or om_changes.get(row['root']) or eight_changes.get(row['root']) or sap4_changes.get(row['root']) or mem6_changes.get(row['root']) or fen1_changes.get(row['root']) or mei2_changes.get(row['root']) or tet6_changes.get(row['root']) or flower8_changes.get(row['root']) or inter3_changes.get(row['root']) or prof4_changes.get(row['root']) or wing2_changes.get(row['root'])
        if v:
            if name=='_identifier_sidecar.tsv':
                row.update(v['old_row'])
            else:
                row['k']=v['old_k']
                if name=='_gas_identifier_out.csv':
                    row['id']=v['old_row']['id']
    return data

def historical_master():
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        x=line.split('\t')
        if len(x)>=3 and x[1] in wing2_changes:
            x[2]=wing2_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in prof4_changes:
            x[2]=prof4_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in inter3_changes:
            x[2]=inter3_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in flower8_changes:
            x[2]=flower8_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in tet6_changes:
            x[2]=tet6_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in mei2_changes:
            x[2]=mei2_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in fen1_changes:
            x[2]=fen1_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in mem6_changes:
            x[2]=mem6_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in sap4_changes:
            x[2]=sap4_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in eight_changes:
            x[2]=eight_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in om_changes:
            x[2]=om_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in lip_changes:
            x[2]=lip_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in xyl_changes:
            x[2]=xyl_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in fag_changes:
            x[2]=fag_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in photo_changes:
            x[2]=photo_changes[x[1]]['old_master']
        if len(x)>=3 and x[1] in primary9:
            x[2]=primary9[x[1]]['old_master']
        if len(x)>=3 and x[1] in changed114:
            x[2]=changed114[x[1]]['old_k']
        if len(x)>=3 and x[1] in primary8:
            x[2]=primary8[x[1]]['old_master']
        yield '\t'.join(x)

def historical_heads(entries,edition):
    for before,after in zip(wing2['prior_edition_proofs'],wing2['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(prof4['prior_edition_proofs'],prof4['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(inter3['prior_edition_proofs'],inter3['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(flower8['prior_edition_proofs'],flower8['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(tet6['prior_edition_proofs'],tet6['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(mei2['prior_edition_proofs'],mei2['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(fen1['prior_edition_proofs'],fen1['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(mem6['prior_edition_proofs'],mem6['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(sap4['prior_edition_proofs'],sap4['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(om8['prior_edition_proofs'],om8['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(om19['prior_edition_proofs'],om19['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(lip8['prior_edition_proofs'],lip8['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(xyl5['prior_edition_proofs'],xyl5['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(fag29['prior_edition_proofs'],fag29['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(photo3['prior_edition_proofs'],photo3['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(hipo9['prior_edition_proofs'],hipo9['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(arke8['prior_edition_proofs'],arke8['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]
    for before,after in zip(current114['prior_edition_proofs'],current114['edition_proofs'],strict=True):
        n=after['line']
        assert before['line']==n and entries[n-1].split(':',1)[0]==after[edition],(n,edition)
        assert before[edition].split('⟦',1)[0]==after[edition].split('⟦',1)[0]
        entries[n-1]=before[edition]+entries[n-1][len(after[edition]):]

def check_current114(inputs_only):
    for name,want in current114['explicit_files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==want,name
    mineral,=read_rows('_explicit_occurrence_identifier_sidecar.tsv')
    assert mineral['sense_key']=='nefrit.mineral' and mineral['disp']=='软玉'
    assert mineral['id']==mineral['reserved_bare']=='' and not read_rows('_explicit_occurrence_reserved.tsv')
    master={}
    for line in (ROOT/'_kanji_map_master.tsv').read_text(encoding='utf-8-sig').splitlines():
        x=line.split('\t')
        if len(x)>=3 and x[1] in changed114:
            assert x[1] not in master
            master[x[1]]=x
    p={v['root']:v for v in read_rows('_p_work.csv',',')}
    assert len(master)==113 and len(p)==10470
    assert '千ᴷ足ᴾᴼ\tkilopod' in (ROOT/'_base_override.tsv').read_text(encoding='utf-8-sig').splitlines()
    for k,v in changed114.items():
        if k in lip_changes:
            assert k=='pirakant' and lip_changes[k]['old_row']==v['new_row']
            assert p[k]==lip8['expected_priority_rows'][k] and master[k][2]==lip_changes[k]['new_k'],k
            continue
        assert p[k]==current114['expected_priority_rows'][k],k
        assert master[k][:3]==[current114['expected_master_classification'][k],k,v['new_k']],k
    if inputs_only:return
    sc=read_rows('_identifier_sidecar.tsv')
    gas=read_rows('_gas_identifier_out.csv',',')
    assert len(sc)==len(gas)==len(set(r['disp']for r in sc))==10470
    sc={r['root']:r for r in sc}
    gas={r['root']:r for r in gas}
    assert len(sc)==len(gas)==10470 and set(sc)==set(gas)==set(p)
    assert '软玉' not in {r['disp'] for r in sc.values()}
    for k,v in changed114.items():
        if k in tet6_changes:
            assert k=='mangostan' and tet6_changes[k]['old_row']==v['new_row']
            assert sc[k]==tet6_changes[k]['new_row']
            continue
        if k in eight_changes:
            assert k=='hidrokarit' and eight_changes[k]['old_row']==v['new_row']
            assert sc[k]==eight_changes[k]['new_row']
            continue
        if k in lip_changes:
            assert k=='pirakant' and sc[k]==lip_changes[k]['new_row']
            continue
        if k in xyl_changes:
            assert k=='palisandr' and xyl_changes[k]['old_row']==v['new_row']
            assert sc[k]==xyl_changes[k]['new_row']
            continue
        assert sc[k]==v['new_row'],k
        assert (gas[k]['k'],gas[k]['id'])==(v['new_k'],v['new_id']),k
        assert v['new_disp']==v['new_k']+sc[k]['id_super'] and not re.search(r'\d',sc[k]['id']),k
    for k,disp in current114['verification_controls'].items():
        if k in fag_changes:
            assert fag_changes[k]['old_disp']==disp and sc[k]==fag_changes[k]['new_row'],k
            continue
        assert sc[k]['disp']==disp,k
    print('[MIRROR] PASS 113 approved identifier updates and explicit mineral sense')

def approved_uve_followup(m):
    # Keep the earlier 1534-root decision immutable; apply only this later,
    # explicit two-root approval to the in-memory expected values and one proof.
    raw=(ROOT/'_uve_assignment_followup_20261017.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='27c5d6619b174c05e012204ff38a69f6c1661a30e1d57f804d0219c9c54a88d5','Uve approval ledger identity changed'
    f=json.loads(raw)
    assert f['historical_manifest']==MANIFEST and hashlib.sha256((ROOT/MANIFEST).read_bytes()).hexdigest()==f['historical_sha256'],'Historical mirror manifest changed'
    assert {v['root'] for v in f['changes']}=={'uve','uveit'} and len(f['changes'])==2,'Unexpected uve approval scope'
    indexes=[i for i,r in enumerate(m['changes']) if r['root']=='uveit']
    assert len(indexes)==1 and m['changes'][indexes[0]]==f['old_mirror_record'],'Unexpected historical uveit record'
    assert f['new_mirror_record']['new_k']==f['new_mirror_record']['new_disp']=='葡膜炎ᵀ' and f['new_mirror_record']['new_id']=='','Internal medical identifier must be preserved'
    m['changes'][indexes[0]]=f['new_mirror_record']
    return m,f

def approved_observatori_followup(m):
    # This later one-root decision changes only the observatori token in two
    # historical example heads; the meteorological root assignments stay fixed.
    raw=(ROOT/'_observatori_assignment_followup_20261017.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='7326af41bee79af5da4cb0400a16130ee2c52d7e3c4dcbe57dc4fe0fe05ea67d','Observatori approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert len(f['changes'])==1 and f['changes'][0]['root']=='observatori','Unexpected observatori approval scope'
    assert f['changes'][0]['new_k']==f['changes'][0]['new_disp']=='观台','Unexpected observatori display'
    assert len(f['proof_updates'])==2 and {p['root'] for p in f['proof_updates']}=={'meteologi','meteorologi'},'Unexpected example scope'
    for proof in f['proof_updates']:
        records=[r for r in m['changes'] if r['root']==proof['root']]
        assert len(records)==1,'Historical meteorological root missing'
        indexes=[i for i,p in enumerate(records[0]['proof']) if p==proof['old']]
        assert len(indexes)==1,'Historical observatori example changed'
        records[0]['proof'][indexes[0]]=proof['new']
    return m,f

def approved_nostalgi_onk_fortres_followup(m):
    # Apply this later approval in memory only. Earlier ledgers stay immutable.
    raw=(ROOT/'_nostalgi_onk_fortres_assignment_followup_20261017.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='2ce81a24ac786fda1ba8210e4e987b522b1de7dcf51d54685b983d796266196d','Nostalgi/onk/fortres approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'nostalgi':'怀ᴺ','onk':'瘤ᴼ','fortres':'堡ᶠᴿ','onkogen':'瘤ᴼ生ᴳ','onkologi':'瘤ᴼ学ᴸᴳ'}
    assert len(f['changes'])==5 and {c['root']:c['new_disp'] for c in f['changes']}==expected,'Unexpected approved assignment scope'
    reservation=f['unpublished_context_reservation']
    assert reservation['file']=='_context_identifier_sidecar.tsv' and len(reservation['changes'])==1,'Unexpected unpublished context scope'
    reserved=reservation['changes'][0]['new_row']
    assert reserved['sense_key']=='om.tumor' and reserved['id']=='om' and reserved['id_super']=='ᴼᴹ' and reserved['disp']=='瘤ᴼᴹ','Unexpected context identifier reservation'
    assert [r for r in rows(reservation['file']) if r['sense_key']=='om.tumor']==[reserved],'Unpublished om reservation drift'
    assert len(f['mirror_updates'])==2 and {u['root'] for u in f['mirror_updates']}=={'onkogen','onkologi'} and not f['other_proof_updates'],'Unexpected mirror update scope'
    for update in f['mirror_updates']:
        indexes=[i for i,r in enumerate(m['changes']) if r['root']==update['root']]
        assert len(indexes)==1 and m['changes'][indexes[0]]==update['old'],'Historical onk mirror record changed'
        assert update['new']['new_k']==update['new']['new_disp']==expected[update['root']] and update['new']['new_id']=='','Internal onk/gen/logi identifiers must be preserved'
        m['changes'][indexes[0]]=update['new']
    return m,f

def approved_satir_followup(m):
    raw=(ROOT/'_satir_assignment_followup_20261017.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='28d82c2edd43afcb0b060189ee6044cbe5cebe2854aafb5bbf9e5e84f50ca6f5','Satir approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert len(f['changes'])==3 and {c['root']:c['new_disp'] for c in f['changes']}=={'satir':'讽','karikatur':'讽ᴷ','sarkasm':'讽ˢᴿ'},'Unexpected satir approval scope'
    assert f['assignment_roots']==['satir'] and f['identifier_only_roots']==['karikatur','sarkasm'],'Unexpected assignment/identifier distinction'
    assert all(c['old_k']==c['new_k']=='讽' for c in f['changes'] if c['root']!='satir'),'Related root assignment drift'
    return m,f

def approved_sperm_distinction_followup(m):
    raw=(ROOT/'_sperm_distinction_followup_20261018.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='92121f3fe3e740f7e09c23898b02ff465a57c21db755e3300747db07b71f50dd','Sperm distinction approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'spermat':'精子','spermati':'精子ˢᴵ','spermatozo':'精子ˢᶻ','spermatocit':'精子胞ᶜᴵ','spermatofit':'精子植ᶠ','spermatogenez':'精子源ᴳ','silf':'精ˢ'}
    assert len(f['changes'])==7 and {c['root']:c['new_disp'] for c in f['changes']}==expected,'Unexpected sperm distinction scope'
    assert f['new_roots']==['spermatozo'] and f['identifier_only_roots']==['silf'],'New root / identifier-only scope drift'
    assert f['expected_priority_rows']['spermatozo']['P']=='5' and f['expected_priority_rows']['spermatozo']['band']=='piv','New root must preserve later-addition priority'
    # The 2026-12-11 anod record extends the historical seed table by one row.
    # Preserve the original approval over the exact bytes it covered.
    additions=(ROOT/'_priority_root_additions_20260712.tsv').read_bytes()
    original, separator, tail=additions.partition(b'\nanod\t')
    assert separator, 'Missing approved anod root addition'
    assert hashlib.sha256(original+b'\n').hexdigest()==f['new_root_addition_sha256'],'Historical root addition ledger drift'
    assert len(f['mirror_updates'])==3 and {u['root'] for u in f['mirror_updates']}=={'spermatocit','spermatofit','spermatogenez'} and not f['other_proof_updates'],'Unexpected mirror scope'
    for update in f['mirror_updates']:
        indexes=[i for i,r in enumerate(m['changes']) if r['root']==update['root']]
        assert len(indexes)==1 and m['changes'][indexes[0]]==update['old'],'Historical sperm mirror record changed'
        assert update['new']['new_k']==update['new']['new_disp']==expected[update['root']] and update['new']['new_id']=='','Internal mirror identifier drift'
        m['changes'][indexes[0]]=update['new']
    return m,f

def approved_dot_greft_followup(m):
    raw=(ROOT/'_dot_greft_assignment_followup_20261018.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='1c508e45d677b6d92e85775e37f53bd4635bd4e45ed8bc38210c4c9e69f89e2d','Dot/greft approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'greft':'移植','dot':'妆','tualet':'妆ᵀ'}
    assert len(f['changes'])==3 and {c['root']:c['new_disp'] for c in f['changes']}==expected,'Unexpected dot/greft approval scope'
    assert f['assignment_roots']==['greft','dot'] and f['identifier_only_roots']==['tualet'] and not f['new_roots'],'Unexpected assignment/identifier distinction'
    assert all(c['old_k']==c['new_k']=='妆' for c in f['changes'] if c['root']=='tualet'),'Tualet assignment must remain unchanged'
    assert not f['proof_updates'],'Historical proof records must remain unchanged'
    return m,f

def approved_six_assignment_followup(m):
    # Later user approval is applied in memory; all historical ledgers stay immutable.
    raw=(ROOT/'_six_assignment_followup_20261020.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='dba3dc1a1a4320d078fba2985742064dd45d4b6efba410ea6891f7a73cfa5f97','Six-assignment approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'bedaŭr':'惜ᴮ','raŭk':'哑ᴿ','buf':'蟆','lofi':'蟆鱼','aŭtomat':'自动','au^tomaci':'自动ᴬᶜ'}
    assert len(f['changes'])==6 and {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected approved assignment scope'
    assert f['assignment_roots']==sorted(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected assignment/root scope'
    assert f['expected_priority_rows']['au^tomaci']['P']=='5','Later-addition priority must remain fixed'
    assert not f['display_reassignment'],'Existing whole-display owner must remain unchanged'
    assert len(f['proof_updates'])==1,'Unexpected historical proof scope'
    for proof in f['proof_updates']:
        assert proof['root']=='telefon' and proof['old']['line']==proof['new']['line']==2856,'Unexpected telefon proof scope'
        assert proof['new']=={k:(v.replace('动ᴬ/a','自动/a') if isinstance(v,str) else v) for k,v in proof['old'].items()},'Only approved automat rendering may change'
        records=[r for r in m['changes'] if r['root']==proof['root']]
        assert len(records)==1
        indexes=[i for i,p in enumerate(records[0]['proof']) if p==proof['old']]
        assert len(indexes)==1,'Historical telefon proof changed'
        records[0]['proof'][indexes[0]]=proof['new']
    return m,f

def approved_mikrob_diafragm_followup(m):
    # Current explicit adoption supersedes historical expectations in memory only.
    raw=(ROOT/'_mikrob_diafragm_followup_20261020.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d265c306fc9e2789b9cf0bbf16bdd8fbb02fcd0b15081bf3fd2571ccd521c4d5','Mikrob/diafragm approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'mikrob':'微生物','diafragm':'隔膜','mikrobicid':'微生物杀','mikrobologi':'微生物学ᴸᴳ'}
    assert len(f['changes'])==4 and {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected approved assignment scope'
    assert f['assignment_roots']==sorted(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected assignment/root scope'
    assert all(f['expected_priority_rows'][r]['P']=='5' for r in ('mikrobicid','mikrobologi')),'Later-addition priority must remain fixed'
    assert not f['display_reassignment'],'Existing whole-display owner must remain unchanged'
    assert len(f['mirror_updates'])==1 and f['mirror_updates'][0]['root']=='mikrobologi' and not f['other_proof_updates'],'Unexpected mirror update scope'
    update=f['mirror_updates'][0]
    indexes=[i for i,r in enumerate(m['changes']) if r['root']=='mikrobologi']
    assert len(indexes)==1 and m['changes'][indexes[0]]==update['old'],'Historical mikrobologi record changed'
    assert update['new']['new_k']==update['new']['new_disp']=='微生物学ᴸᴳ' and update['new']['new_id']=='','Internal logi identifier must be preserved'
    m['changes'][indexes[0]]=update['new']
    return m,f

def approved_tril_sfinks_alcion_followup(m):
    # Explicit current adoption; all historical approval bytes stay immutable.
    raw=(ROOT/'_tril_sfinks_alcion_followup_20261021.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='c21ff3cfc030c0180f435947719b6cc0dcabdba169b5364670a70529080e7631','Tril/sfinks/alcion approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'tril':'颤音','sfinks':'人面狮','alcion':'鸟ᴬᴸ','alced':'鸟ᴬᴰ'}
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment/display scope'
    assert set(f['assignment_roots'])=={'tril','sfinks','alcion'} and f['identifier_only_roots']==['alced'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}==set(f['assignment_roots']),'Only three kanji bodies may change'
    assert f['display_reassignment']=={'鸟ᴬᴸ':['alced','alcion']},'Unexpected legacy/current display owner move'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_anksi_followup(m):
    # Explicit current adoption; all historical approval bytes stay immutable.
    raw=(ROOT/'_anksi_assignment_followup_20261024.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='2bac53ada14ca8af561dc169e8214d6a7bb6092c10397faed40799816c28d2d3','Anksi approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'anksi':'忧ᴬᴷ'}
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment/display scope'
    assert set(f['assignment_roots'])=={'anksi'} and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}=={'anksi'},'Only anksi kanji body may change'
    assert f['display_reassignment']=={},'No existing display owner may move'
    assert f['explicit_keep']['angor']=='忧' and f['explicit_keep']['irigaci']=='水渠' and f['explicit_keep']['tandem']=='串联','Explicit keep choices changed'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_shtip_pensi_sankci_followup(m):
    # Explicit current adoption; all historical approval bytes stay immutable.
    raw=(ROOT/'_shtip_pensi_sankci_followup_20261024.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='0d054b2885ecefa1e347b0235c922fc7a803cbbe28324cd464d5a33040610a67','Three-root approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'ŝtip':'木块','pensi':'年金','sankci':'裁ˢ'}
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment/display scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}==set(expected),'Only three approved kanji bodies may change'
    assert f['display_reassignment']=={},'No existing display owner may move'
    assert f['explicit_keep']['tajl']=='裁' and f['explicit_keep']['tajlor']=='裁ᵀᴿ' and f['explicit_keep']['arbitraci']=='裁ᴬ','Existing 裁 identifiers must stay unchanged'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_four_assignments_20261025_followup(m):
    raw=(ROOT/'_four_assignments_followup_20261025.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='cd99055cf9ae4ce4af57ea416c3c844c19cd86929dd6ad9865d9c3499824aba7','Four-root approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'almenaŭ':'至少','forniks':'拱ᶠ','karen':'船底','naŭz':'恶心'}
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment/display scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}==set(expected),'Only four approved kanji bodies may change'
    assert f['display_reassignment']=={},'No existing display owner may move'
    assert {r:f['explicit_keep'][r] for r in ('ĝis','solstic','volb','kil','s^agrin')}=={'ĝis':'至','solstic':'至ˢ','volb':'拱','kil':'龙骨','s^agrin':'鲨皮'},'Existing owners and deferred shagreen must stay unchanged'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_armatur_reeds_20261025_followup(m):
    raw=(ROOT/'_armatur_reeds_followup_20261025.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='0da34ee440ba0f3c11c627973c93265b7250cfbb9e311d398b658e8320b8791d','Armatur/reeds approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'armatur':'骨架','arund':'苇ᴬ','donak':'苇ᴰ','androzac':'草ᴬᴰ','armoraci':'草ᴬᶜ','diktamn':'草ᴰᴷ'}
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment/display scope'
    assert set(f['assignment_roots'])=={'armatur','arund','donak'} and set(f['identifier_only_roots'])=={'androzac','armoraci','diktamn'} and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}=={'armatur','arund','donak'},'Only three approved kanji bodies may change'
    assert f['display_reassignment']=={'草ᴬᴰ':['arund','androzac'],'草ᴬᶜ':['androzac','armoraci'],'草ᴰᴷ':['donak','diktamn']},'Unexpected display ownership movement'
    assert {r:f['explicit_keep'][r] for r in ('kan','fragmit','brusk','pice','nervoz')}=={'kan':'苇','fragmit':'苇ᶠ','brusk':'暴躁','pice':'云杉','nervoz':'躁'},'Existing owners and explicit keeps must stay unchanged'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_letargi_20261025_followup(m):
    raw=(ROOT/'_letargi_followup_20261025.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='f6d6116eb01413d90904fc547146aed9be6b9b85bfeaf7616fc0fcd5ac24efe6','Letargi approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'letargi':'昏睡'},'Unexpected assignment/display scope'
    assert f['assignment_roots']==['letargi'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}=={'letargi'},'Only letargi kanji body may change'
    assert not f['display_reassignment'],'No existing display ownership may move'
    assert {r:f['explicit_keep'][r] for r in ('emerit','emeritur')}=={'emerit':'退','emeritur':'退休金'},'Retain 退; no emeritur shortening was adopted'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root']=='letargi' for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_madz_tribord_20261025_followup(m):
    raw=(ROOT/'_madz_tribord_followup_20261025.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='fefb6120ca190135aea8e71a6eb5afb11fcc94fb54f4f4d353d1f0f3f099f62a','Madz/tribord approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'madz':'棍ᴹ','tribord':'船右'},'Unexpected assignment/display scope'
    assert f['assignment_roots']==['madz','tribord'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}=={'madz','tribord'},'Only madz/tribord kanji bodies may change'
    assert not f['display_reassignment'],'No existing display ownership may move'
    assert {r:f['explicit_keep'][r] for r in ('proces','procez','klab','babord')}=={'proces':'程ᴾᶜ','procez':'程ᴾᶻ','klab':'棍','babord':'船左'},'Retained root displays changed'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in {'madz','tribord'} for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_shmalc_sfeg_20261025_followup(m):
    raw=(ROOT/'_shmalc_sfeg_followup_20261025.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='a06a0c99cdb7db70a9b586ed6ec7c3c0d62ad6f98e94180841e1c29acc8a2347','Shmalc/sfeg approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'s^malc':'脂ˢ̂','sfeg':'蜂ˢ','simuli':'虫ˢ'},'Unexpected assignment/display scope'
    assert f['assignment_roots']==['s^malc','sfeg'] and f['identifier_only_roots']==['simuli'] and not f['new_roots'],'Unexpected root/identifier scope'
    assert {r['root'] for r in f['changes'] if r['k_changed']}=={'s^malc','sfeg'},'Only shmalc/sfeg kanji bodies may change'
    simuli=next(r for r in f['changes'] if r['root']=='simuli')
    assert simuli['old_k']==simuli['new_k']=='虫' and simuli['old_disp']=='虫ˢᴹ','Simuli may change only its algorithm-derived identifier'
    assert f['display_reassignment']=={'虫ˢ':['sfeg','simuli']},'Unexpected existing display ownership move'
    assert {r:f['explicit_keep'][r] for r in ('klarion','madz','tribord','gras','seb','abel','vesp')}=={'klarion':'嘹','madz':'棍ᴹ','tribord':'船右','gras':'脂','seb':'脂ˢ','abel':'蜂','vesp':'蜂ⱽ'},'Retained root displays changed'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'No existing mirror proof may change'
    assert not any(r['root'] in {'s^malc','sfeg','simuli'} for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_klarion_20261026_followup(m):
    raw=(ROOT/'_klarion_followup_20261026.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='a56ebf0830951fb24441689743d7c2dd74cccee81dc43c3d6564265f349512a7','Klarion approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'klarion':'军号'},'Unexpected assignment scope'
    assert f['assignment_roots']==['klarion'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert f['changes'][0]['old_disp']=='嘹' and f['changes'][0]['new_id']=='','Klarion must remain without identifier'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root']=='klarion' for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_sozi_fobi_20261026_followup(m):
    raw=(ROOT/'_sozi_fobi_followup_20261026.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='c751ab30c8792c75a80f0bf294c8b3fd9a710df085e07be885fa38c686b274a5','Sozi/fobi approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'sozi':'肖ˢ','fobi':'怕ᶠ','fob':'怕ᶠᴼ','simptom':'症','agorafobi':'场ᴬ怕ᶠ','hidrofobi':'水ᴴ怕ᶠ','ksenofobi':'外ᴷˢ怕ᶠ','hidrofob':'水ᴴ怕ᶠᴼ','ksenofob':'外ᴷˢ怕ᶠᴼ','simptomologi':'症学ᴸᴳ'}
    mirrors={'agorafobi','hidrofobi','ksenofobi','hidrofob','ksenofob','simptomologi'}
    assert len(f['changes'])==10 and {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment/display scope'
    assert f['assignment_roots']==['sozi','fobi'] and f['identifier_only_roots']==['fob','simptom'] and not f['new_roots'],'Unexpected semantic scope'
    assert set(f['mirror_roots'])==mirrors and {u['root'] for u in f['mirror_updates']}==mirrors and not f['other_proof_updates'],'Unexpected mirror scope'
    assert f['display_reassignment']=={'怕ᶠ':['fob','fobi'],'症':['fobi','simptom'],'水ᴴ怕ᶠ':['hidrofob','hidrofobi'],'外ᴷˢ怕ᶠ':['ksenofob','ksenofobi']},'Unexpected display ownership move'
    for update in f['mirror_updates']:
        ix=[i for i,r in enumerate(m['changes']) if r['root']==update['root']]
        assert len(ix)==1 and m['changes'][ix[0]]==update['old'],'Historical mirror changed'
        assert update['new']['new_k']==update['new']['new_disp']==expected[update['root']] and update['new']['new_id']=='','Compound internal identifiers changed'
        assert len(update['old']['proof'])==len(update['new']['proof'])
        for a,b in zip(update['old']['proof'],update['new']['proof']):
            assert a['line']==b['line']
            for key in ('learner_rendered_head','academic_rendered_head'):
                assert re.sub('⟦[^⟧]*⟧','',a[key])==re.sub('⟦[^⟧]*⟧','',b[key]),'Root division changed'
        m['changes'][ix[0]]=update['new']
    return m,f

def approved_stal_20261026_followup(m):
    raw=(ROOT/'_stal_followup_20261026.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='31aa25399f724b1afe2f16dc624a35a7a5f27fb3ec99f02749c0d2cf6c2d403a','Stal approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'stal':'畜棚'},'Unexpected assignment scope'
    assert f['assignment_roots']==['stal'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert f['changes'][0]['old_disp']=='马棚' and f['changes'][0]['new_id']=='','Stal must remain without identifier'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root']=='stal' for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_fuz_20261029_followup(m):
    raw=(ROOT/'_fuz_followup_20261029.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d7d9f1355887a032f691db3e17d6754c77e128691008141b7686b36a1de2b8d7','Fuz/fuel approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'fuz':'燃ᶠᶻ','fuel':'燃ᶠ'},'Unexpected fuz/fuel scope'
    assert f['assignment_roots']==['fuz'] and f['metadata_only_roots']==['fuel'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    c={r['root']:r for r in f['changes']}
    assert c['fuz']['old_disp']=='信管' and c['fuz']['new_id']=='fz','Fuz identifier must follow fuel'
    assert c['fuel']['old_disp']==c['fuel']['new_disp']=='燃ᶠ' and c['fuel']['new_id']=='f','Fuel display must remain fixed'
    assert {k for k in c['fuel']['old_row'] if c['fuel']['old_row'][k]!=c['fuel']['new_row'][k]}=={'band'},'Fuel must change only priority metadata'
    old=f['fuel_before_priority_row'];new=f['expected_priority_rows']['fuel']
    assert old['band']=='pejvo' and new['band']=='basic' and {k for k in old if old[k]!=new[k]}=={'band'},'Fuel measurements must remain unchanged'
    master=[line.split('\t') for line in historical_master()]
    fuel=[r for r in master if len(r)>=3 and r[1]=='fuel']
    assert len(fuel)==1 and fuel[0][0]=='content' and fuel[0][2]=='燃','Approved fuel master priority drift'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in {'fuz','fuel'} for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_ligatur_20261031_followup(m):
    raw=(ROOT/'_ligatur_followup_20261031.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='a290751f80ea0731b8b00305909b43c76aef6d137c1b879214fb48015d53d300','Ligatur approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'ligatur':'结ᴸᵀ'},'Unexpected assignment scope'
    assert f['assignment_roots']==['ligatur'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert f['changes'][0]['old_disp']=='结扎' and f['changes'][0]['new_id']=='lt','Ligatur must use the original generated lt identifier'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root']=='ligatur' for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_adopted_20261101_followup(m):
    raw=(ROOT/'_adopted_followup_20261101.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='3605678a92617ffef405136fc02da97d5a55ffde6a8e1ca2caa18578050d4fc6','20261101 approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'karot':'参ᴷ','panak':'参ᴾ','ginseng':'参ᴳ','karoten':'参ᴷ素','instig':'促ᴵ','elegi':'哀歌','delic':'悦ᴰ','delekt':'悦ᴰᴷ','pense':'草ᴾᴺ','psilofit':'草ᴾˢ','pasiflor':'草ᴾᶠ'}
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])=={'karot','panak','ginseng','karoten','instig','elegi','delic'} and set(f['identifier_only_roots'])=={'delekt','pense','psilofit','pasiflor'} and not f['new_roots'],'Unexpected root scope'
    assert f['display_reassignment']=={'草ᴾᴺ':['panak','pense'],'草ᴾˢ':['pense','psilofit'],'草ᴾᶠ':['psilofit','pasiflor'],'悦ᴰ':['delekt','delic']},'Unexpected display ownership movement'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'Existing mirror proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_eufori_sofism_20261102_followup(m):
    raw=(ROOT/'_eufori_sofism_followup_20261102.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='4df5389078d0a7be1905bb9bf4fbfe96992703def4373af12d4701a849264b16','20261102 approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'eu^fori':'快ᴱ','sofism':'伪辩'}
    expected_class={'eu^fori':'content','sofism':'content'}
    assert f['expected_master_classification']==expected_class,'Unexpected master classification scope'
    master_rows=[line.split('\t') for line in historical_master()]
    for root,classification in expected_class.items():
        rows=[row for row in master_rows if len(row)>=3 and row[1]==root]
        assert len(rows)==1 and rows[0][0]==classification,'Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_hibisk_20261102_followup(m):
    raw=(ROOT/'_hibisk_followup_20261102.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='30a85970dac38f43edbbf5e37134bcee9cb7d0a7c468183bf351178bf7f7e83f','hibisk approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'hibisk':'芙'}
    assert f['expected_master_classification']=={'hibisk':'content'},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    matches=[row for row in rows if len(row)>=3 and row[1]=='hibisk']
    assert len(matches)==1 and matches[0][0]=='content','Approved hibisk master classification drift'
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert f['assignment_roots']==['hibisk'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root']=='hibisk' for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_four_assignments_20261106_followup(m):
    raw=(ROOT/'_four_assignments_followup_20261106.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='7c6293b079a44b687aaa80f08c3c25f2317c5b056efd04f825a00a62885fd460','Four assignment approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'slum':'贫区','mastik':'胶ᴹ','ekspektor':'咳出','kokle':'耳螺'}
    assert f['expected_master_classification']=={r:'content' for r in expected},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]=='content','Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_three_assignments_20261107_followup(m):
    raw=(ROOT/'_three_assignments_followup_20261107.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='ced926c816140f51dd558a07294532c5e6c18447dad50478fe54644a82f22085','Three assignment approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'arbitr':'任ᴬᴿ','eklektik':'折中','kalejdoskop':'万花镜'}
    assert f['expected_master_classification']=={r:'content' for r in expected},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]=='content','Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_five_assignments_20261107_followup(m):
    raw=(ROOT/'_five_assignments_followup_20261107.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='8f65d8fba95cd26130a17273e613b0d817b1093ed396c3352d54312cc84b1589','Five assignment approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'streb':'努ˢ','vind':'包ⱽ','steg':'支ˢ','fotel':'肘椅','deprim':'消沉'}
    assert f['expected_master_classification']=={r:('pejvo' if r=='deprim' else 'content') for r in expected},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]==f['expected_master_classification'][root],'Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_three_shared_assignments_20261107_followup(m):
    raw=(ROOT/'_three_shared_assignments_followup_20261107.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='158a84db1913a26e361a7aa5b235d3752f1f38f49f4c2f1182e7fd410e978c64','Three shared assignment approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'kompuls':'迫ᴷ','langvor':'疲ᴸᴺ','setl':'住ˢ'}
    assert f['expected_master_classification']=={r:'content' for r in expected},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]==f['expected_master_classification'][root],'Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_infest_20261107_followup(m):
    raw=(ROOT/'_infest_followup_20261107.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d6decb126677066f6618b8593d4509781604f1a82502fdd75a4fd50ddf03db9f','infest approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'infest':'侵ᴵᶠ'}
    assert f['expected_master_classification']=={r:'content' for r in expected},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]==f['expected_master_classification'][root],'Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_frog_20261107_followup(m):
    raw=(ROOT/'_frog_followup_20261107.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='69716f1f83e7803e37f97a79eaa956c65339cde18db5c2c9eba65baaf394df11','frog approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'frog':'轨叉'}
    assert f['expected_master_classification']=={r:'content' for r in expected},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]==f['expected_master_classification'][root],'Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    return m,f

def approved_mitoz_20261108_followup(m):
    raw=(ROOT/'_mitoz_followup_20261108.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d688bd996795e8bb92ed789309bb53de5ce47c523fe377b0a515da5d195942cd','mitoz/kariokinez/ambl approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'mitoz':'丝分','kariokinez':'丝分ᴷ','ambl':'对侧步'}
    assert f['expected_master_classification']=={'mitoz':'content','kariokinez':'piv','ambl':'content'},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    for root in expected:
        matches=[row for row in rows if len(row)>=3 and row[1]==root]
        assert len(matches)==1 and matches[0][0]==f['expected_master_classification'][root],'Approved master classification drift: '+root
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert set(f['assignment_roots'])==set(expected) and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    assert f['preserved_late_addition_priority']=={'kariokinez':'5'} and f['expected_priority_rows']['kariokinez']['P']=='5','Late-added root priority must stay reserved'
    return m,f

def approved_spekulativ_20261108_followup(m):
    raw=(ROOT/'_spekulativ_followup_20261108.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='6b3284f38e6cc3d4437bfa47e5d563bf0407c1f1ee0bad99af0667c4026ef777','spekulativ approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    expected={'spekulativ':'思辨'}
    assert f['expected_master_classification']=={'spekulativ':'content'},'Unexpected master classification scope'
    rows=[line.split('\t') for line in historical_master()]
    matches=[row for row in rows if len(row)>=3 and row[1]=='spekulativ']
    assert len(matches)==1 and matches[0][0]=='content','Approved master classification drift: spekulativ'
    assert {r['root']:r['new_disp'] for r in f['changes']}==expected,'Unexpected assignment scope'
    assert f['assignment_roots']==['spekulativ'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root'] in expected for r in m['changes']),'Unexpected historical mirror overlap'
    assert f['explicit_keep']['diven']=='猜' and f['explicit_keep']['konjekt']=='猜ᴷ','Guessing roots must stay shared'
    return m,f

def approved_invit_20261111_followup(m):
    raw=(ROOT/'_invit_followup_20261111.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='b543fff9f0d3a77470afc758583ae541634066905ce3f1516b8b13db2499d3ba','invit approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'invit':'招'},'Unexpected invit scope'
    assert f['assignment_roots']==['invit'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected invit root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Existing ownership/proofs must not change'
    assert not any(r['root']=='invit' for r in m['changes']),'Unexpected historical mirror overlap'
    rows=[line.split('\t') for line in historical_master()]
    matches=[r for r in rows if len(r)>=3 and r[1]=='invit']
    assert len(matches)==1 and matches[0][:3]==['content','invit','招'],'invit master classification drift'
    return m,f

def approved_explicit_occurrence_senses_20261111():
    raw=(ROOT/'_explicit_occurrence_approval_20261111.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='dbce20210149a1356eb16abc01bd7905d885042f29ef5760a93c9ee849f82a1b','Explicit mineral approval changed'
    f=json.loads(raw)
    assert set(f['files'])==set(current114['explicit_files']), 'Explicit mineral artifact set changed'
    assert f['sense_key']=='nefrit.mineral' and f['mineral_disp']=='软玉ᴺ' and f['default_disp']=='肾ᴺ炎ᵀ','Explicit mineral approval scope changed'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    p=rows('_p_work.csv',',')
    assert sc['nefrit']['disp']=='肾ᴺ炎ᵀ','Default nephritis must remain unchanged'
    assert sc['mol']['disp']+sc['gem']['disp']=='软玉','Reserved component spelling changed'
    assert not any(r['k']=='软玉' for r in p),'Bare soft-jade composite is reserved; review new core group explicitly'
    displays={r['disp'] for r in sc.values()}|{r['disp'] for r in rows('_context_identifier_sidecar.tsv')}|{r['overrideDisp'] for r in rows('_homonym_disp.tsv')}
    assert '软玉ᴺ' not in displays,'Explicit mineral display must not change an existing owner'

def approved_vermicel_pivot_20261112_followup(m):
    raw=(ROOT/'_vermicel_pivot_followup_20261112.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='7ceb192065b2a701b4d0c5d1b2ed68e0ea530ffe58e7b986a9f991a38107d18f','vermicel/pivot approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'vermic^el':'细面','pivot':'轴ᴾ','piruet':'旋ᴾ'},'Unexpected vermicel/pivot scope'
    assert f['assignment_roots']==['vermic^el','pivot'] and f['identifier_only_roots']==['piruet'] and not f['new_roots'],'Unexpected root scope'
    assert f['display_reassignment']=={'旋ᴾ':{'old_root':'pivot','new_root':'piruet'}},'Unexpected display reassignment'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'Historical mirror proofs must not change'
    assert not any(r['root'] in {'vermic^el','pivot','piruet'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,classification,kanji in [('vermic^el','pejvo','细面'),('pivot','pejvo','轴'),('piruet','content','旋'),('s^utr','content','百叶窗')]:
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==[classification,root,kanji],'Approved master classification/keep drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_admir_20261113_followup(m):
    raw=(ROOT/'_admir_followup_20261113.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='cfd33fefd88a4d942b826abe8ec8ace41cd12f2a0960812b1197ddb6902eea06','admir approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'admir':'赏','aprez':'赏ᴬᴾ'},'Unexpected admir scope'
    assert f['assignment_roots']==['admir'] and f['identifier_only_roots']==['aprez'] and not f['new_roots'],'Unexpected root scope'
    assert f['display_reassignment']=={'赏':{'old_root':'aprez','new_root':'admir'}},'Unexpected display reassignment'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'Historical mirror proofs must not change'
    assert not any(r['root'] in {'admir','aprez'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,classification,kanji in [('admir','content','赏'),('aprez','content','赏'),('arorut','content','葛')]:
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==[classification,root,kanji],'Approved master classification/keep drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_inteligent_20261113_followup(m):
    raw=(ROOT/'_inteligent_followup_20261113.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='2b2e88695638846b09a26e263936b11203d0a1709860a4f01281aed5692ac12a','inteligent approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'inteligent':'智ᴵᴳ'},'Unexpected inteligent scope'
    assert f['assignment_roots']==['inteligent'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root']=='inteligent' for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    matches=[r for r in master if len(r)>=3 and r[1]=='inteligent']
    assert len(matches)==1 and matches[0][:3]==['content','inteligent','智'],'Approved master classification drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        if root in {'inund','diluv'}:  # superseded only by approved_inund_20261113_followup below
            continue
        if root=='teozof':
            assert display=='神智' and sc[root]['disp']=='神ᵀ智'
            continue
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_inund_20261113_followup(m):
    raw=(ROOT/'_inund_followup_20261113.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='e87394c59289453c5537d9d81709fcc0003e9151797aa572d5a7b433af3a548d','inund approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'inund':'洪','diluv':'洪ᴰ'},'Unexpected inund scope'
    assert f['assignment_roots']==['inund'] and f['identifier_only_roots']==['diluv'] and not f['new_roots'],'Unexpected root scope'
    assert f['display_reassignment']=={'洪':{'old_root':'diluv','new_root':'inund'}},'Unexpected display reassignment'
    assert f['supersedes_prior_keep']=={'_inteligent_followup_20261113.json':{'inund':'淹','diluv':'洪'}},'Unapproved keep supersession'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'Historical mirror proofs must not change'
    assert not any(r['root'] in {'inund','diluv'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root in ['inund','diluv']:
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==['content',root,'洪'],'Approved master classification drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        if root=='teozof':
            assert display=='神智' and sc[root]['disp']=='神ᵀ智'
            continue
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_masag_pauz_20261114_followup(m):
    raw=(ROOT/'_masag_pauz_followup_20261114.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d51da7d1385d1f1bb9d1cea632c571a00ba1a52302108d8fb5fecf1e23fa8bee','masaĝ/paŭz approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'masaĝ':'揉ᴹ','paŭz':'停ᴾ'},'Unexpected masaĝ/paŭz scope'
    assert f['assignment_roots']==['masaĝ','paŭz'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root'] in {'masaĝ','paŭz'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,kanji in {'masaĝ':'揉','paŭz':'停'}.items():
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==['content',root,kanji],'Approved master classification drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_gajn_sor_20261114_followup(m):
    raw=(ROOT/'_gajn_sor_followup_20261114.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='5001a2648d004e07b5fc942a7750c03a7fa9b2e908b464f50999ab632d2b94ac','gajn/sor approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'gajn':'获ᴳ','sor':'升ˢ'},'Unexpected gajn/sor scope'
    assert f['assignment_roots']==['gajn','sor'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root'] in {'gajn','sor'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,kanji in {'gajn':'获','sor':'升'}.items():
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==['content',root,kanji],'Approved master classification drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_sakristi_sambuk_svarm_20261114_followup(m):
    raw=(ROOT/'_sakristi_sambuk_svarm_followup_20261114.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='83d425eaa5ecbb943e275ecee755340e8bffdd4d07f283fbeedfc980e17c2af1','sakristi/sambuk/svarm approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'sakristi':'圣器室','sambuk':'接骨木','svarm':'群ˢ'},'Unexpected adopted scope'
    assert f['assignment_roots']==['sakristi','sambuk','svarm'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root'] in {'sakristi','sambuk','svarm'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,kanji in {'sakristi':'圣器室','sambuk':'接骨木','svarm':'群'}.items():
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==[f['expected_master_classification'][root],root,kanji],'Approved master classification drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_beton_20261114_followup(m):
    raw=(ROOT/'_beton_followup_20261114.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='f55efeb757bc4c482d4d8f5fd3bb7e7d939da4d598174258b823a03041838cf7','beton approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'beton':'混凝土'},'Unexpected adopted scope'
    assert f['assignment_roots']==['beton'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root']=='beton' for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    matches=[r for r in master if len(r)>=3 and r[1]=='beton']
    assert len(matches)==1 and matches[0][:3]==['pejvo','beton','混凝土'],'Approved master classification drift: beton'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    return m,f

def approved_ego_20261115_followup(m):
    raw=(ROOT/'_ego_followup_20261115.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='8330ece766116bd93c72a91102125377bc1c327c3054d50753086962b506fe76','ego approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'ego':'我ᴱ','egoist':'我ᴱ家'},'Unexpected adopted scope'
    assert f['assignment_roots']==['ego','egoist'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root'] in {'ego','egoist'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,k in [('ego','我'),('egoist','我ᴱ家')]:
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==[f['expected_master_classification'][root],root,k],'Approved master classification drift: '+root
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicitly preserved display drift: '+root
    assert sc['egoist']['kanji']==sc['egoist']['disp']=='我ᴱ家' and sc['egoist']['id']=='','Internal component identifier must be kept'
    return m,f

def approved_rekrut_20261115_followup(m):
    raw=(ROOT/'_rekrut_followup_20261115.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='20aedea5736554c0ea31c66b606585dfb76cd4782952fb5d5470f769ea01fb7f','rekrut approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'rekrut':'新兵'},'Unexpected adopted scope'
    assert f['assignment_roots']==['rekrut'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root']=='rekrut' for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    matches=[r for r in master if len(r)>=3 and r[1]=='rekrut']
    assert len(matches)==1 and matches[0][:3]==['pejvo','rekrut','新兵'],'Approved master drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicit preserved display drift: '+root
    assert sc['rekrut']['kanji']==sc['rekrut']['disp']=='新兵' and sc['rekrut']['id']=='','Unexpected identifier'
    return m,f

def approved_grenat_20261115_followup(m):
    raw=(ROOT/'_grenat_followup_20261115.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='efe8ab4a3ffab7c7e36342af575dbdc96aa5293870de971a0c8155e9085b3a14','grenat approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'grenat':'榴石'},'Unexpected adopted scope'
    assert f['assignment_roots']==['grenat'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved reassignment or historical proof change'
    assert not any(r['root']=='grenat' for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    matches=[r for r in master if len(r)>=3 and r[1]=='grenat']
    assert len(matches)==1 and matches[0][:3]==['content','grenat','榴石'],'Approved master drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicit preserved display drift: '+root
    assert sc['grenat']['kanji']==sc['grenat']['disp']=='榴石' and sc['grenat']['id']=='','Unexpected identifier'
    return m,f

def approved_saum_ampol_20261115_followup(m):
    raw=(ROOT/'_saum_ampol_followup_20261115.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='b4c2f06ab15b2b550a6928ca501bfa22315bdec814cd86b1b45df41df48c6ffc','saum/ampol approval ledger identity changed'
    f=json.loads(raw)
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'ŝaŭm':'泡','ampol':'泡ᴬ'},'Unexpected adopted scope'
    assert f['assignment_roots']==['ŝaŭm'] and f['identifier_only_roots']==['ampol'] and not f['new_roots'],'Unexpected root scope'
    assert f['display_reassignment']=={'泡':{'before':'ampol','after':'ŝaŭm'}},'Unapproved ownership change'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved historical proof change'
    assert not any(r['root'] in {'ŝaŭm','ampol'} for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root in ['ŝaŭm','ampol']:
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==['content',root,'泡'],'Approved master drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicit preserved display drift: '+root
    assert sc['ŝaŭm']['kanji']==sc['ŝaŭm']['disp']=='泡' and sc['ŝaŭm']['id']=='','Unexpected foam identifier'
    assert sc['ampol']['kanji']=='泡' and sc['ampol']['disp']=='泡ᴬ' and sc['ampol']['id']=='a','Unexpected ampol identifier'
    return m,f

def approved_kvorum_20261115_followup(m):
    raw=(ROOT/'_kvorum_followup_20261115.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='bfa250100b6a33939c31f0b96abc95cd0eddcb57a8f1ba1848f5c7e12c557518','kvorum approval ledger identity changed'
    f=json.loads(raw)
    assert f['approved'] is True and f['status']=='APPROVED_AFTER_EXPLICIT_USER_CONFIRMATION','Current adoption status invalid'
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'kvorum':'够数'},'Unexpected adopted scope'
    assert f['assignment_roots']==['kvorum'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root scope'
    assert not f['display_reassignment'],'Unexpected existing complete-key ownership change'
    assert not f['mirror_updates'] and not f['other_proof_updates'],'Unapproved historical proof change'
    assert not any(r['root']=='kvorum' for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    matches=[r for r in master if len(r)>=3 and r[1]=='kvorum']
    assert len(matches)==1 and matches[0][:3]==['content','kvorum','够数'],'Approved master drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicit preserved display drift: '+root
    assert sc['kvorum']['kanji']==sc['kvorum']['disp']=='够数' and sc['kvorum']['id']=='','Unexpected kvorum identifier'
    return m,f

def approved_desegn_piktur_20261116_followup(m):
    raw=(ROOT/'_desegn_piktur_followup_20261116.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='7ff428d2e7f130818bb1548bcd71611bdfa65b4f31fa500704e1670f41cc111e','Drawing-root approval ledger identity changed'
    f=json.loads(raw)
    assert f['approved'] is True and f['status']=='APPROVED_EXPLICIT_USER_ADOPTION','Unapproved drawing change'
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'desegn':'描ᴰ','piktur':'绘'},'Unexpected drawing-root scope'
    assert f['assignment_roots']==['desegn','piktur'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root changes'
    assert f['display_reassignment']=={'绘':['desegn','piktur']},'Unexpected owner migration'
    assert not f['mirror_updates'] and len(f['other_proof_updates'])==1,'Unexpected historical proof scope'
    assert not any(r['root'] in ('desegn','piktur') for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    for root,category,kanji in [('desegn','content','描'),('piktur','piv','绘')]:
        matches=[r for r in master if len(r)>=3 and r[1]==root]
        assert len(matches)==1 and matches[0][:3]==[category,root,kanji],'Approved master drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicit retained display drift: '+root
    assert sc['desegn']['disp']=='描ᴰ' and sc['desegn']['id']=='d','desegn identifier drift'
    assert sc['piktur']['disp']=='绘' and sc['piktur']['id']=='','piktur identifier drift'
    for u in f['other_proof_updates']:
        assert u['root']=='geometri' and u['proof_index']==5 and u['old']['line']==u['new']['line']==12828,'Unexpected proof address'
        rs=[r for r in m['changes'] if r['root']==u['root']]
        assert len(rs)==1 and rs[0]['proof'][u['proof_index']]==u['old'],'Historical proof changed'
        for key in ('learner_rendered_head','academic_rendered_head'):
            assert re.sub('⟦[^⟧]*⟧','',u['old'][key])==re.sub('⟦[^⟧]*⟧','',u['new'][key]),'Proof decomposition changed'
        rs[0]['proof'][u['proof_index']]=u['new']
    return m,f

def approved_flan_20261118_followup(m):
    raw=(ROOT/'_flan_followup_20261118.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='b4e4a849bdb23617504d12f1db2a87d7a1820dca95b8c20a03cc955014cb6fc1','flan approval ledger identity changed'
    f=json.loads(raw)
    assert f['approved'] is True and f['status']=='APPROVED_EXPLICIT_USER_ADOPTION','Unapproved flan change'
    for name,digest in f['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Historical approval ledger changed: '+name
    assert {r['root']:r['new_disp'] for r in f['changes']}=={'flan':'饼ᶠ'},'Unexpected flan scope'
    assert f['assignment_roots']==['flan'] and not f['identifier_only_roots'] and not f['new_roots'],'Unexpected root changes'
    assert not f['display_reassignment'] and not f['mirror_updates'] and not f['other_proof_updates'],'Unexpected migration or proof changes'
    assert not any(r['root']=='flan' for r in m['changes']),'Unexpected historical mirror overlap'
    master=[line.split('\t') for line in historical_master()]
    matches=[r for r in master if len(r)>=3 and r[1]=='flan']
    assert len(matches)==1 and matches[0][:3]==['content','flan','饼'],'Approved master drift'
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    for root,display in f['explicit_keep'].items():
        assert sc[root]['disp']==display,'Explicit retained display drift: '+root
    assert sc['flan']['disp']=='饼ᶠ' and sc['flan']['id']=='f','flan identifier drift'
    assert sc['sufle']['disp']=='蛋奶酥' and sc['tort']['disp']=='饼','Pastry sharing drift'
    return m,f

def checked_assignment_approval(name, digest, superseded_keeps=None, revised_rows=None):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, 'Approval ledger changed: ' + name
    approval = json.loads(raw)
    for name, digest in approval['preserved_ledger_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, 'Prior approval changed: ' + name
    master = [line.split('\t') for line in historical_master()]
    for change in approval['changes']:
        root = change['root']
        matches = [row[:3] for row in master if len(row) >= 3 and row[1] == root]
        kanji = (revised_rows or {}).get(root, {}).get('new', {}).get('kanji', change['new_k'])
        assert matches == [[approval['expected_master_classification'][root], root, kanji]], 'Approved master drift: ' + root
    current = {row['root']: row['disp'] for row in rows('_identifier_sidecar.tsv')}
    superseded_keeps = superseded_keeps or {}
    assert superseded_keeps.items() <= approval['explicit_keep'].items(), 'Superseded keep does not match the historical decision'
    for root, display in approval['explicit_keep'].items():
        if root in superseded_keeps:
            continue
        assert current[root] == display, 'Explicit retained display drift: ' + root
    return approval

def audit(inputs_only=False,core_only=False):
    check_wing2(inputs_only)
    check_prof4(inputs_only)
    check_inter3(inputs_only)
    check_flower8(inputs_only)
    check_tet6(inputs_only)
    check_mei2(inputs_only)
    check_fen1(inputs_only)
    check_mem6(inputs_only)
    check_sap4(inputs_only)
    check_om8(inputs_only)
    check_om19(inputs_only)
    check_lip8(inputs_only)
    check_xyl5(inputs_only)
    check_fag29(inputs_only)
    check_photo3(inputs_only)
    check_hipo9(inputs_only)
    check_arke8(inputs_only)
    check_current114(inputs_only)
    m=json.loads((ROOT/MANIFEST).read_text(encoding='utf-8'))
    m,followup=approved_uve_followup(m)
    m,observatory_followup=approved_observatori_followup(m)
    m,current_followup=approved_nostalgi_onk_fortres_followup(m)
    m,satir_followup=approved_satir_followup(m)
    m,sperm_followup=approved_sperm_distinction_followup(m)
    m,dot_greft_followup=approved_dot_greft_followup(m)
    m,six_followup=approved_six_assignment_followup(m)
    m,mikrob_followup=approved_mikrob_diafragm_followup(m)
    m,tril_followup=approved_tril_sfinks_alcion_followup(m)
    m,anksi_followup=approved_anksi_followup(m)
    m,sps_followup=approved_shtip_pensi_sankci_followup(m)
    m,four_20261025_followup=approved_four_assignments_20261025_followup(m)
    m,armatur_reeds_followup=approved_armatur_reeds_20261025_followup(m)
    m,letargi_followup=approved_letargi_20261025_followup(m)
    m,madz_tribord_followup=approved_madz_tribord_20261025_followup(m)
    m,shmalc_sfeg_followup=approved_shmalc_sfeg_20261025_followup(m)
    m,klarion_followup=approved_klarion_20261026_followup(m)
    m,sozi_fobi_followup=approved_sozi_fobi_20261026_followup(m)
    m,stal_followup=approved_stal_20261026_followup(m)
    m,fuz_followup=approved_fuz_20261029_followup(m)
    m,ligatur_followup=approved_ligatur_20261031_followup(m)
    m,adopted_followup=approved_adopted_20261101_followup(m)
    m,eufori_sofism_followup=approved_eufori_sofism_20261102_followup(m)
    m,hibisk_followup=approved_hibisk_20261102_followup(m)
    m,four_assignments_followup=approved_four_assignments_20261106_followup(m)
    m,three_assignments_followup=approved_three_assignments_20261107_followup(m)
    m,five_assignments_followup=approved_five_assignments_20261107_followup(m)
    m,three_shared_assignments_followup=approved_three_shared_assignments_20261107_followup(m)
    m,infest_followup=approved_infest_20261107_followup(m)
    m,frog_followup=approved_frog_20261107_followup(m)
    m,mitoz_followup=approved_mitoz_20261108_followup(m)
    m,spekulativ_followup=approved_spekulativ_20261108_followup(m)
    m,invit_followup=approved_invit_20261111_followup(m)
    m,vermicel_pivot_followup=approved_vermicel_pivot_20261112_followup(m)
    m,admir_followup=approved_admir_20261113_followup(m)
    m,inteligent_followup=approved_inteligent_20261113_followup(m)
    m,inund_followup=approved_inund_20261113_followup(m)
    m,masag_pauz_followup=approved_masag_pauz_20261114_followup(m)
    m,gajn_sor_followup=approved_gajn_sor_20261114_followup(m)
    m,sakristi_sambuk_svarm_followup=approved_sakristi_sambuk_svarm_20261114_followup(m)
    m,beton_followup=approved_beton_20261114_followup(m)
    m,ego_followup=approved_ego_20261115_followup(m)
    m,rekrut_followup=approved_rekrut_20261115_followup(m)
    m,grenat_followup=approved_grenat_20261115_followup(m)
    m,saum_ampol_followup=approved_saum_ampol_20261115_followup(m)
    m,kvorum_followup=approved_kvorum_20261115_followup(m)
    m,desegn_piktur_followup=approved_desegn_piktur_20261116_followup(m)
    m,flan_followup=approved_flan_20261118_followup(m)
    aline_ekvator_followup = checked_assignment_approval('_aline_ekvator_followup_20261118.json', '4b2ffb56489e59dce4aaef1f54a0c67d73d0e835e867ff8b448f0386031f8817')
    independent_bytes = (ROOT / '_independent_singletons_followup_20261123.json').read_bytes()
    assert hashlib.sha256(independent_bytes).hexdigest() == 'c84db0e0147b73a3164578e2b6e223c749f52362953d00877d276885ecf7ba27', 'Singleton approval changed'
    independent = json.loads(independent_bytes)
    revisions = independent['changes']
    anti_alignment = checked_assignment_approval('_anti_alignment_followup_20261219.json', 'e5dabb6b30203a5397c919f8027563323aa484551675da9ba4359f613b2809b4')
    anti_rows = {r['root']: {'new': r['new_row']} for r in anti_alignment['changes']}
    grasses_wave = checked_assignment_approval('_grasses_and_animals_followup_20261219.json', 'aded336cc90db93c2239bc92a6130c12ad09c68be7b9a35ad5372a4ffef98a55')
    aviation_wave = checked_assignment_approval('_aviation_and_birds_followup_20261219.json', 'fc0b2674678059334ddecf8235ee54e5092e19843077b361d91977397213cb7c')
    wings_wave = checked_assignment_approval('_wings_birds_followup_20261218.json', 'ed18d0d09db99b30fcb702e8783eed56bd3df01f2b22bdff2e71119f90fe97a5')
    eleven_wave = checked_assignment_approval('_particles_birds_followup_20261217.json', 'f4f41434c3e49cf3ca56b2852eab562c70b59ee14a65f055e13af67c6cc74c91')
    indik_wave = checked_assignment_approval('_indikator_nautik_followup_20261217.json', 'f0ad48537b658839ea6a5cc3e3f6607aeef85fb84937d2eb866d09b7603c8f06')
    gazelle_wave = checked_assignment_approval('_antelope_beetle_dietik_followup_20261217.json', 'd6754be1d952651a3d05b3247ef903729afb00845710970605376b8f907be66a')
    logi_wave = checked_assignment_approval('_antifon_logi_and_animals_followup_20261217.json', '2b5177fc7d4cb095f597466a1fb3d79994b1caa64ebe9c7bd8864b95b3e4382b', revised_rows=anti_rows)
    anti_bio_wave = checked_assignment_approval('_anticiklon_piral_and_five_followup_20261217.json', '6cdc6582717f27d6f29c1d842e0dad5401b999a6fa4170f571c4aad408ce2b8e', revised_rows=anti_rows)
    pouch_wave = checked_assignment_approval('_marsupial_kaupoks_paleozoik_followup_20261216.json', 'b41e4bb1551af850ddd311fecf46d8b734cb94aa811c2065a9e76c06805c8108')
    opposite_wave = checked_assignment_approval('_antheli_antistrof_followup_20261216.json', '73727f8911d456db2a75415c8a559fa551cf9fa5eb11b4336bdfda25cd06589e', superseded_keeps=anti_alignment['superseded_keeps']['_antheli_antistrof_followup_20261216.json'], revised_rows=anti_rows)
    ephedra_wave = checked_assignment_approval('_ephedra_pteraspid_followup_20261216.json', 'f24dce8f6f36fbf1d7cfa2e93a73b4989f97dd15afb7cc0a4c8c1bc25c8fc0a7')
    meter_wave = checked_assignment_approval('_metr_metri_followup_20261216.json', '8dd8d649f551c2bde0d4d2ddbadaac66642536e397f25c9fd1c7394c488252f6')
    grouse_wave = checked_assignment_approval('_bonazi_grouse_and_ten_followup_20261214.json', '272d1912558ee47ccbb1feb5cb9683dfb858fe29958af2e6827b5b3521ab23fb', revised_rows={item['root']: {'new': item['new_row']} for item in meter_wave['changes']})
    sequoia_wave = checked_assignment_approval('_sequoia_pterodactyl_followup_20261213.json', 'd339f862cce67144deeb96f25b0758a32334cbebef066b49c6364b01d65879b2')
    glacier_wave = checked_assignment_approval('_glacier_ice_river_followup_20261213.json', 'bcc880992da5df7940ec4f3223a18c569b2a7031fc1bab50d2566d1f122f55cc')
    venado_wave = checked_assignment_approval('_venad_akumulator_ik_followup_20261213.json', 'a90e41870a1de108ae8c4bce60e8345ae7f5f3e88c15fc06042f33d4ad1b4507')
    regul_wave = checked_assignment_approval('_termoreguligil_insects_followup_20261213.json', 'd0272f256ce6ac1ea190a2b2b814ed72cbac5a27453ab29cd4abb5794e900833', superseded_keeps={'glac^er': '冰川'})
    term_wave = checked_assignment_approval('_termometr_safran_followup_20261213.json', 'f92960211af99db90004c8ed60bbd69ae0424ca451352abf15b6ff34a34aa228')
    latir_wave = checked_assignment_approval('_latir_polikromi_followup_20261213.json', 'fa43a56c3a6415a65a674e048ea7907add251d880484dcf28ef01350ef8a281f')
    mega_tele = checked_assignment_approval('_megateri_telegraf_followup_20261213.json', 'bcc81c68913c3424a0749409bef2ed37c547cfacc3145cf37d81f01982df2a2f', revised_rows=anti_rows)
    audio_devices = checked_assignment_approval('_fonograf_magnetofon_followup_20261213.json', '6712ca10484ee78907a2cb6d3f432f904cbfd767c55d272dfbae877ca8d602a5')
    kredit_trilobit = checked_assignment_approval('_kredit_trilobit_followup_20261213.json', 'ff4a8d6b57fd9f85f7cd41271817a09f5ce1c86eff69c3a66badb45aa77248f9')
    tang_anti = checked_assignment_approval('_tang_anti_and_five_followup_20261212.json', '7a342ce59a39558a6826a36950ffeb2d41c217dccab7a696c0b163386baf3b32', superseded_keeps=anti_alignment['superseded_keeps']['_tang_anti_and_five_followup_20261212.json'], revised_rows=anti_rows)
    engineer_saccharide = checked_assignment_approval('_engineer_saccharide_followup_20261212.json', 'af4faf5320b6588b7bc9cc445d81049a90a56f5b1142131044f0240ea18aa3b3')
    deer_vine = checked_assignment_approval('_deer_vine_followup_20261212.json', '1fe43bedefa9028c6b0f5a91694155fd263871ad6f2bf08aa5433cf08ba45838')
    skafark = checked_assignment_approval('_skafark_followup_20261212.json', '66ea9f3085d53e6faf9559255a7e45b41ea2f90d87bc0d28a97a670663ad53c1')
    holoste_onkocerk = checked_assignment_approval('_holoste_onkocerk_followup_20261212.json', '4802d9db3eddad95ee69d7077456b140501a4bafc4ee92b366e36414674c84ba')
    vukeri_paleont = checked_assignment_approval('_vukeri_paleont_followup_20261212.json', '61c019e08011b7712fd6cb0a3b7aa9afc7b6a6235207b3418c191a7e8e38c3ca')
    spat_cece_glosin = checked_assignment_approval('_spat_cece_glosin_followup_20261211.json', '8ac0a9e2467a62280c5dbc57795d2ef9a38021ab107c95b164ebe34806eeb5af')
    serval_anod = checked_assignment_approval('_serval_pudu_ojstr_anod_followup_20261211.json', 'cd3b4e7c423ab5d8047f99daa81244bdb1a58f9e6fae82bc68fb522133d4f47c')
    addition = serval_anod['root_addition']
    assert hashlib.sha256((ROOT/addition['file']).read_bytes()).hexdigest()==addition['sha256'], 'Approved anod root addition drift'
    muskarden_anodont = checked_assignment_approval('_muskarden_anodont_followup_20261211.json', '1d2f6f295d08741d64da59beef0afe271abc5973b18e4b09128ce7d1d00c2b65')
    dromi_triceratop = checked_assignment_approval('_dromi_triceratop_followup_20261207.json', 'dbee8d960726a22bec280a354ff84471e497c7b60eacc1b8f4d27bf0b39b668f')
    geotrup_izo = checked_assignment_approval('_geotrup_izopropil_followup_20261206.json', '5adb03aaa6a30a65e4be111e8ff039879d3c657e4aa6e0c106f66eea99df472b')
    four_biont = checked_assignment_approval('_biont_verbezen_kokcinel_izopropil_followup_20261206.json', '8f4944500e8e6b36ef1c93de4487077c2bcd1818ac57cc89192e7106a17cc961', revised_rows={'izopropil': {'new': next(x['new_row'] for x in geotrup_izo['changes'] if x['root']=='izopropil')}})
    antifraz_hemion_kulan = checked_assignment_approval('_antifraz_hemion_kulan_followup_20261206.json', '846cdca411acb5a590b804261c955e03316a5489cb136f97364c6ef3b16a06d1', revised_rows=anti_rows)
    sorp_six_wave = checked_assignment_approval('_sorp_and_five_followup_20261206.json', '419f71a485bc38fc442b1fe49f39cc52df58b99637f47ac6d1d0e40dbcf8af17', superseded_keeps=grasses_wave['superseded_keeps']['_sorp_and_five_followup_20261206.json'])
    ksestobi_wave = checked_assignment_approval('_ksestobi_followup_20261206.json', '8c369fd4095522f17a373fbcecf7bec16b4f427d606fb8ec31c6256829660718')
    taksodi_wave = checked_assignment_approval('_taksodi_followup_20261205.json', '5a54b3a2f0bbf3615e3b68c36c6c95b6d7502ef4bf09b8ffb2c37ffcb47e509f')
    smilodont_parlament = checked_assignment_approval('_smilodont_parlament_followup_20261205.json', '7f486486e20b68758c997260fc8d32a3a8df8ee0b80b719f2a4ea74bd8e9c7f8')
    current_approved = checked_assignment_approval('_beetles_orangutans_temperament_followup_20261205.json', 'aca5373572aa8c4673c3866d83b0efaedc24ac14ec49a0157cbf8edbbaa77bb2')
    december_fauna = checked_assignment_approval('_harpal_spatang_tortrik_followup_20261205.json', 'a550e9ee7fd33ebb974d5d349921d3ba77c781096fab957299c9b0e4aea09239')
    three_dec = checked_assignment_approval('_kalosom_cimbopogon_spalir_followup_20261203.json', 'd4e89e4ff1837cb8aaf991657fead67ad4e9456fdc56eb91a06304d08e44b420')
    five_dec = checked_assignment_approval('_veter_and_palms_followup_20261202.json', '3da03d29e9ab40dbd21aeee6f7f8812fa399d7a033537eb03365332ed2b3be92')
    six_dec = checked_assignment_approval('_six_and_anticiklon_followup_20261201.json', 'a0c1e56d7e672f7f1ef2bf229c25412c96c883cc1bbdcd8f0ae041a11ad4d919', revised_rows=anti_rows)
    mushrooms = checked_assignment_approval('_mushroom_assignments_followup_20261201.json', '367375fcb0198809a579333921718eb00861d8a3740038c47394898ef8269538')
    instinkt_eleven = checked_assignment_approval('_instinkt_sfing_and_nine_followup_20261129.json', 'da0fae455b57d99cdbe30546f5cbe3487664779acdb6d6336d4cd286900fea5d')
    # Only the learner spelling uses the separately annotated sfing component.
    # The academic chemical root and both historical segmentations stay intact.
    update, = instinkt_eleven['other_proof_updates']
    record, = (row for row in m['changes'] if row['root'] == 'sfinglipid')
    assert update['root'] == record['root'] and record['proof'] == [update['old']]
    new_proof = dict(update['old'], learner_rendered_head='sfing/lipid/o⟦蛾ˢ/脂ᴸᴾ/o⟧')
    assert update['new'] == new_proof
    record['proof'] = [new_proof]
    eight_rose = checked_assignment_approval('_rose_bat_and_six_followup_20261129.json', '7c7b8c35dbd70f7e601bb0139bc7a2eab31e63730567c7807b53907c54904674')
    three_centimetr = checked_assignment_approval('_centimetr_mikoriz_ding_followup_20261129.json', '8d9f4e1c56d025007246cea3343ef35a5ca161fd07844216d670c13f61645123', revised_rows={'mikoriz':{'new':{'kanji':'菌ᴹ根ᴿᶻ'}}})
    eleven_teleskop = checked_assignment_approval('_teleskop_pumik_and_nine_followup_20261129.json', '5ca723a098bbdb5b7b34fda83f5c88714bee27dbab8a973f757095d375d9f309', revised_rows=five_dec['superseded_rows'])
    four_pecaj_nov29 = checked_assignment_approval('_karcin_ekv_pecaj_elektrod_followup_20261129.json', 'e9ed2c2a4e57e618f19aa16246798d153433327be9ce711a27a26b0827c4a349')
    six_tazet_nov28 = checked_assignment_approval('_tazet_makaon_turbot_uter_pirus_eklezi_followup_20261128.json', '088ac695d1d2f7040fc8876b8bf3c3d2badff33441c71d71a005db62a212ee2d')
    five_late_nov28 = checked_assignment_approval('_gosipi_kupres_desmod_stakis_legend_followup_20261128.json', '689e02db721b63ad70ebf13c9b4068db0f0bc1bed5eff2831e93260cc86b1bdc')
    malus_nov28 = checked_assignment_approval('_malus_kolibr_unau_mebl_followup_20261128.json', '9b1983d2e8602951898e19f6ab4a2106d65dddafd01e0e3b262cb0a785fa6ae7')
    kastane_nov28 = checked_assignment_approval('_kastane_hipermetrop_kalson_streptopeli_followup_20261128.json', '3015c73ac707f2b1af003a0c99e8a0bc1bcc649fe02c7f3252cf4f60f94f9ca6')
    bibliotek_nov28 = checked_assignment_approval('_bibliotek_followup_20261128.json', '583e56d3cfbfff6bd0f3ca6e5094dec18088ca602ce41a7f6e448a8ebb614fba')
    three_late_nov28 = checked_assignment_approval('_aplaud_satelit_licen_followup_20261128.json', 'fd59d95046a40f8d74365d357ba9b8104ba4ed4e37046cccefd42b6b47c6e9c7')
    four_nov28 = checked_assignment_approval('_dafodil_pumili_labrusk_kontralt_followup_20261128.json', 'cb1cac78cc52fc0cea01387f58c5d9eec100cdf519a2bdbb506c8915120ca797')
    five_reviewed_roots = checked_assignment_approval('_robur_auriculari_futbal_negund_citron_followup_20261127.json', 'f7c3a4710cf0d91c066857e0801bf8be6f373a66e4486c3a634a307d48ae9a83')
    three_biological_roots = checked_assignment_approval('_strob_miceli_bradip_followup_20261125.json', '8eb03fe7513f99502bd99cf437033df0c2b072c628f835b3d56ee969f982f576')
    polar_root = checked_assignment_approval('_antarkt_followup_20261125.json', '86983dd21b659a9070b98ed3d6c99dc27391bf076922796b556b0f9542cc8df9')
    five_shared_words = checked_assignment_approval('_kari_karton_kanin_tanka_tenis_followup_20261124.json', 'a22ea21c873e321d3ebd0bb5af790098e869f0a97674abaa375e739af876ae9e')
    five_terms = checked_assignment_approval('_banjan_koriz_knot_farmaci_eksterm_followup_20261124.json', '55b9756547b24be16b1e86f0c6c512da7a28fa5948a0bbfdad74f5d3e9eff21e')
    pharmacy = checked_assignment_approval('_apotek_followup_20261124.json', '97314a4270ea7a6702f7448c77acd74b0b8d0eeb406c5fc58a260cff891bdf92')
    reindeer = checked_assignment_approval('_universitat_boac_karibu_followup_20261123.json', '992902f5e768dcbc6ad47fd287d44e2df0dbcc44643d93e39c6dd27305f8ca8c', superseded_keeps=eleven_teleskop['superseded_keeps']['_universitat_boac_karibu_followup_20261123.json'])
    marine = checked_assignment_approval('_impertinent_supermarkt_marine_followup_20261123.json', '714b9f79dbcb70bbf42f8d78cd86a8479ea26beb3033229a9c1b34133dc10b5f')
    pollen_20261123 = checked_assignment_approval('_polen_otari_pakiderm_followup_20261123.json', '11965949afb8fa999f1ee7a05a35a84daf56c5d45bb9eebdf87edd22aac72650', revised_rows=revisions)
    two_20261123 = checked_assignment_approval('_unci_fenikopter_followup_20261123.json', 'c24583bcd9756b548d42ae49693e33c4d09139ef75c40fcd63246003c86c4a83')
    six_20261121 = checked_assignment_approval('_six_assignments_followup_20261121.json', 'bfdb212de9c02961c83c57c8bee7bf91fa90501f3d4f4bbb2416c92c90ea97c4', superseded_keeps={'hektar': revisions['hektar']['old']['disp']})
    current_assignments = checked_assignment_approval('_hektar_dig_followup_20261120.json', 'b6aaf7f66b9806b490b42fe599e6302e581ab6b1a84374fadabb8b0b755a0d8c')
    duk_followup = checked_assignment_approval('_duk_followup_20261120.json', '63f6b43aaf5669a4371fd44e3de420ee9b52b714e919c45628e9cbf2b7e58f5c')
    halofit_deodar_followup = checked_assignment_approval('_halofit_deodar_followup_20261120.json', 'd21f9b907aa9691fd431e161aaec39a68e707ff9d97ebc48979c187c74405bbf', duk_followup['superseded_keeps']['_halofit_deodar_followup_20261120.json'])
    approved_explicit_occurrence_senses_20261111()
    pollen_records = {v['old']['root']: v for v in pollen_20261123['mirror_updates']}
    assert set(pollen_records) == {'polenolog', 'polenologi', 'polenoz'}
    for index, record in enumerate(m['changes']):
        if record['root'] in pollen_records:
            update = pollen_records[record['root']]
            assert record == update['old'], 'Unexpected previous pollen proof'
            m['changes'][index] = update['new']
    uterit_update, = six_tazet_nov28['mirror_updates']
    uterit_index, = [i for i, record in enumerate(m['changes']) if record['root'] == 'uterit']
    assert m['changes'][uterit_index] == uterit_update['old'], 'Historical uterit proof drift'
    m['changes'][uterit_index] = uterit_update['new']
    # Apply the latest decision after validating the immutable historical ledgers.
    # Only complete display tokens belonging to the affected head segments may move.
    for record in m['changes']:
        if record['root'] in revisions:
            update = revisions[record['root']]
            assert record['new_disp'] == update['old']['disp'], 'Historical mirror drift'
            new = update['new']
            record.update(new_k=new['kanji'], new_disp=new['disp'], new_id=new['id'])
        for proof in record['proof']:
            for field in ('learner_rendered_head', 'academic_rendered_head'):
                head, tokens = proof[field].split('⟦', 1)
                segments = re.split(r'([/ -])', head)
                displays = re.split(r'([/ -])', tokens[:-1])
                if set(segments).intersection(revisions):
                    assert len(segments) == len(displays)
                    for i, segment in enumerate(segments):
                        update = revisions.get(segment)
                        if update and displays[i] == update['old']['disp']:
                            displays[i] = update['new']['disp']
                    proof[field] = head + '⟦' + ''.join(displays) + '⟧'
    # The meteorological-satellite proof has different approved segmentations in the two dictionaries.
    update = three_late_nov28['proof_update']
    matched, = [proof for record in m['changes'] if record['root'] == update['root']
                for proof in record['proof'] if proof['line'] == update['old']['line']]
    assert matched == update['old'], 'Historical meteorological satellite proof drift'
    matched.update(update['new'])
    for approval in (pollen_20261123, current_assignments):
        for change in approval['changes']:
            root = change['root']
            if root in revisions:
                update = revisions[root]
                assert change['new_row'] == update['old'], 'Superseded row drift: ' + root
                new = update['new']
                change.update(new_k=new['kanji'], new_disp=new['disp'], new_id=new['id'], new_row=new)
                approval['expected_priority_rows'][root]['k'] = new['kanji']
    # Compare each approval with its historical mirror before updating the per-edition proofs.
    for approval in (six_dec, antifraz_hemion_kulan, four_biont):
        mirror = approval['mirror_proof_update']
        change, = (row for row in approval['changes'] if row['root'] == mirror['root'])
        record, = (row for row in m['changes'] if row['root'] == mirror['root'])
        assert record['new_disp'] == change['old_disp'] and record['proof'] == mirror['old']
        record.update(new_k=change['new_k'], new_disp=change['new_disp'], new_id=change['new_id'], proof=mirror['new'])
    for update in vukeri_paleont['mirror_proof_updates']:
        change, = (entry for entry in vukeri_paleont['changes'] if entry['root'] == update['root'])
        record, = (entry for entry in m['changes'] if entry['root'] == update['root'])
        assert record['new_disp'] == change['old_disp'] and record['proof'] == update['old']
        record.update(new_k=change['new_k'], new_disp=change['new_disp'], new_id=change['new_id'], proof=update['new'])
    for update in tang_anti['mirror_proof_updates']:
        change, = (entry for entry in tang_anti['changes'] if entry['root'] == update['root'])
        record, = (entry for entry in m['changes'] if entry['root'] == update['root'])
        assert record['new_disp'] == change['old_disp'] and record['proof'] == update['old']
        record.update(new_k=change['new_k'], new_disp=change['new_disp'], new_id=change['new_id'], proof=update['new'])
    for update in kredit_trilobit['mirror_proof_updates']:
        change, = (entry for entry in kredit_trilobit['changes'] if entry['root'] == update['root'])
        record, = (entry for entry in m['changes'] if entry['root'] == update['root'])
        assert record['new_disp'] == change['old_disp'] and record['proof'] == update['old']
        record.update(new_k=change['new_k'], new_disp=change['new_disp'], new_id=change['new_id'], proof=update['new'])
    for update in mega_tele['mirror_proof_updates']:
        change, = (entry for entry in mega_tele['changes'] if entry['root'] == update['root'])
        record, = (entry for entry in m['changes'] if entry['root'] == update['root'])
        assert record['new_disp'] == change['old_disp'] and record['proof'] == update['old']
        record.update(new_k=change['new_k'], new_disp=change['new_disp'], new_id=change['new_id'], proof=update['new'])
    # The same historical example includes a thermometer. Keep the thermocouple and its contexts intact.
    evidence, = term_wave['mirror_proof_updates']
    record, = (entry for entry in m['changes'] if entry['root'] == 'termopar')
    assert evidence['root'] == 'termopar' and record['new_disp'] == '热ᵀ偶' and record['proof'] == evidence['old']
    old_thermo, = (item for item in evidence['old'] if item['line'] == 40419)
    assert old_thermo['academic_rendered_head'].endswith(' 计ᵀ/o⟧')
    updated_thermo = dict(old_thermo, academic_rendered_head=old_thermo['academic_rendered_head'].replace(' 计ᵀ/o⟧', ' 热ᵀ计ᴹ/o⟧'))
    assert evidence['new'] == [updated_thermo if p['line'] == 40419 else p for p in evidence['old']]
    record['proof'] = evidence['new']
    # The later decision returns isopropyl to its own previous, never reassigned display.
    earlier, = (r for r in four_biont['changes'] if r['root']=='izopropil')
    restored, = (r for r in geotrup_izo['changes'] if r['root']=='izopropil')
    assert earlier['new_row'] == restored['old_row'] and earlier['old_row'] == restored['new_row']
    four_biont['changes'].remove(earlier)
    replaced_lines = set(geotrup_izo['supersedes']['scoped_dictionary_lines'])
    assert replaced_lines == {57762,60565}
    four_biont['edition_proofs'] = [p for p in four_biont['edition_proofs'] if p['line'] not in replaced_lines]
    # Verify the historical ownership before using the same root's old display again.
    for root, update in five_dec['superseded_rows'].items():
        historical, = (item for item in eleven_teleskop['changes'] if item['root'] == root)
        current, = (item for item in five_dec['changes'] if item['root'] == root)
        assert historical['new_row'] == current['old_row'], 'Superseded assignment mismatch: ' + root
        assert historical['old_row'] == current['new_row'] == update['new'], 'Restored assignment mismatch: ' + root
        assert five_dec['restored_identifiers'][root] == {'k': current['new_k'], 'id': current['new_id']}
        eleven_teleskop['changes'].remove(historical)
    # Replay just four approved Stone Age decisions on top of the untouched 2026-10-17 record.
    for age in ('epipaleolitik','mezolitik','neolitik','paleolitik'):
        old, = (item for item in m['changes'] if item['root'] == age)
        new, = (item for item in grouse_wave['changes'] if item['root'] == age)
        assert old['new_k'] == new['old_k'] == new['old_disp'] == old['new_disp']
        assert new['new_k'] == new['new_disp'] == old['new_k'].removesuffix('学ᴵ') + '纪'
        assert old['new_k'].endswith('石ᴸᵀ学ᴵ') and old['new_id'] == new['new_id'] == ''
        old.update(new_k=new['new_k'], new_disp=new['new_disp'])
        sample, = old['proof']
        for col in ('learner_rendered_head', 'academic_rendered_head'):
            assert sample[col].endswith('学ᴵ/o⟧')
            sample[col] = sample[col].removesuffix('学ᴵ/o⟧') + '纪/o⟧'
        assert sample in grouse_wave['edition_proofs']
    # Cross-check the original assigned forms and both editions before applying
    # the 2026-12-16 measurement decision. The historical ledgers stay immutable.
    revised = {item['root']: item for item in meter_wave['changes']}
    assert len(revised) == 46 and revised['metri']['new_disp'] == '计ᴹᵀ'
    assert meter_wave['reserved_component_identifiers'] == {'计': ['m'], '测': ['me']}
    former = {p['line']: p for p in meter_wave['prior_edition_proofs']}
    later = {p['line']: p for p in meter_wave['edition_proofs']}
    assert former.keys() == later.keys() and len(later) == 80
    def update_meter_proof(proof):
        ln = proof['line']
        if ln in former:
            assert proof == former[ln], f'Older measurement proof drift: {ln}'
            proof.update(later[ln])
    updated = set()
    for item in m['changes']:
        if item['root'] not in revised:
            continue
        change = revised[item['root']]
        assert item['new_k'] == change['old_k'] and item['new_disp'] == change['old_disp']
        assert item['new_id'] == change['new_id']
        item.update(new_k=change['new_k'], new_disp=change['new_disp'])
        updated.add(item['root'])
        for sample in item['proof']:
            update_meter_proof(sample)
    assert updated == revised.keys() - {'metri','trigonometri'}
    override, = (r for r in m['base_override_changes'] if r['root'] == 'geometri')
    assert override['new_groupkey'] == revised['geometri']['old_k']
    override['new_groupkey'] = revised['geometri']['new_k']
    prior, = (r for r in grouse_wave['changes'] if r['root'] == 'trigonometri')
    assert prior['new_row'] == revised['trigonometri']['old_row']
    grouse_wave['changes'].remove(prior)
    for sample in grouse_wave['edition_proofs']:
        update_meter_proof(sample)
    # Preserve the published 10/17 approval and overlay the December change.
    overlaid = {'pteraspidmorf', 'ikonografi', 'ikonologi', 'ikonoskop', 'ikonostaz'}
    for root in overlaid:
        entry, = (item for item in m['changes'] if item['root'] == root)
        change, = (item for item in ephedra_wave['changes'] if item['root'] == root)
        assert entry['new_disp'] == change['old_disp'] and entry['new_k'] == change['old_k']
        lines = {p['line'] for p in entry['proof']}
        assert entry['proof'] == [p for p in ephedra_wave['prior_edition_proofs'] if p['line'] in lines]
        entry.update(new_k=change['new_k'], new_disp=change['new_disp'],
                     proof=[p for p in ephedra_wave['edition_proofs'] if p['line'] in lines])
    sense, = (r for r in rows('_context_identifier_sidecar.tsv') if r['sense_key']=='efedrin.alkaloid')
    assert (sense['segment'],sense['disp'],sense['rule_id']) == ('in','碱ᴵ','ephedrine_restore')
    assert any(r['overrideDisp']=='翼ᴬ' and 'al/o' in r['disc'].split(',') for r in rows('_homonym_disp.tsv') if r['segment']=='al')
    # Preserve the published 10/17 approval and overlay the December change.
    overlaid = {'antistrof'}
    for root in overlaid:
        entry, = (item for item in m['changes'] if item['root'] == root)
        change, = (item for item in opposite_wave['changes'] if item['root'] == root)
        assert entry['new_disp'] == change['old_disp'] and entry['new_k'] == change['old_k']
        lines = {p['line'] for p in entry['proof']}
        assert entry['proof'] == [p for p in opposite_wave['prior_edition_proofs'] if p['line'] in lines]
        entry.update(new_k=change['new_k'], new_disp=change['new_disp'],
                     proof=[p for p in opposite_wave['edition_proofs'] if p['line'] in lines])
    assert opposite_wave['reserved_component_identifiers'] == {'抗':['an']}
    # Keep the original approvals intact and check each line before updating it.
    for root in ('anticiklon', 'antipati', 'cefalaspidomorf'):
        entry, = (item for item in m['changes'] if item['root'] == root)
        change, = (item for item in anti_bio_wave['changes'] if item['root'] == root)
        assert entry['new_disp'] == change['old_disp'] and entry['new_k'] == change['old_k']
        lines = {p['line'] for p in entry['proof']}
        assert entry['proof'] == [p for p in anti_bio_wave['prior_edition_proofs'] if p['line'] in lines]
        entry.update(new_k=change['new_k'], new_disp=change['new_disp'],
                     proof=[p for p in anti_bio_wave['edition_proofs'] if p['line'] in lines])
    cyclone, = (row for row in six_dec['changes'] if row['root'] == 'anticiklon')
    replacement, = (row for row in anti_bio_wave['changes'] if row['root'] == 'anticiklon')
    assert cyclone['new_row'] == replacement['old_row']
    six_dec['changes'].remove(cyclone)
    # Keep the original approvals intact and check each line before updating it.
    for root in ('antifon',):
        entry, = (item for item in m['changes'] if item['root'] == root)
        change, = (item for item in logi_wave['changes'] if item['root'] == root)
        assert entry['new_disp'] == change['old_disp'] and entry['new_k'] == change['old_k']
        lines = {p['line'] for p in entry['proof']}
        assert entry['proof'] == [p for p in logi_wave['prior_edition_proofs'] if p['line'] in lines]
        entry.update(new_k=change['new_k'], new_disp=change['new_disp'],
                     proof=[p for p in logi_wave['edition_proofs'] if p['line'] in lines])
    # The academic elektron/a mikroskop/o example belongs to the earlier
    # mikroskop approval. Only its first component changed in this edition.
    scope, = (row for row in m['changes'] if row['root'] == 'mikroskop')
    before, = (p for p in eleven_wave['prior_edition_proofs'] if p['line'] == 8940)
    after, = (p for p in eleven_wave['edition_proofs'] if p['line'] == 8940)
    assert before in scope['proof'] and before['academic_rendered_head'] == 'elektron/a mikroskop/o⟦电子/a 微镜ˢᴷ/o⟧'
    assert after == dict(before, academic_rendered_head='elektron/a mikroskop/o⟦电子ᴼ/a 微镜ˢᴷ/o⟧')
    scope['proof'][scope['proof'].index(before)] = after
    # Deltoid retained oid in October. Keep the original approval immutable
    # and verify its old values before applying the narrower delta reading.
    delta, = (r for r in m['changes'] if r['root'] == 'deltoid')
    later, = (r for r in wings_wave['changes'] if r['root'] == 'deltoid')
    assert delta['new_k'] == later['old_k'] and delta['new_disp'] == later['old_disp']
    assert delta['proof'] == [p for p in wings_wave['prior_edition_proofs'] if p['line'] == 6269]
    matched, = (p for p in wings_wave['edition_proofs'] if p['line'] == 6269)
    assert matched['learner_rendered_head'] == 'delt/oid/o⟦三角/似ᴼ/o⟧'
    delta.update(new_k=later['new_k'], new_disp=later['new_disp'], proof=[matched])
    # Keep the historical hydric identifier ledger intact. Its two entries
    # still carry the earlier water readings before applying the wing sense.
    for aircraft, ln in (('hidroplan', 14336), ('hidroaeroplan', 14316)):
        entry, = (r for r in m['changes'] if r['root'] == aircraft)
        current, = (r for r in aviation_wave['changes'] if r['root'] == aircraft)
        assert entry['new_k'] == current['old_k'] and entry['new_disp'] == current['old_disp']
        previous, = (p for p in aviation_wave['prior_edition_proofs'] if p['line'] == ln)
        assert entry['proof'] == [previous]
        updated, = (p for p in aviation_wave['edition_proofs'] if p['line'] == ln)
        for field in ('learner_rendered_head', 'academic_rendered_head'):
            assert previous[field].replace('划','翼') == updated[field]
        entry.update(new_k=current['new_k'], new_disp=current['new_disp'], proof=[updated])
    # Check the historical chain before updating the current view in memory.
    final_anti = {row['root']:row for row in anti_alignment['changes']}
    assert len(final_anti) == 18 and all(row['new_disp'].startswith('反ᴬᴺ') for row in final_anti.values())
    assert anti_alignment['reserved_component_identifiers'] == {'反':['a']}
    prior_anti = {row['line']:row for row in anti_alignment['prior_edition_proofs']}
    new_anti = {row['line']:row for row in anti_alignment['edition_proofs']}
    assert len(new_anti) == 54 and new_anti.keys() == prior_anti.keys()
    def latest_proof(previous):
        line = previous['line']
        if line not in prior_anti:
            return previous
        assert previous == prior_anti[line], 'Earlier anti proof drift: '+str(line)
        return new_anti[line]
    for entry in m['changes']:
        if entry['root'] in final_anti:
            update = final_anti[entry['root']]
            assert entry['new_disp'] == update['old_disp'] and entry['new_k'] == update['old_k']
            entry.update(new_k=update['new_k'],new_disp=update['new_disp'],new_id=update['new_id'])
        entry['proof'] = [latest_proof(v) for v in entry['proof']]
    for earlier in (opposite_wave,tang_anti,logi_wave,anti_bio_wave,antifraz_hemion_kulan,mega_tele):
        for row in earlier['changes']:
            if row['root'] in final_anti:
                now = final_anti[row['root']]
                assert row['new_row'] == now['old_row'], row['root']
                for key in ('new_k','new_disp','new_id','new_row'):
                    row[key] = now[key]
        if 'edition_proofs' in earlier:
            earlier['edition_proofs'] = [latest_proof(v) for v in earlier['edition_proofs']]
    particle_wave = checked_assignment_approval('_particles_poaceae_followup_20261219.json', '72e44e7732dfb06dca6c4221e6bb7c971319ff31134faf31e1f3dc5bdd2cb687')
    particles = {r['root']:r for r in particle_wave['changes']}
    assert len(particles)==27 and sum(r['new_k']=='禾' for r in particles.values())==21
    assert particle_wave['versioned_readings']['习语o']=={'fixed':'kutimlingvo','current':'idiotismo'}
    old_heads = {r['line']:r for r in particle_wave['prior_edition_proofs']}
    new_heads = {r['line']:r for r in particle_wave['edition_proofs']}
    assert len(new_heads)==32 and old_heads.keys()==new_heads.keys()
    def current_head(row):
        if row['line'] not in old_heads:
            return row
        assert row == old_heads[row['line']], row
        return new_heads[row['line']]
    for item in m['changes']:
        if item['root'] in particles:
            change=particles[item['root']]
            assert (item['new_k'],item['new_disp'])==(change['old_k'],change['old_disp']), item
            item.update(new_k=change['new_k'],new_disp=change['new_disp'],new_id=change['new_id'])
        item['proof'] = [current_head(v) for v in item['proof']]
    for previous in (anti_alignment,tang_anti):
        previous['edition_proofs']=[current_head(v) for v in previous['edition_proofs']]
    nine_wave = checked_assignment_approval('_anaerobi_manometr_and_seven_followup_20261219.json', '36c3f85c8151a6214d8fc20c887ef9a5a06987eace0ec32c3f720e83fb7361d5')
    nine = {r['root']:r for r in nine_wave['changes']}
    assert len(nine)==9
    assert nine_wave['versioned_readings']=={'鼓肠o':{'fixed':'tamburkolbaso','current':'meteorismo'},'刮勺o':{'fixed':'skrapkulero','current':'kureto'}}
    old_heads = {r['line']:r for r in nine_wave['prior_edition_proofs']}
    new_heads = {r['line']:r for r in nine_wave['edition_proofs']}
    assert len(new_heads)==12 and old_heads.keys()==new_heads.keys()
    assert all(e["old_disp"]!=e["new_disp"] for e in nine.values())
    bonvol_wave = checked_assignment_approval('_bonvol_five_followup_20261219.json', 'cc3bf4b9afd5d924ecab3ee1a9dbdb47216ce55f4c0bf0b45ec5e5254c6224c6')
    five = {r['root']:r for r in bonvol_wave['changes']}
    assert set(five) == {'bonvol', 'kakofoni', 'cirku', 'cirkaet', 's^tern'}
    assert all(e["old_disp"]!=e["new_disp"] for e in five.values())
    prior = {r['line']:r for r in bonvol_wave['prior_edition_proofs']}
    updated = {r['line']:r for r in bonvol_wave['edition_proofs']}
    assert prior.keys()==updated.keys()=={44964,46363,46366,49814,49815,55800}
    assert prior[44964]==new_heads[44964]
    assert updated[44964]['learner_rendered_head']=='a/n/aer/o/bi/a⟦无ᴬ气生ᴮᴵ/a⟧'
    assert updated[44964]['academic_rendered_head']==prior[44964]['academic_rendered_head']
    # After checking the prior approval, use the new reading of this one learner entry.
    previous_nine_examples=[row for row in nine_wave['edition_proofs'] if row['line']!=44964]
    chem_wave = checked_assignment_approval('_chemistry_ten_followup_20261219.json', 'fc3c85e734c044a560d8cde5a6641e2eedd587e784daf7ad033595f03777c2d4')
    assert {e['root']:e['new_disp'] for e in chem_wave['changes']} == {'angiom':'脉ᴬᴺ瘤','granulom':'粒ᴳᴺ瘤','ikneu^mon':'蜂ᴵ'}
    assert chem_wave['chemical_context']=={'met':'甲ᴹᴱ','et':'乙ᴱᵀ','prop':'丙ᴾᴿ','heks':'己ᴴ'}
    prior = {r['line']:r for r in chem_wave['prior_edition_proofs']}
    updated = {r['line']:r for r in chem_wave['edition_proofs']}
    assert prior.keys()==updated.keys()
    assert sum(prior[i]['learner_rendered_head']!=updated[i]['learner_rendered_head'] for i in prior)==50
    assert sum(prior[i]['academic_rendered_head']!=updated[i]['academic_rendered_head'] for i in prior)==9
    # Both izopropyl examples retain their earlier 等 reading. Only 丙 gains a marker.
    earlier_izo = {p['line']:p for p in geotrup_izo['edition_proofs'] if p['line'] in prior}
    assert set(earlier_izo)=={57762,60565}
    for ln,p in earlier_izo.items():
        assert p == prior[ln] and p['academic_rendered_head']==updated[ln]['academic_rendered_head']
        assert p['learner_rendered_head'].replace('/丙/','/丙ᴾᴿ/') == updated[ln]['learner_rendered_head']
    geotrup_izo['edition_proofs'] = [p for p in geotrup_izo['edition_proofs'] if p['line'] not in earlier_izo]
    # Only advance proofs that agree with this update's pre-change ledger.
    for item in m['changes']:
        for i, previous in enumerate(item['proof']):
            ln = previous['line']
            if ln in prior:
                assert previous == prior[ln], (item['root'],ln)
                item['proof'][i] = updated[ln]
    ortho_wave = checked_assignment_approval('_ortografi_and_six_followup_20261220.json', 'a43527b5913d38ecd07d4231e4749cea020f75713efd6e18ca6327bf10ff7405')
    assert {e['root']:e['new_disp'] for e in ortho_wave['changes']} == {
        'ceratoni':'角豆ᶜ','mangifer':'芒果ᴹᶠ','kreks':'秧鸡ᴷ','porfiri':'秧鸡ᴾ',
        'focen':'海豚ᶠ','ortografi':'直ᴼ志ᴳ','parget':'拼'}
    assert ortho_wave['versioned_readings']['拼o']=={'current':'pargeto','fixed':'ortografio'}
    assert ortho_wave['reserved_component_identifiers']=={'拼':['p']}
    ortho_prior = {r['line']:r for r in ortho_wave['prior_edition_proofs']}
    ortho_new = {r['line']:r for r in ortho_wave['edition_proofs']}
    assert ortho_prior.keys()==ortho_new.keys()
    for column, count in (('learner_rendered_head',8), ('academic_rendered_head',10)):
        assert sum(ortho_prior[i][column]!=ortho_new[i][column] for i in ortho_prior)==count
        for ln in ortho_prior:
            assert ortho_prior[ln][column].split('⟦',1)[0] == ortho_new[ln][column].split('⟦',1)[0]
    antlion_wave = checked_assignment_approval('_antlion_four_20261220.json', '86b95a8e6d11cbfc25967c1639b12584e51cde8218d22bd54931705fe66ce451')
    assert {e['root']:e['new_disp'] for e in antlion_wave['changes']} == {
        'goliat':'甲ᴳᴸ','partenocis':'葡ᴾ','mirmeleon':'蚁狮','litops':'生石花'}
    assert antlion_wave['explicit_keep']=={'bucer':'鸟ᴮᶜ','bukorak':'鸟ᴮᴷ','agapant':'花ᴬᴳ'}
    assert antlion_wave['versioned_readings']['蚁狮o']=={'current':'mirmeleono','fixed':'formikleono'}
    antlion_prior = {r['line']:r for r in antlion_wave['prior_edition_proofs']}
    antlion_new = {r['line']:r for r in antlion_wave['edition_proofs']}
    assert antlion_prior.keys()==antlion_new.keys() and len(antlion_new)==4
    for column in ('learner_rendered_head','academic_rendered_head'):
        assert all(antlion_prior[i][column]!=antlion_new[i][column] for i in antlion_prior)
        for ln in antlion_prior:
            assert antlion_prior[ln][column].split('⟦',1)[0] == antlion_new[ln][column].split('⟦',1)[0]
    rhino_wave = checked_assignment_approval('_rhino_six_20261220.json', 'a0dcecd0088503ca27e7c76610bef10f50bf77c9d6d53d407ac362a13c896a0e')
    assert {e['root']:e['new_disp'] for e in rhino_wave['changes']} == {
        'nucifrag':'鸦ᴺ','perisore':'鸦ᴾ','pirokorak':'鸦ᴾᴷ','krakt':'鸦ᴷᴷ','kameciparis':'柏ᴷᴹ','gastronomi':'胃ᴳ学ᴺ'}
    assert rhino_wave['explicit_keep']=={'rinocer':'犀','gastronom':'胃ᴳ学ᴺᴼ','trilobit':'三叶ᴸ虫'}
    rhino_prior = {r['line']:r for r in rhino_wave['prior_edition_proofs']}
    rhino_new = {r['line']:r for r in rhino_wave['edition_proofs']}
    assert rhino_prior.keys()==rhino_new.keys() and len(rhino_new)==9
    for column in ('learner_rendered_head','academic_rendered_head'):
        assert sum(rhino_prior[i][column]!=rhino_new[i][column] for i in rhino_prior)==7
        for ln in rhino_prior:
            assert rhino_prior[ln][column].split('⟦',1)[0] == rhino_new[ln][column].split('⟦',1)[0]
    kokolit_wave = checked_assignment_approval('_kokolit_four_20261220.json', '577e0d8b894de06a8ed7cf23082ddb46c5a60a4d335d08ee73764852a1bed2d4')
    assert {e['root']:e['new_disp'] for e in kokolit_wave['changes']} == {
        'kokolit':'粒石ᴸᵀ','anakardi':'腰果ᴬᴺ','bau^hini':'豆ᴮ','der':'豆ᴰᴿ'}
    before_four = {r['line']:r for r in kokolit_wave['prior_edition_proofs']}
    after_four = {r['line']:r for r in kokolit_wave['edition_proofs']}
    assert before_four.keys()==after_four.keys() and len(after_four)==10
    for column in ('learner_rendered_head','academic_rendered_head'):
        for line in before_four:
            prior = before_four[line][column]
            current = after_four[line][column]
            assert prior != current and prior.split('⟦',1)[0] == current.split('⟦',1)[0]
    trap_wave = checked_assignment_approval('_trap_two_20261220.json', '145adb3f97187f31978c5ee1737dee92e69f9824d4d8fd0dd9fe31ec8e8fed52')
    assert {e['root']:e['new_disp'] for e in trap_wave['changes']} == {
        'trap':'菱ᵀ','bas^o':'蕉ᴮˢ̂'}
    before_two = {r['line']:r for r in trap_wave['prior_edition_proofs']}
    after_two = {r['line']:r for r in trap_wave['edition_proofs']}
    assert before_two.keys()==after_two.keys() and len(after_two)==2
    for column in ('learner_rendered_head','academic_rendered_head'):
        for line in before_two:
            prior = before_two[line][column]
            current = after_two[line][column]
            assert prior != current and prior.split('⟦',1)[0] == current.split('⟦',1)[0]
    resin_wave = checked_assignment_approval('_resin_iz_20261220.json', 'ed2a856d487499a781c15cc3e10d5dad5376f6b29900177f150f15035e97af2f')
    assert {e['root']:e['new_disp'] for e in resin_wave['changes']} == {
        'kopaiv':'脂ᴷⱽ','spam':'废ˢ'}
    assert resin_wave['reverse_compatibility'] == {'木ᴷᴾ':'kopaiv', '垃圾':'spam'}
    before_resin = {r['line']:r for r in resin_wave['prior_edition_proofs']}
    after_resin = {r['line']:r for r in resin_wave['edition_proofs']}
    assert before_resin.keys()==after_resin.keys() and len(after_resin)==5
    for column in ('learner_rendered_head','academic_rendered_head'):
        for line in before_resin:
            prior = before_resin[line][column]
            current = after_resin[line][column]
            assert prior != current and prior.split('⟦',1)[0] == current.split('⟦',1)[0]
    lens17 = checked_assignment_approval('_lens17_20261228.json', 'c3801d13b4353decff08bd7fed4d82d81f07b113d85db6a85edf3be316746635')
    assert {e['root']:e['new_disp'] for e in lens17['changes']} == {'radiofoni': '射ᴿ声ᶠᴼi', 'stereofoni': '立体声ᶠᴼi', 'endoskopi': '内ᴱᴰ镜ˢᴷi', 'mikroskopi': '微镜ˢᴷi', 'bronkoskopi': '支ᴮ镜ˢᴷi', 'ezofagoskopi': '食管镜ˢᴷi', 'faringoskopi': '咽镜ˢᴷi', 'gastroskopi': '胃ᴳ镜ˢᴷi', 'oftalmoskopi': '目ᴼᶠ镜ˢᴷi', 'otoskopi': '耳ᴼᵀ镜ˢᴷi', 'rektumoskopi': '直肠镜ˢᴷi', 'spektroskopi': '谱镜ˢᴷi', 'stereoskopi': '立体镜ˢᴷi', 'stomatoskopi': '口ˢ镜ˢᴷi', 'stroboskopi': '闪ˢ镜ˢᴷi', 'hiperestezi': '超感ᴱi', 'ekvizet': '马ᴱ尾'}
    assert lens17['reverse_compatibility'] == {'射ᴿ声ᶠᴼᴿᴵ': 'radiofoni', '立体声ᶠᴼˢᴵ': 'stereofoni', '内ᴱᴰ镜ˢᴷᴱᴵ': 'endoskopi', '微镜ˢᴷᴹᴵ': 'mikroskopi', '支ᴮ镜ˢᴷᴮᴵ': 'bronkoskopi', '食管镜ˢᴷᴱᴵ': 'ezofagoskopi', '咽镜ˢᴷᶠᴵ': 'faringoskopi', '胃ᴳ镜ˢᴷᴳᴵ': 'gastroskopi', '目ᴼᶠ镜ˢᴷᴼᴵ': 'oftalmoskopi', '耳ᴼᵀ镜ˢᴷᴼᴵ': 'otoskopi', '直肠镜ˢᴷᴿᴵ': 'rektumoskopi', '谱镜ˢᴷˢᴵ': 'spektroskopi', '立体镜ˢᴷˢᴵ': 'stereoskopi', '口ˢ镜ˢᴷˢᴵ': 'stomatoskopi', '闪ˢ镜ˢᴷˢᴵ': 'stroboskopi', '超感ᴱᴴᴵ': 'hiperestezi', '问荆': 'ekvizet'}
    assert [p['line'] for p in lens17['edition_proofs']] == [8662, 12679, 24206, 31134, 32928, 33597, 37563, 37564, 37929, 37930, 37935, 46080, 47096, 47244, 47531, 47623, 49013, 52038, 52653, 52891, 55481, 55531]
    assert lens17['explicit_keep'] == {'ekv': '马ᴱ', 'estez': '感ᴱ'}
    short16 = checked_assignment_approval('_short16_20261228.json', '7b45bae9c334c1a3802e9918bf6837c72025dd2c58c945d0d9f22bcf2677f603')
    assert {e['root']:e['new_disp'] for e in short16['changes']} == {'anastigmat': '无ᴬ散光', 'mikoriz': '菌ᴹ根ᴿᶻ', 'psikiatr': '心ᴾˢ医', 'psikiatri': '心ᴾˢ医i', 'teozof': '神ᵀ智', 'dakriocist': '泪囊ᶜ', 'dakriocistit': '泪囊ᶜ炎ᵀ', 'telefoni': '远声ᶠᴼi', 'dodekafoni': '十二声ᶠᴼi', 'bibliofili': '经爱ᶠi', 'organizaci': '器ᴼ化', 'dikro': '二ᴰᴵ色', 'polikro': '多ᴾ色', 'iktiosau^r': '鱼ᴵᴷ龙', 'ih^tiosau^r': '鱼ᴵᴴ̂龙', 'dekalog': '十ᴰᴬ戒'}
    assert short16['reverse_compatibility'] == {'无散光': 'anastigmat', '菌根': 'mikoriz', '心医': 'psikiatr', '心医ᴾᴵ': 'psikiatri', '神智': 'teozof', '泪囊': 'dakriocist', '泪囊炎ᵀ': 'dakriocistit', '远声': 'telefoni', '十二声': 'dodekafoni', '经爱': 'bibliofili', '器化': 'organizaci', '二色': 'dikro', '多色ᴾᴼ': 'polikro', '鱼龙': 'iktiosau^r', '鱼龙ᴵᴴ̂': 'ih^tiosau^r', '十ᴰᴬ戒ᴸ': 'dekalog'}
    assert [p['line'] for p in short16['edition_proofs']] == [1688, 1689, 6101, 14922, 14938, 32576, 32577, 32578, 40309, 46507, 46508, 46745, 46746, 46747, 49313, 52037, 52806, 53658, 53997, 56076]
    assert short16['explicit_keep'] == {'pleokro': '多色', 'nekrolog': '死ᴺ志ᴸ', 'trilobit': '三叶ᴸ虫'}
    inherit9 = checked_assignment_approval('_inherit9_20261228.json', '7ddcad1635a516a3d81eda19580b94a3873d3defd3b6799acbf074b3e8a4750a')
    assert {e['root']:e['new_disp'] for e in inherit9['changes']} == {'magneton': '磁子ᴼ', 'uratemi': '尿酸盐血ᴱ', 'fibrinogen': '纤蛋白生ᴳ', 'taoism': '道ᵀ主义', 'taoist': '道ᵀ家', 'salikilat': '柳基ᴵ盐ᴬ', 'butilhidroksi': '丁基ᴵ水ᴴ氧', 'dimetoksi': '二ᴰᴵ甲ᴹᴱ氧', 'dietil': '二ᴰᴵ乙ᴱᵀ基ᴵ'}
    assert inherit9['reverse_compatibility'] == {'磁子': 'magneton', '尿酸盐血': 'uratemi', '纤蛋白生': 'fibrinogen', '道主义': 'taoism', '道家': 'taoist', '柳基盐ᴬ': 'salikilat', '丁基水ᴴ氧': 'butilhidroksi', '二甲氧': 'dimetoksi', '二乙基': 'dietil'}
    assert [p['line'] for p in inherit9['edition_proofs']] == [22882, 39922, 39923, 47730, 54624, 56625, 57544, 58337, 59939, 61514]
    assert inherit9['explicit_keep'] == {}
    heir_wave = checked_assignment_approval('_heir_20261227.json', '83af8bff31d415885a32fe0c4a7b88cc12f73d993aad8a1d9ece3cacf3b93f24')
    assert {e['root']:e['new_disp'] for e in heir_wave['changes']} == {'metodik': '法ᴹ学ᴵ', 'metoksi': '甲ᴹᴱ氧', 'etoksi': '乙ᴱᵀ氧', 'eritropoezin': '红ᴱ生ᴾ素', 'hermafrodit': '两性', 'vulkaniz': '硫化'}
    assert heir_wave['reverse_compatibility'] == {'法ᴹᴷ': 'metodik', '甲氧': 'metoksi', '乙氧': 'etoksi', '红生素': 'eritropoezin', '两ᴴ性ᴬᶠ': 'hermafrodit', '硫ⱽ化': 'vulkaniz'}
    assert [p['line'] for p in heir_wave['edition_proofs']] == [14258, 14259, 14260, 43954, 43955, 43956, 47379, 47455, 48887, 51944, 58955]
    assert heir_wave['explicit_keep'] == {}
    logi7_wave = checked_assignment_approval('_logi_seven_20261227.json', 'd096c895eeac90f5b4e478338b3bdfffcc2aebb5ddace4c197a827c2df9f8de2')
    assert {e['root']:e['new_disp'] for e in logi7_wave['changes']} == {'metodologi': '法ᴹ学ᴸᴳ', 'ontologi': '在ᴼ学ᴸᴳ', 'leu^kemi': '白ᴸᴱ血ᴱ病', 'heteronomi': '他律ᴺ', 'anemi': '贫血ᴱ', 'notakant': '背刺ᴬ', 'gau^r': '牛ᴳ'}
    assert logi7_wave['reverse_compatibility'] == {'方法学': 'metodologi', '存在学': 'ontologi', '白血病': 'leu^kemi', '他律': 'heteronomi', '贫血': 'anemi', '刺背': 'notakant', '兽ᴳ': 'gau^r'}
    assert [p['line'] for p in logi7_wave['edition_proofs']] == [1717, 1718, 1719, 21928, 25226, 28476, 39998, 45018, 45019, 48251, 48916, 52548, 52549]
    assert logi7_wave['explicit_keep'] == {'lagop': '鸟ᴸᴳ', 'lagopod': '鸟ᴸᴰ'}
    dafn_wave = checked_assignment_approval('_dafn_20261227.json', 'bec184f05fa866565cedbcbc00ddae2f2d60fe3dc7669c00d122920758e443e1')
    assert {e['root']:e['new_disp'] for e in dafn_wave['changes']} == {'dafn': '木ᴰᶠ'}
    assert dafn_wave['reverse_compatibility'] == {'瑞香': 'dafn'}
    assert [p['line'] for p in dafn_wave['edition_proofs']] == [5782]
    assert dafn_wave['explicit_keep'] == {'der': '豆ᴰᴿ', 'gnidi': '木ᴳᴵ', 'mezere': '木ᴹᶻ'}
    owl_wave = checked_assignment_approval('_nine_20261226.json', '63739164d69d58757e6c5c81f824ff2f3e1220c228f267551f246c2e6e2e3ba5', superseded_keeps=dafn_wave['superseded_keeps'])
    assert {e['root']:e['new_disp'] for e in owl_wave['changes']} == {'guf': '枭ᴳ', 'flog': '棕ᶠᴸ', 'biceps': '二ᴮ头肌', 'diod': '二ᴰᴵ极管', 'mikoz': '菌ᴹ症ᴼ', 'konioz': '尘症ᴼ', 'pneu^monokonioz': '肺ᴾᴺ尘症ᴼ', 'plural': '复ᴾᴸ', 'gnidi': '木ᴳᴵ'}
    assert owl_wave['reverse_compatibility'] == {'鸟ᴳᶠ': 'guf', '木ᶠ': 'flog', '二头肌': 'biceps', '二极管': 'diod', '菌症': 'mikoz', '尘症': 'konioz', '肺ᴾᴺ尘症': 'pneu^monokonioz', '复数': 'plural', '草ᴳᴺ': 'gnidi'}
    assert [p['line'] for p in owl_wave['edition_proofs']] == [3639, 4237, 6908, 10715, 13530, 22691, 25380, 30850, 30851, 47873, 48440, 50693, 53615, 59884]
    assert owl_wave['explicit_keep'] == {'fenik': '棕ᶠ', 'pau^s': '复ᴾ', 'dafn': '瑞香'}
    naft_wave = checked_assignment_approval('_naft_20261224.json', 'd7f24a4d176c5aa73ca77dc91aefb2f48d51cd600e41bcf3aa958d7af0421873')
    assert {e['root']:e['new_disp'] for e in naft_wave['changes']} == {'naftil':'原油基ᴵ'}
    assert naft_wave['reverse_compatibility'] == {'原油基':'naftil'}
    assert [p['line'] for p in naft_wave['edition_proofs']] == [26623, 52300]
    assert naft_wave['explicit_keep'] == {'naft':'原油'}
    raflezi_wave = checked_assignment_approval('_raflezi_five_20261224.json', 'b175edbe8179cfce25c882386058edb45c6048ad649a2647b84d72fdf525bfe2')
    assert {e['root']:e['new_disp'] for e in raflezi_wave['changes']} == {'raflezi': '花ᴿ', 'kamemor': '果ᴷᴹ', 'simfalang': '猿ˢᶠ', 'gibon': '猿ᴳ', 'birg': '蟹ᴮ'}
    assert raflezi_wave['reverse_compatibility'] == {'草ᴿᶠ': 'raflezi', '草ᴷᴬᴹ': 'kamemor', '猴ˢᴹ': 'simfalang', '猴ᴳ': 'gibon', '虾ᴮ': 'birg'}
    assert [row['line'] for row in raflezi_wave['edition_proofs']] == [45849, 48333, 49913, 54152, 55001]
    condor_wave = checked_assignment_approval('_condor_20261221.json', '9b9452c103c3bb7846af0fe3c5c7161592589c49953102afafca475aaad9d849')
    assert {e['root']:e['new_disp'] for e in condor_wave['changes']} == {'kondor': '秃鹰ᴷᴺ', 'katart': '秃鹰ᴷ'}
    assert condor_wave['reverse_compatibility'] == {'鸟ᴷᴼ': 'kondor', '鸟ᴷᴬ': 'katart'}
    assert [row['line'] for row in condor_wave['edition_proofs']] == [18919, 50187, 50188]
    formi_wave = checked_assignment_approval('_formi_nine_20261221.json', '1ec4508214d6ddeab3636fdcb7c04e39e50205d593470afe74d9307c01d77639')
    assert {e['root']:e['new_disp'] for e in formi_wave['changes']} == {'formiat': '蚁盐ᴬ',
 'formiil': '蚁基ᴵ',
 'tonk': '豆ᵀᴺ',
 'elektrodinamism': '电力ᴰᴵ主义',
 'neologismem': '新ᴺᴱ话ᴸ主义倾',
 'au^stralopitek': '南猿',
 'neologism': '新ᴺᴱ话ᴸ主义',
 'heve': '胶ᴴ',
 'sfinglipid': '蛾ˢ脂ᴸᴾ'}
    formi_rows = {e['root']:e for e in formi_wave['changes']}
    before_formi = {r['line']:r for r in formi_wave['prior_edition_proofs']}
    after_formi = {r['line']:r for r in formi_wave['edition_proofs']}
    assert before_formi.keys()==after_formi.keys() and len(after_formi)==9
    for line in before_formi:
        assert before_formi[line] != after_formi[line]
        for column in ('learner_rendered_head','academic_rendered_head'):
            assert before_formi[line][column].split('⟦')[0] == after_formi[line][column].split('⟦')[0]
    # Three prior mirror entries retain the same boundaries and component suffixes.
    # Read their original records (including the November learner update) before applying the new forms.
    for root, line in [('formiat', 47948), ('formiil', 47949), ('sfinglipid', 54930)]:
        record, = (r for r in m['changes'] if r['root']==root)
        change = formi_rows[root]
        assert record['proof'] == [before_formi[line]]
        assert record['new_disp'] == change['old_disp']
        assert record['new_k'] == change['old_k']
        record.update(new_disp=change['new_disp'], new_k=change['new_k'], proof=[after_formi[line]])
    seed_wave = checked_assignment_approval('_seed_twelve_20261221.json', '73caa952455e86219f0efb50eb4c3217c5b64100f2c2e6ec7dec6169e485e1a1')
    assert {e['root']:e['new_disp'] for e in seed_wave['changes']} == {'koturn': '野鸡ᴷ',
 'pronom': '代名',
 'unison': '同声',
 'cinamom': '桂ᶜ',
 'agrikultur': '农耕',
 'anagir': '豆ᴬᴳ',
 'sarak': '豆ˢᴿ',
 'robini': '豆ᴿ',
 'sparti': '木ˢᴬ',
 'kolute': '木ᴷᴼ',
 'cercid': '木ᶜᴿ',
 'strig': '枭',
 'otus': '枭ᴼ',
 'noktu': '枭ᴺ',
 'nikte': '枭ᴺᴷ'}
    seed_rows = {e['root']:e for e in seed_wave['changes']}
    assert len(seed_wave['retired_identifiers']) == len(seed_wave['reverse_compatibility']) - 1 == 14
    assert set(seed_wave['restored_identifiers']) == {'sparti','kolute','cercid'}
    seed_restored = {r:{'new':seed_rows[r]['new_row']} for r in seed_wave['restored_identifiers']}
    before_seed = {r['line']:r for r in seed_wave['prior_edition_proofs']}
    after_seed = {r['line']:r for r in seed_wave['edition_proofs']}
    assert before_seed.keys()==after_seed.keys() and len(after_seed)==30
    for column in ('learner_rendered_head','academic_rendered_head'):
        for line in before_seed:
            prior = before_seed[line][column]
            current = after_seed[line][column]
            assert prior != current and prior.split('⟦',1)[0] == current.split('⟦',1)[0]
    pod_wave = checked_assignment_approval('_pod_optics_20261220.json', 'd29124a47a4d856a4cd472bd2882978f77960407de393694bb22e3f3bc56c22d', revised_rows=seed_restored)
    assert {e['root']:e['new_disp'] for e in pod_wave['changes']} == {'binokl': '二ᴮ镜',
 'cercid': '豆ᶜᴿ',
 'delonik': '豆ᴰᴸ',
 'dipterokarp': '二ᴰᴵ翅果',
 'eritren': '豆ᴱ',
 'himene': '豆ᴴᴹ',
 'karagan': '豆ᴷᴳ',
 'kolute': '豆ᴷᴼ',
 'kopaifer': '豆ᴷᴾ',
 'monokl': '单镜',
 'pterokarp': '翅果',
 'sofor': '豆ˢᶠ',
 'sparti': '豆ˢᴾ',
 'tragant': '胶ᵀ'}
    assert len(pod_wave['retired_identifiers']) == len(pod_wave['reverse_compatibility']) == 14
    before_pod = {r['line']:r for r in pod_wave['prior_edition_proofs']}
    after_pod = {r['line']:r for r in pod_wave['edition_proofs']}
    assert before_pod.keys()==after_pod.keys() and len(after_pod)==16
    for column in ('learner_rendered_head','academic_rendered_head'):
        for line in before_pod:
            prior = before_pod[line][column]
            current = after_pod[line][column]
            assert prior != current and prior.split('⟦',1)[0] == current.split('⟦',1)[0]
    sym_wave = checked_assignment_approval('_but_simpati_20261220.json', '66e265b0570e9afb55075c5f6c6c795bea42ee4782780fb3d18d02699edc9fdd')
    assert {e['root']:e['new_disp'] for e in sym_wave['changes']} == {'simpati': '共ˢ情'}
    assert len(sym_wave['retired_identifiers']) == len(sym_wave['reverse_compatibility']) == 1
    before_sym = {r['line']:r for r in sym_wave['prior_edition_proofs']}
    after_sym = {r['line']:r for r in sym_wave['edition_proofs']}
    assert before_sym.keys()==after_sym.keys() and len(after_sym)==8
    for column in ('learner_rendered_head','academic_rendered_head'):
        for line in before_sym:
            prior = before_sym[line][column]
            current = after_sym[line][column]
            assert prior != current and prior.split('⟦',1)[0] == current.split('⟦',1)[0]
    # Each return to 木 must restore exactly the same owner's row and both edition heads.
    replaced_pod_lines = set(before_seed) & set(before_pod)
    assert len(replaced_pod_lines) == len(seed_restored)
    for root, restored in seed_restored.items():
        original, = (e for e in pod_wave['changes'] if e['root']==root)
        current = seed_rows[root]
        assert original['old_row'] == current['new_row'] == restored['new']
        assert original['new_row'] == current['old_row']
        assert pod_wave['retired_identifiers'][root] == seed_wave['restored_identifiers'][root]
        assert pod_wave['reverse_compatibility'][current['new_disp']] == root
        assert seed_wave['reverse_compatibility'][current['old_disp']] == root
        pod_wave['changes'].remove(original)
        del pod_wave['retired_identifiers'][root]
    for line in replaced_pod_lines:
        assert before_seed[line] == after_pod[line] and before_pod[line] == after_seed[line]
    pod_wave['edition_proofs'] = [p for p in pod_wave['edition_proofs'] if p['line'] not in replaced_pod_lines]
    # Preserve both approved 10/17 forms before reusing the disease suffix.
    overlaid = {'pneu^monokonioz'}
    for root in overlaid:
        entry, = (item for item in m['changes'] if item['root'] == root)
        change, = (item for item in owl_wave['changes'] if item['root'] == root)
        assert entry['new_disp'] == change['old_disp'] and entry['new_k'] == change['old_k']
        lines = {p['line'] for p in entry['proof']}
        assert entry['proof'] == [p for p in owl_wave['prior_edition_proofs'] if p['line'] in lines]
        entry.update(new_k=change['new_k'], new_disp=change['new_disp'],
                     proof=[p for p in owl_wave['edition_proofs'] if p['line'] in lines])
    # Retain historical approvals. Supersede only the exact earlier samples in this revision.
    h_old = {x['line']: x for x in heir_wave['prior_edition_proofs']}
    h_new = {x['line']: x for x in heir_wave['edition_proofs']}
    assert h_old.keys() == h_new.keys()
    prior_herm, = (x for x in m['changes'] if x['root'] == 'hermafrodit')
    new_herm, = (x for x in heir_wave['changes'] if x['root'] == 'hermafrodit')
    assert prior_herm['new_disp'] == new_herm['old_disp'] == '两ᴴ性ᴬᶠ'
    assert all(h_old[x['line']] == x for x in prior_herm['proof'])
    prior_herm.update(new_k=new_herm['new_k'], new_disp=new_herm['new_disp'], proof=[h_new[x['line']] for x in prior_herm['proof']])
    for record in chem_wave['edition_proofs']:
        if record['line'] in h_old:
            assert record == h_old[record['line']]
            record.update(h_new[record['line']])
    # The earlier decisions are immutable. Require the exact historical heads before superseding them.
    old16 = {x['line']:x for x in short16['prior_edition_proofs']}
    new16 = {x['line']:x for x in short16['edition_proofs']}
    delta16={x['root']:x for x in short16['changes']}
    prev16={x['root']:x for x in m['changes'] if x['root'] in delta16}
    assert set(prev16)=={'bibliofili','telefoni','dodekafoni','dekalog','dakriocistit'}
    for root,x in prev16.items():
        assert x['new_disp']==delta16[root]['old_disp']
        assert all(old16[h['line']]==h for h in x['proof'])
        x.update(new_disp=delta16[root]['new_disp'], new_k=delta16[root]['new_k'], k_changed=True, proof=[new16[h['line']] for h in x['proof']])
    prior_miko, = (x for x in three_centimetr['changes'] if x['root']=='mikoriz')
    assert prior_miko['new_row']==delta16['mikoriz']['old_row']
    prior_miko.update(new_row=delta16['mikoriz']['new_row'], new_disp='菌ᴹ根ᴿᶻ', new_k='菌ᴹ根ᴿᶻ')
    # Verify the historical mirror proofs before applying the newly approved short forms.
    old17 = {x['line']:x for x in lens17['prior_edition_proofs']}
    new17 = {x['line']:x for x in lens17['edition_proofs']}
    delta17={x['root']:x for x in lens17['changes']}
    prev17={x['root']:x for x in m['changes'] if x['root'] in delta17}
    assert set(prev17)==set(lens17['literal_i_roots'])==set(delta17)-{'ekvizet'}
    for root,x in prev17.items():
        assert x['new_disp']==delta17[root]['old_disp'] and x['new_id']==delta17[root]['old_row']['id']
        assert all(old17[h['line']]==h for h in x['proof'])
        x.update(new_disp=delta17[root]['new_disp'], new_k=delta17[root]['new_k'], new_id=delta17[root]['new_id'], k_changed=True, proof=[new17[h['line']] for h in x['proof']])
    changes=m['changes']; assert len(changes)==1534 and len({r['root'] for r in changes})==1534,'Manifest root count/identity'
    p={r['root']:r for r in rows('_p_work.csv',',')}
    for root,expected in {**followup['expected_priority_rows'],**observatory_followup['expected_priority_rows'],**current_followup['expected_priority_rows'],**satir_followup['expected_priority_rows'],**sperm_followup['expected_priority_rows'],**dot_greft_followup['expected_priority_rows'],**six_followup['expected_priority_rows'],**mikrob_followup['expected_priority_rows'],**tril_followup['expected_priority_rows'],**anksi_followup['expected_priority_rows'],**sps_followup['expected_priority_rows'],**four_20261025_followup['expected_priority_rows'],**armatur_reeds_followup['expected_priority_rows'],**letargi_followup['expected_priority_rows'],**madz_tribord_followup['expected_priority_rows'],**shmalc_sfeg_followup['expected_priority_rows'],**klarion_followup['expected_priority_rows'],**sozi_fobi_followup['expected_priority_rows'],**stal_followup['expected_priority_rows'],**fuz_followup['expected_priority_rows'],**ligatur_followup['expected_priority_rows'],**adopted_followup['expected_priority_rows'],**eufori_sofism_followup['expected_priority_rows'],**hibisk_followup['expected_priority_rows'],**four_assignments_followup['expected_priority_rows'],**three_assignments_followup['expected_priority_rows'],**five_assignments_followup['expected_priority_rows'],**three_shared_assignments_followup['expected_priority_rows'],**infest_followup['expected_priority_rows'],**frog_followup['expected_priority_rows'],**mitoz_followup['expected_priority_rows'],**spekulativ_followup['expected_priority_rows'],**invit_followup['expected_priority_rows'],**vermicel_pivot_followup['expected_priority_rows'],**admir_followup['expected_priority_rows'],**inteligent_followup['expected_priority_rows'],**inund_followup['expected_priority_rows'],**masag_pauz_followup['expected_priority_rows'],**gajn_sor_followup['expected_priority_rows'],**sakristi_sambuk_svarm_followup['expected_priority_rows'],**beton_followup['expected_priority_rows'],**ego_followup['expected_priority_rows'],**rekrut_followup['expected_priority_rows'],**grenat_followup['expected_priority_rows'],**saum_ampol_followup['expected_priority_rows'],**kvorum_followup['expected_priority_rows'],**desegn_piktur_followup['expected_priority_rows'],**flan_followup['expected_priority_rows'],**aline_ekvator_followup['expected_priority_rows'],**halofit_deodar_followup['expected_priority_rows'],**duk_followup['expected_priority_rows'],**current_assignments['expected_priority_rows'],**six_20261121['expected_priority_rows'], **two_20261123['expected_priority_rows'], **pollen_20261123['expected_priority_rows'], **marine['expected_priority_rows'], **reindeer['expected_priority_rows'], **pharmacy['expected_priority_rows'], **five_terms['expected_priority_rows'], **five_shared_words['expected_priority_rows'], **polar_root['expected_priority_rows'], **three_biological_roots['expected_priority_rows'], **five_reviewed_roots['expected_priority_rows'], **four_nov28['expected_priority_rows'], **three_late_nov28['expected_priority_rows'], **bibliotek_nov28['expected_priority_rows'], **kastane_nov28['expected_priority_rows'], **malus_nov28['expected_priority_rows'], **five_late_nov28['expected_priority_rows'], **six_tazet_nov28['expected_priority_rows'], **four_pecaj_nov29['expected_priority_rows'], **eleven_teleskop['expected_priority_rows'], **three_centimetr['expected_priority_rows'], **eight_rose['expected_priority_rows'], **instinkt_eleven['expected_priority_rows'], **mushrooms['expected_priority_rows'], **six_dec['expected_priority_rows'], **five_dec['expected_priority_rows'], **three_dec['expected_priority_rows'], **december_fauna['expected_priority_rows'], **current_approved['expected_priority_rows'], **smilodont_parlament['expected_priority_rows'], **taksodi_wave['expected_priority_rows'], **ksestobi_wave['expected_priority_rows'], **sorp_six_wave['expected_priority_rows'], **antifraz_hemion_kulan['expected_priority_rows'], **four_biont['expected_priority_rows'], **geotrup_izo['expected_priority_rows'], **dromi_triceratop['expected_priority_rows'], **muskarden_anodont['expected_priority_rows'], **serval_anod['expected_priority_rows'], **spat_cece_glosin['expected_priority_rows'], **vukeri_paleont['expected_priority_rows'], **holoste_onkocerk['expected_priority_rows'], **skafark['expected_priority_rows'], **deer_vine['expected_priority_rows'], **engineer_saccharide['expected_priority_rows'], **tang_anti['expected_priority_rows'], **kredit_trilobit['expected_priority_rows'], **audio_devices['expected_priority_rows'], **mega_tele['expected_priority_rows'], **latir_wave['expected_priority_rows'], **term_wave['expected_priority_rows'], **regul_wave['expected_priority_rows'], **venado_wave['expected_priority_rows'], **glacier_wave['expected_priority_rows'], **sequoia_wave['expected_priority_rows'], **grouse_wave['expected_priority_rows'], **meter_wave['expected_priority_rows'], **ephedra_wave['expected_priority_rows'], **opposite_wave['expected_priority_rows'], **pouch_wave['expected_priority_rows'], **anti_bio_wave['expected_priority_rows'], **logi_wave['expected_priority_rows'], **gazelle_wave['expected_priority_rows'], **indik_wave['expected_priority_rows'], **eleven_wave['expected_priority_rows'], **wings_wave['expected_priority_rows'], **aviation_wave['expected_priority_rows'], **grasses_wave['expected_priority_rows'], **anti_alignment['expected_priority_rows'], **particle_wave['expected_priority_rows'], **nine_wave['expected_priority_rows'], **bonvol_wave['expected_priority_rows'], **chem_wave['expected_priority_rows'], **ortho_wave['expected_priority_rows'], **antlion_wave['expected_priority_rows'], **rhino_wave['expected_priority_rows'], **kokolit_wave['expected_priority_rows'], **trap_wave['expected_priority_rows'], **resin_wave['expected_priority_rows'], **pod_wave['expected_priority_rows'], **sym_wave['expected_priority_rows'], **seed_wave['expected_priority_rows'], **formi_wave['expected_priority_rows'], **condor_wave['expected_priority_rows'], **raflezi_wave['expected_priority_rows'], **naft_wave['expected_priority_rows'], **owl_wave['expected_priority_rows'], **dafn_wave['expected_priority_rows'], **logi7_wave['expected_priority_rows'], **heir_wave['expected_priority_rows'], **inherit9['expected_priority_rows'], **short16['expected_priority_rows'], **lens17['expected_priority_rows']}.items():
        assert p.get(root)==expected,f'Approved follow-up priority drift: {root}'
    master={}
    for line in historical_master():
        v=line.split('\t')
        if len(v)>=3:master[v[1]]=v[2]
    for r in changes:
        root=r['root'];assert root in p and p[root]['k']==r['new_k'],f'Priority mirror drift: {root}'
        if r['k_changed']:assert master.get(root)==r['new_k'],f'Master mirror drift: {root}'
    for row in followup['changes']+observatory_followup['changes']+current_followup['changes']+satir_followup['changes']+sperm_followup['changes']+dot_greft_followup['changes']+six_followup['changes']+mikrob_followup['changes']+tril_followup['changes']+anksi_followup['changes']+sps_followup['changes']+four_20261025_followup['changes']+armatur_reeds_followup['changes']+letargi_followup['changes']+madz_tribord_followup['changes']+shmalc_sfeg_followup['changes']+klarion_followup['changes']+sozi_fobi_followup['changes']+stal_followup['changes']+fuz_followup['changes']+ligatur_followup['changes']+adopted_followup['changes']+eufori_sofism_followup['changes']+hibisk_followup['changes']+four_assignments_followup['changes']+three_assignments_followup['changes']+five_assignments_followup['changes']+three_shared_assignments_followup['changes']+infest_followup['changes']+frog_followup['changes']+mitoz_followup['changes']+spekulativ_followup['changes']+invit_followup['changes']+vermicel_pivot_followup['changes']+admir_followup['changes']+inteligent_followup['changes']+inund_followup['changes']+masag_pauz_followup['changes']+gajn_sor_followup['changes']+sakristi_sambuk_svarm_followup['changes']+beton_followup['changes']+ego_followup['changes']+rekrut_followup['changes']+grenat_followup['changes']+saum_ampol_followup['changes']+kvorum_followup['changes']+desegn_piktur_followup['changes']+flan_followup['changes']+aline_ekvator_followup['changes']+halofit_deodar_followup['changes']+duk_followup['changes']+current_assignments['changes']+six_20261121['changes']+two_20261123['changes']+pollen_20261123['changes']+marine['changes']+reindeer['changes']+pharmacy['changes']+five_terms['changes']+five_shared_words['changes']+polar_root['changes']+three_biological_roots['changes']+five_reviewed_roots['changes']+four_nov28['changes']+three_late_nov28['changes']+bibliotek_nov28['changes']+kastane_nov28['changes']+malus_nov28['changes']+five_late_nov28['changes']+six_tazet_nov28['changes']+four_pecaj_nov29['changes']+eleven_teleskop['changes']+three_centimetr['changes']+eight_rose['changes']+instinkt_eleven['changes']+mushrooms['changes']+six_dec['changes']+five_dec['changes']+three_dec['changes']+december_fauna['changes']+current_approved['changes']+smilodont_parlament['changes']+taksodi_wave['changes']+ksestobi_wave['changes']+sorp_six_wave['changes']+antifraz_hemion_kulan['changes']+four_biont['changes']+geotrup_izo['changes']+dromi_triceratop['changes']+muskarden_anodont['changes']+serval_anod['changes']+spat_cece_glosin['changes']+vukeri_paleont['changes']+holoste_onkocerk['changes']+skafark['changes']+deer_vine['changes']+engineer_saccharide['changes']+tang_anti['changes']+kredit_trilobit['changes']+audio_devices['changes']+mega_tele['changes']+latir_wave['changes']+term_wave['changes']+regul_wave['changes']+venado_wave['changes']+glacier_wave['changes']+sequoia_wave['changes']+grouse_wave['changes']+meter_wave['changes']+ephedra_wave['changes']+opposite_wave['changes']+pouch_wave['changes']+anti_bio_wave['changes']+logi_wave['changes']+gazelle_wave['changes']+indik_wave['changes']+eleven_wave['changes']+wings_wave['changes']+aviation_wave['changes']+grasses_wave['changes']+anti_alignment['changes']+particle_wave['changes']+nine_wave['changes']+bonvol_wave['changes']+chem_wave['changes']+ortho_wave['changes']+antlion_wave['changes']+rhino_wave['changes']+kokolit_wave['changes']+trap_wave['changes']+resin_wave['changes']+pod_wave['changes']+sym_wave['changes']+seed_wave['changes']+formi_wave['changes']+condor_wave['changes']+raflezi_wave['changes']+naft_wave['changes']+owl_wave['changes']+dafn_wave['changes']+logi7_wave['changes']+heir_wave['changes']+inherit9['changes']+short16['changes']+lens17['changes']:
        assert master.get(row['root'])==row['new_k'],f'Approved follow-up master drift: {row["root"]}'
    assert not rows('_mirror_identifier_reserved.tsv'), 'Bare identifier cannot be reserved for a compound'
    overrides={}
    for line in (ROOT/'_base_override.tsv').read_text(encoding='utf-8-sig').splitlines():
        if not line or line.startswith('#'):continue
        v=line.split('\t')
        if len(v)>=2:overrides[v[0]]=v[1]
    for group, owner in {**duk_followup['base_owners'], **six_20261121['base_owners'], **two_20261123['base_owners'], **marine['base_owners'], **reindeer['base_owners'], **five_reviewed_roots['base_owners'], **grouse_wave['base_owners'], **meter_wave['base_owners'], **ephedra_wave['base_owners'], **opposite_wave['base_owners'], **pouch_wave['base_owners'], **anti_bio_wave['base_owners'], **logi_wave['base_owners'], **gazelle_wave['base_owners'], **indik_wave['base_owners'], **eleven_wave['base_owners'], **wings_wave['base_owners'], **aviation_wave['base_owners'], **grasses_wave['base_owners'], **anti_alignment['base_owners'], **particle_wave['base_owners'], **nine_wave['base_owners'], **bonvol_wave['base_owners'], **chem_wave['base_owners']}.items():
        assert overrides.get(group) == owner, 'Approved base owner drift: ' + group
    assert overrides.pop('千ᴷ足ᴾᴼ')=='kilopod' and '千ᴷᴵ足ᴾᴼ' not in overrides
    overrides['千ᴷᴵ足ᴾᴼ']='kilopod'
    for r in m['base_override_changes']:
        assert overrides.get(r['new_groupkey'])==r['root'],f'Approved base override drift: {r["root"]}'
    component_approvals = (two_20261123, pollen_20261123, meter_wave, ephedra_wave, opposite_wave, pouch_wave, anti_bio_wave, logi_wave, gazelle_wave, indik_wave, eleven_wave, wings_wave, aviation_wave, grasses_wave, anti_alignment, particle_wave, nine_wave, bonvol_wave, chem_wave, ortho_wave, antlion_wave, rhino_wave, kokolit_wave, trap_wave, resin_wave, pod_wave, sym_wave, seed_wave, formi_wave, condor_wave, raflezi_wave, naft_wave, owl_wave, dafn_wave, logi7_wave, heir_wave, inherit9, short16, lens17)
    if inputs_only:
        print(f'[MIRROR] PASS inputs: 1520 mirror keys, 1534 total roots, 15 named base owners, zero reserved bare groups')
        return
    sc={r['root']:r for r in rows('_identifier_sidecar.tsv')}
    gas={r['root']:r for r in rows('_gas_identifier_out.csv',',')}
    for row in followup['changes']+observatory_followup['changes']+current_followup['changes']+satir_followup['changes']+sperm_followup['changes']+dot_greft_followup['changes']+six_followup['changes']+mikrob_followup['changes']+tril_followup['changes']+anksi_followup['changes']+sps_followup['changes']+four_20261025_followup['changes']+armatur_reeds_followup['changes']+letargi_followup['changes']+madz_tribord_followup['changes']+shmalc_sfeg_followup['changes']+klarion_followup['changes']+sozi_fobi_followup['changes']+stal_followup['changes']+fuz_followup['changes']+ligatur_followup['changes']+adopted_followup['changes']+eufori_sofism_followup['changes']+hibisk_followup['changes']+four_assignments_followup['changes']+three_assignments_followup['changes']+five_assignments_followup['changes']+three_shared_assignments_followup['changes']+infest_followup['changes']+frog_followup['changes']+mitoz_followup['changes']+spekulativ_followup['changes']+invit_followup['changes']+vermicel_pivot_followup['changes']+admir_followup['changes']+inteligent_followup['changes']+inund_followup['changes']+masag_pauz_followup['changes']+gajn_sor_followup['changes']+sakristi_sambuk_svarm_followup['changes']+beton_followup['changes']+ego_followup['changes']+rekrut_followup['changes']+grenat_followup['changes']+saum_ampol_followup['changes']+kvorum_followup['changes']+desegn_piktur_followup['changes']+flan_followup['changes']+aline_ekvator_followup['changes']+halofit_deodar_followup['changes']+duk_followup['changes']+current_assignments['changes']+six_20261121['changes']+two_20261123['changes']+pollen_20261123['changes']+marine['changes']+reindeer['changes']+pharmacy['changes']+five_terms['changes']+five_shared_words['changes']+polar_root['changes']+three_biological_roots['changes']+five_reviewed_roots['changes']+four_nov28['changes']+three_late_nov28['changes']+bibliotek_nov28['changes']+kastane_nov28['changes']+malus_nov28['changes']+five_late_nov28['changes']+six_tazet_nov28['changes']+four_pecaj_nov29['changes']+eleven_teleskop['changes']+three_centimetr['changes']+eight_rose['changes']+instinkt_eleven['changes']+mushrooms['changes']+six_dec['changes']+five_dec['changes']+three_dec['changes']+december_fauna['changes']+current_approved['changes']+smilodont_parlament['changes']+taksodi_wave['changes']+ksestobi_wave['changes']+sorp_six_wave['changes']+antifraz_hemion_kulan['changes']+four_biont['changes']+geotrup_izo['changes']+dromi_triceratop['changes']+muskarden_anodont['changes']+serval_anod['changes']+spat_cece_glosin['changes']+vukeri_paleont['changes']+holoste_onkocerk['changes']+skafark['changes']+deer_vine['changes']+engineer_saccharide['changes']+tang_anti['changes']+kredit_trilobit['changes']+audio_devices['changes']+mega_tele['changes']+latir_wave['changes']+term_wave['changes']+regul_wave['changes']+venado_wave['changes']+glacier_wave['changes']+sequoia_wave['changes']+grouse_wave['changes']+meter_wave['changes']+ephedra_wave['changes']+opposite_wave['changes']+pouch_wave['changes']+anti_bio_wave['changes']+logi_wave['changes']+gazelle_wave['changes']+indik_wave['changes']+eleven_wave['changes']+wings_wave['changes']+aviation_wave['changes']+grasses_wave['changes']+anti_alignment['changes']+particle_wave['changes']+nine_wave['changes']+bonvol_wave['changes']+chem_wave['changes']+ortho_wave['changes']+antlion_wave['changes']+rhino_wave['changes']+kokolit_wave['changes']+trap_wave['changes']+resin_wave['changes']+pod_wave['changes']+sym_wave['changes']+seed_wave['changes']+formi_wave['changes']+condor_wave['changes']+raflezi_wave['changes']+naft_wave['changes']+owl_wave['changes']+dafn_wave['changes']+logi7_wave['changes']+heir_wave['changes']+inherit9['changes']+short16['changes']+lens17['changes']:
        root=row['root'];assert sc.get(root)=={k:str(v) for k,v in row['new_row'].items()},f'Approved follow-up sidecar drift: {root}'
        assert gas[root]['k']==row['new_k'] and gas[root]['id']==row['new_row']['id'],f'Approved follow-up GAS drift: {root}'
    for r in changes:
        root=r['root']
        assert sc[root]['kanji']==r['new_k'] and sc[root]['disp']==r['new_disp'] and sc[root]['id']==r['new_id'],f'Sidecar mirror drift: {root}'
        assert gas[root]['k']==r['new_k'] and gas[root]['id']==r['new_id'],f'GAS mirror drift: {root}'
    groups=collections.defaultdict(list);disps=collections.defaultdict(list)
    for r in sc.values():groups[r['groupkey']].append(r);disps[r['disp']].append(r['root'])
    assert all(len(v)==1 for v in disps.values()),'Duplicate whole-root display'
    for k,rs in groups.items():
        if k == '三角':
            # Only the reconstructed December 14 table had this exception. Current groups pass check_hipo9.
            assert [(r['root'],r['id'],r['disp']) for r in rs] == [('trigon','tr','三角ᵀᴿ')]
        else:
            assert sum(not r['id'] for r in rs)==1,f'Unexpected bare group membership: {k}'
        assert all(not re.search(r'\d',r['id']) for r in rs),'Numeric identifier'
    assert disps['野鸡'] == ['bonazi'] and disps['野鸡ᵀ'] == ['tetra']
    assert [r['overrideDisp'] for r in rows('_homonym_disp.tsv') if r['segment']=='tetra'] == ['四ᵀᴬ']
    for approval in component_approvals:
        for group, ids in approval['reserved_component_identifiers'].items():
            if group in {revisions[r]['new']['groupkey'] for r in independent['singletons']}:
                continue
            assert not set(ids).intersection(row['id'] for row in groups[group]), 'Occupied former component spelling: '+group
        for former in approval['retired_identifiers'].values():
            assert all(row['id'] != former['id'] for row in groups[former['k']]), 'Occupied retired identifier: '+former['k']
    for change in marine['changes'] + reindeer['changes'] + pharmacy['changes'] + five_terms['changes'] + five_shared_words['changes'] + polar_root['changes'] + three_biological_roots['changes'] + five_reviewed_roots['changes'] + four_nov28['changes'] + three_late_nov28['changes'] + bibliotek_nov28['changes'] + kastane_nov28['changes'] + malus_nov28['changes'] + five_late_nov28['changes'] + six_tazet_nov28['changes'] + four_pecaj_nov29['changes'] + eleven_teleskop['changes'] + three_centimetr['changes'] + eight_rose['changes'] + instinkt_eleven['changes'] + mushrooms['changes'] + six_dec['changes'] + five_dec['changes'] + three_dec['changes'] + december_fauna['changes'] + current_approved['changes'] + smilodont_parlament['changes'] + taksodi_wave['changes'] + ksestobi_wave['changes'] + sorp_six_wave['changes'] + antifraz_hemion_kulan['changes'] + four_biont['changes'] + geotrup_izo['changes'] + dromi_triceratop['changes'] + muskarden_anodont['changes'] + spat_cece_glosin['changes'] + vukeri_paleont['changes'] + holoste_onkocerk['changes'] + skafark['changes'] + deer_vine['changes'] + engineer_saccharide['changes'] + tang_anti['changes'] + kredit_trilobit['changes'] + audio_devices['changes'] + mega_tele['changes'] + latir_wave['changes'] + term_wave['changes'] + regul_wave['changes'] + venado_wave['changes'] + glacier_wave['changes'] + sequoia_wave['changes'] + [e for e in grouse_wave['changes'] if e['root'] != 'tetra'] + chem_wave['changes'] + bonvol_wave['changes'] + nine_wave['changes'] + particle_wave['changes'] + anti_alignment['changes'] + grasses_wave['changes'] + aviation_wave['changes'] + wings_wave['changes'] + eleven_wave['changes'] + indik_wave['changes'] + gazelle_wave['changes'] + logi_wave['changes'] + anti_bio_wave['changes'] + pouch_wave['changes'] + opposite_wave['changes'] + ephedra_wave['changes'] + meter_wave['changes'] + [entry for entry in serval_anod['changes'] if entry['old_disp']]:
        assert change['old_disp'] not in disps, 'Old spelling reassigned: ' + change['old_disp']
    for root, update in revisions.items():
        old, new = update['old'], update['new']
        assert sc[root] == new and gas[root]['id'] == new['id'] and gas[root]['k'] == new['kanji'], 'Independent root drift: ' + root
        assert old['disp'] not in disps, 'Former whole-root label was reassigned: ' + old['disp']
    assert cyclone['old_disp'] not in disps and disps['棕ᴿ'] == ['rotang']
    assert disps['野鸡ᴾ'] == ['poliplektr'] and disps['野鸡ᵀ'] == ['tetra'] and disps['野鸡'] == ['bonazi']
    assert disps['雀ᴾᴿ'] == ['pirol'] and disps['雀ᴾᵁ'] == ['pirul'] and disps['杉ˢ'] == ['sekvoj']
    assert disps['雀ᴷᴰ'] == ['karduel'] and disps['雀ˢ'] == ['serin'] and disps['鹰ᴱ'] == ['elani']
    assert disps['反ᴬᴺ'] == ['anti'] and '反ᴬ' not in disps and '抗ᴬ' not in disps
    assert disps['习语']==['idiotism'] and disps['鸭ᴷᴷ']==['krek']
    for root,keep in particle_wave['verification_controls'].items():
        if root=='kreks':
            prior=next(e for e in ortho_wave['changes'] if e['root']==root)
            assert prior['old_disp']==keep=='鸟ᴷˢ' and sc[root]['disp']==prior['new_disp']=='秧鸡ᴷ'
            assert ortho_wave['reverse_compatibility'][keep]==root and disps['鸭ᴷᴷ']==['krek']
            continue
        assert sc[root]['disp']==keep,root
    assert disps['鼓肠']==['meteorism'] and disps['刮勺']==['kuret']
    for root,keep in nine_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    for root,keep in bonvol_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    for root,keep in chem_wave['verification_controls'].items():
        if root == 'metodologi':
            assert keep == '方法学' and logi7_wave['reverse_compatibility'][keep] == root
            assert sc[root]['disp'] == '法ᴹ学ᴸᴳ'
            continue
        assert sc[root]['disp']==keep,root
    for root,keep in ortho_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    assert disps['拼']==['parget'] and disps['直ᴼ志ᴳ']==['ortografi']
    for old_display,root in ortho_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    assert ortho_wave['reverse_compatibility']['拼ᴾ']=='parget'
    for root,keep in antlion_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    assert disps['蚁狮']==['mirmeleon'] and disps['蚁']==['formik'] and disps['狮']==['leon']
    for old_display,root in antlion_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    for root,keep in sym_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    for old_display,root in sym_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    assert [r['overrideDisp'] for r in rows('_homonym_disp.tsv') if r['segment']=='log' and r['disc']=='deka/log/o']==['戒']
    for root, keep in lens17['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for root in lens17['literal_i_roots']:
        assert sc[root]['disp']==sc[root[:-1]]['disp']+'i', root
    assert lens17['superseded_keeps']=={'radiofoni':'射ᴿ声ᶠᴼᴿᴵ','stereofoni':'立体声ᶠᴼˢᴵ'}
    for root, keep in short16['verification_controls'].items():
        if root in lens17['superseded_keeps']:
            assert keep==lens17['superseded_keeps'][root]==delta17[root]['old_disp']
            continue
        assert sc[root]['disp'] == keep, root
    for root, keep in inherit9['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for root, keep in heir_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for occurrence in rows('_homonym_disp.tsv'):
        key = occurrence['segment']
        ex = heir_wave['contextual_exceptions'].get(key)
        if ex and occurrence['disc'].split(',') == ex['heads']:
            assert occurrence['overrideDisp'] == ex['after'], key
    assert heir_wave['versioned_readings'] == {'硫化o':{'current':'vulkanizo','fixed':'sulfido'}}
    for root, keep in logi7_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for root, keep in dafn_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for root, keep in owl_wave['verification_controls'].items():
        if root in dafn_wave['superseded_keeps']:
            assert keep == dafn_wave['superseded_keeps'][root] and dafn_wave['reverse_compatibility'][keep] == root
            continue
        assert sc[root]['disp'] == keep, root
    for root, keep in naft_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for root, keep in raflezi_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for previous, root in raflezi_wave['reverse_compatibility'].items():
        assert previous not in disps
        assert any(e['root'] == root and e['old_disp'] == previous for e in raflezi_wave['changes'])
    for root, keep in condor_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for previous, root in condor_wave['reverse_compatibility'].items():
        assert previous not in disps
        assert any(e['root'] == root and e['old_disp'] == previous for e in condor_wave['changes'])
    for root, keep in formi_wave['verification_controls'].items():
        assert sc[root]['disp'] == keep, root
    for previous, root in formi_wave['reverse_compatibility'].items():
        assert previous not in disps and formi_rows[root]['old_disp'] == previous
    for root,keep in seed_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    for old_display,root in seed_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    assert set(seed_wave['superseded_keeps']) == {'anagir','sarak','robini'}
    for root,keep in pod_wave['verification_controls'].items():
        if root in seed_wave['superseded_keeps']:
            assert keep==seed_wave['superseded_keeps'][root] and seed_wave['reverse_compatibility'][keep]==root
            assert sc[root]['disp']==seed_rows[root]['new_disp']
            continue
        if root=='simpati':
            assert keep=='亲ˢ' and sym_wave['reverse_compatibility'][keep]==root
            assert sc[root]['disp']=='共ˢ情'
            continue
        assert sc[root]['disp']==keep,root
    for old_display,root in pod_wave['reverse_compatibility'].items():
        if root in seed_restored:
            assert disps[old_display] == [root] and seed_rows[root]['new_disp']==old_display
            continue
        assert old_display not in disps, (root,old_display)
    for root,keep in resin_wave['verification_controls'].items():
        if root=='kopaifer':
            assert keep=='木ᴷᴼᴾ' and pod_wave['reverse_compatibility'][keep]==root
            assert sc[root]['disp']=='豆ᴷᴾ' and sc['kopaiv']['disp']=='脂ᴷⱽ'
            continue
        assert sc[root]['disp']==keep,root
    for old_display,root in resin_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    previous_resin_forms = {e['root']:e['old_disp'] for e in resin_wave['changes']}
    for root,keep in trap_wave['verification_controls'].items():
        if root in previous_resin_forms:
            assert previous_resin_forms[root]==keep,root
        else:
            assert sc[root]['disp']==keep,root
    for old_display,root in trap_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    previous_plant_forms = {e['root']:e['old_disp'] for e in trap_wave['changes']}
    for root,keep in kokolit_wave['verification_controls'].items():
        if root in previous_resin_forms:
            assert previous_resin_forms[root]==keep,root
        elif root in previous_plant_forms:
            assert previous_plant_forms[root]==keep,root
        else:
            assert sc[root]['disp']==keep,root
    for old_display,root in kokolit_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    for root,keep in rhino_wave['verification_controls'].items():
        assert sc[root]['disp']==keep,root
    assert sc['gastronomi']['disp']==sc['gastr']['disp']+sc['nomi']['disp']
    for old_display,root in rhino_wave['reverse_compatibility'].items():
        assert old_display not in disps, (root,old_display)
    assert disps['禾ᴬ'] == ['agrostid'] and disps['禾ᴬᴸ'] == ['alopekur'] and disps['海豹'] == ['fok'] and disps['鸥'] == ['mev']
    assert disps['甲ᴸ'] == ['lagri'] and disps['生ᴮᴵ'] == ['bi'] and disps['心ᴾˢ'] == ['psik']
    assert disps['计'] == ['statistik'] and disps['米'] == ['metr'] and disps['计ᴹᵀ'] == ['metri']
    assert '计ᴹ' not in disps and '测ᴹᴱ' not in disps
    if core_only:
        print('[MIRROR] PASS core inputs: approved master/priority/GAS/sidecar identities and reservations')
        return
    # Check exact current learner heads and fixed component tokens captured at
    # approval. Source text/splits remain independently protected by invariants.
    learner=(ROOT/'漢字注入_学習者版_20260620.txt').read_text(encoding='utf-8-sig').splitlines()
    academic=(ROOT/'漢字注入_学術版_20260620.txt').read_text(encoding='utf-8-sig').splitlines()
    historical_heads(learner,'learner_rendered_head')
    historical_heads(academic,'academic_rendered_head')
    # 2026-12-28. Only the explicitly approved chemistry components in 32
    # learner entries may supersede an earlier proof. Its old display must
    # still match the ledger exactly. All academic tokens and glosses stay.
    diil_raw=(ROOT/'_diil_20261228.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(diil_raw).hexdigest()=='bc19f52494cb5594135848b9fbdbed4fd4a6409ecc1715b34fa757d02d2f5bf2', 'Unapproved di/il ledger'
    diil={}
    counts=collections.Counter()
    for row in json.loads(diil_raw)['learner_only']:
        ln,head=row['line'],row['head']
        assert ln not in diil and head.replace('/','')==row['old_reading']==row['word']
        old=row['before'].split('/')
        new=row['after'].split('/')
        tokens=head.split('/')
        assert len(tokens)==len(old)==len(new)
        edited=[]
        for token,before,after in zip(tokens,old,new):
            if before!=after:
                assert (token,before,after) in {('il','基','基ᴵ'),('di','二','二ᴰᴵ')}
                edited.append(token)
        assert edited==row['segments'] and edited
        counts.update(edited)
        diil[ln]=(head+'⟦'+row['before']+'⟧', head+'⟦'+row['after']+'⟧')
        assert learner[ln-1].split(':',1)[0]==diil[ln][1], f'Unexpected di/il rendering L{ln}'
    assert len(diil)==32 and counts=={'di':4,'il':29}
    # Independent roots in the scholarly edition. Check their exact new
    # readings and project only those heads back for the old di/il lock.
    # The old learner renderings and every gloss remain protected.
    old9={p['line']:p for p in inherit9['prior_edition_proofs']}
    new9={p['line']:p for p in inherit9['edition_proofs']}
    assert old9.keys()==new9.keys() and len(old9)==10
    assert old9.keys() & diil.keys()=={54624,57544,58337,59939,61514}
    academic_at_diil=academic.copy()
    for ln,updated in new9.items():
        previous=old9[ln]
        assert previous['learner_rendered_head']==updated['learner_rendered_head']==learner[ln-1].split(':',1)[0]
        head,sep,gloss=academic[ln-1].partition(':')
        assert head==updated['academic_rendered_head'] and sep
        assert head.split('⟦')[0]==previous['academic_rendered_head'].split('⟦')[0]
        academic_at_diil[ln-1]=previous['academic_rendered_head']+sep+gloss
    for prior in chem_wave['edition_proofs']:
        ln=prior['line']
        if ln in new9:
            assert ln in (58337,59939)
            assert prior['academic_rendered_head']==old9[ln]['academic_rendered_head']
            prior['academic_rendered_head']=new9[ln]['academic_rendered_head']
    for lines,expected in [(learner,'39cadd10f2e2cefd1f744bcb968f013d6c7ffcbefe3eef2fdde4314cf84aaa05'),(academic_at_diil,'1bdaca90f84565ed5f81cf4b1bca7600ba9896e9ec2d6cb8f775913f4ee8c585')]:
        locked='\n'.join(lines[ln-1] for ln in diil)
        assert hashlib.sha256(locked.encode()).hexdigest()==expected, 'Changed di/il source, gloss or rendering'
    def current_learner_head(proof):
        ln=proof['line']
        previous=proof['learner_rendered_head']
        if ln not in diil:
            return previous
        assert previous==diil[ln][0], f'Before-image mismatch in di/il proof L{ln}'
        return diil[ln][1]
    checked=0
    for r in changes:
        for proof in r['proof']:
            ln=proof['line'];le=learner[ln-1].split(':',1)[0];ac=academic[ln-1].split(':',1)[0]
            assert le==current_learner_head(proof),f'Fixed learner rendering drift: {r["root"]}:L{ln}'
            assert ac==proof['academic_rendered_head'],f'Mirror output drift: {r["root"]}:L{ln}'
            checked+=1
    for example in four_biont['edition_proofs'] + geotrup_izo['edition_proofs'] + dromi_triceratop['edition_proofs'] + muskarden_anodont['edition_proofs'] + serval_anod['edition_proofs'] + spat_cece_glosin['edition_proofs'] + vukeri_paleont['edition_proofs'] + holoste_onkocerk['edition_proofs'] + skafark['edition_proofs'] + deer_vine['edition_proofs'] + engineer_saccharide['edition_proofs'] + tang_anti['edition_proofs'] + kredit_trilobit['edition_proofs'] + audio_devices['edition_proofs'] + mega_tele['edition_proofs'] + latir_wave['edition_proofs'] + term_wave['edition_proofs'] + regul_wave['edition_proofs'] + venado_wave['edition_proofs'] + glacier_wave['edition_proofs'] + sequoia_wave['edition_proofs'] + grouse_wave['edition_proofs'] + meter_wave['edition_proofs'] + ephedra_wave['edition_proofs'] + opposite_wave['edition_proofs'] + pouch_wave['edition_proofs'] + anti_bio_wave['edition_proofs'] + logi_wave['edition_proofs'] + gazelle_wave['edition_proofs'] + indik_wave['edition_proofs'] + eleven_wave['edition_proofs'] + wings_wave['edition_proofs'] + aviation_wave['edition_proofs'] + grasses_wave['edition_proofs'] + anti_alignment['edition_proofs'] + particle_wave['edition_proofs'] + previous_nine_examples + bonvol_wave['edition_proofs'] + chem_wave['edition_proofs'] + ortho_wave['edition_proofs'] + antlion_wave['edition_proofs'] + rhino_wave['edition_proofs'] + kokolit_wave['edition_proofs'] + trap_wave['edition_proofs'] + resin_wave['edition_proofs'] + pod_wave['edition_proofs'] + sym_wave['edition_proofs'] + seed_wave['edition_proofs'] + formi_wave['edition_proofs'] + condor_wave['edition_proofs'] + raflezi_wave['edition_proofs'] + naft_wave['edition_proofs'] + owl_wave['edition_proofs'] + dafn_wave['edition_proofs'] + logi7_wave['edition_proofs'] + heir_wave['edition_proofs'] + short16['edition_proofs'] + lens17['edition_proofs']:
        line = example['line'] - 1
        assert learner[line].split(':', 1)[0] == current_learner_head(example), 'Scoped learner reading drift'
        assert academic[line].split(':', 1)[0] == example['academic_rendered_head'], 'Scoped scholarly reading drift'
    alt = [r for r in rows('_homonym_disp.tsv') if r['segment']=='ant' and r['type']=='sep']
    assert [(r['disc'],r['overrideDisp']) for r in alt] == [('ant/onim/o,ant/heli/o','反ᴬ')]
    assert not any(r['overrideDisp']=='抗ᴬᴺ' for r in rows('_homonym_disp.tsv'))
    assert disps['袋'] == ['sak'] and disps['袋ᴹ'] == ['marsupi']
    for retained in pouch_wave['retained_group_identifiers']:
        root = retained['root']
        assert (sc[root]['kanji'], sc[root]['id']) == (retained['new_k'], retained['new_id']), root
    meter_senses = [r for r in rows('_homonym_disp.tsv') if r['segment'] == 'metr']
    assert {r['overrideDisp'] for r in meter_senses} == {'米','计ᴹ'}
    assert [r['overrideDisp'] for r in meter_senses if r['type'] == 'comb'] == ['计ᴹ']
    for proof in m['scoped_proof']:
        assert academic[proof['line']-1].split(':',1)[0]==proof['academic_rendered_head'],'Scoped mirror output drift'
    h=[r for r in rows('_homonym_disp.tsv') if r['segment']=='salpingit' and r['disc']=='ot/o/salpingit/o']
    assert len(h)==1 and h[0]['overrideKanji']==h[0]['overrideDisp']=='管ˢ炎ᵀ','Scoped homonym mirror drift'
    print(f'[MIRROR] PASS {len(sc)} roots: 1534 approved changes; {checked} aligned proofs; zero reserved bare groups; unique displays; no numeric IDs')
if __name__=='__main__':
    parser=argparse.ArgumentParser();mode=parser.add_mutually_exclusive_group();mode.add_argument('--inputs-only',action='store_true');mode.add_argument('--core-only',action='store_true');args=parser.parse_args()
    try:audit(args.inputs_only,args.core_only)
    except (AssertionError,KeyError,ValueError,FileNotFoundError) as exc:
        print(f'[MIRROR] FAIL {exc}',file=sys.stderr);sys.exit(1)
