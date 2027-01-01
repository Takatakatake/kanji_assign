$ErrorActionPreference='Stop'
$dir=$PSScriptRoot
& python -B -X utf8 "$dir\_audit_mirror_identifier_sync.py" --inputs-only
if($LASTEXITCODE -ne 0){throw 'Approved mirror identifiers drifted; regeneration stopped before writing'}
# GAS「識別子付与・最終完全版」忠実移植。C(優先順位)=band_rank*1000+P(層を優先、層内はP)。閾値1.0で文字数優先。
$BR=@{ 'basic'=0;'suf'=0;'pref'=0;'prep'=0;'correl'=0;'num'=0;'func'=0;'pejvo'=1;'sci'=1;'elem'=1;'cal'=1;'rel'=1;'piv'=2;'proper'=2 }
# ★_p_work.csv の `br` 列は【死列】。実効値は常にこの $BR を band から引き直したもので、
#   列とは385行で食い違う(piv138/func55/suf48/correl45/prep32/pref26/basic26/num15)。
#   2026-07-14 に「実害ゼロ=直す必要なし」と裁定済(第28レンズ/続64で再確認)。br列を読む分析は必ず誤る。
$vowels=@('a','e','i','o','u')
function EoLetters([string]$s){ $r=New-Object System.Collections.ArrayList; for($i=0;$i -lt $s.Length;$i++){ $ch=[string]$s[$i]; if($i+1 -lt $s.Length -and $s[$i+1] -eq '^'){ $null=$r.Add($ch+'^'); $i++ } else { $null=$r.Add($ch) } }; ,$r }
function IsVowel([string]$c){ $vowels -contains $c }   # ĉ/c^/ŭ 等は子音
# extractAfterHead: 頭文字(=index0)以降の 子音列 と 全文字列
function AfterHead($L){ $cons=New-Object System.Collections.ArrayList; $all=New-Object System.Collections.ArrayList; for($i=1;$i -lt $L.Count;$i++){ $c=$L[$i]; $null=$all.Add($c); if(-not (IsVowel $c)){ $null=$cons.Add($c) } }; @{cons=$cons; all=$all} }
# findFirstDivergent: 位置(1始まり)ごとに、その位置で未出の文字を返す
function FirstDivergent($arr,$seen){ for($i=0;$i -lt $arr.Count;$i++){ $ord=$i+1; $ch=$arr[$i]; if(-not $seen.ContainsKey($ord) -or -not $seen[$ord].Contains($ch)){ return $ch } }; return $null }
function UpdateSeen($arr,$seen){ for($i=0;$i -lt $arr.Count;$i++){ $ord=$i+1; $ch=$arr[$i]; if(-not $seen.ContainsKey($ord)){ $seen[$ord]=New-Object System.Collections.Generic.HashSet[string] }; [void]$seen[$ord].Add($ch) } }

function ToHsys([string]$s){ $s -replace 'ĉ','c^' -replace 'ĝ','g^' -replace 'ĥ','h^' -replace 'ĵ','j^' -replace 'ŝ','s^' -replace 'ŭ','u^' }
# 識別子計算用に根をUnicodeへ正規化(h-system h^ と Unicode ĥ を同一字として扱い、上付き化後の id重複を防ぐ。2026-06-20)
function ToUni([string]$s){ $s -replace 'c\^','ĉ' -replace 'C\^','Ĉ' -replace 'g\^','ĝ' -replace 'G\^','Ĝ' -replace 'h\^','ĥ' -replace 'H\^','Ĥ' -replace 'j\^','ĵ' -replace 'J\^','Ĵ' -replace 's\^','ŝ' -replace 'S\^','Ŝ' -replace 'u\^','ŭ' -replace 'U\^','Ŭ' }
$ovBase=@{}; if(Test-Path "$dir\_base_override.tsv"){ Get-Content "$dir\_base_override.tsv" -Encoding UTF8 | ForEach-Object { if($_ -match '^\s*#' -or -not $_.Trim()){ return }; $p=$_ -split "`t"; if($p.Count -ge 2 -and $p[0].Trim()){ $ovBase[$p[0].Trim()]=$p[1].Trim() } } }
$rows=Import-Csv "$dir\_p_work.csv" -Encoding UTF8 | ForEach-Object {
  $rk=if($BR.ContainsKey($_.band)){$BR[$_.band]}else{1}
  [pscustomobject]@{ root=$_.root; k=$_.k; band=$_.band; F=[int]$_.F; P=[double]$_.P; C=($rk*1000.0 + [double]$_.P); L=(EoLetters (ToUni $_.root)); len=(($_.root -replace '\^','').Length) }
}
# Track the groups in the active assignment table before inserting historical seats.
$liveBareOwners=[Collections.Generic.Dictionary[string,int]]::new([StringComparer]::Ordinal)
foreach($row in $rows){ $liveBareOwners[[string]$row.k]=0 }
# Save the current membership before replaying the historical input rows.
$flowers=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_flower8_20270101.json') | ConvertFrom-Json
$flowerGroups=@{}
foreach($e in $flowers.changes){ $flowerGroups[$e.new_k]=$true }
$flowerInput=@($rows | Where-Object { $flowerGroups.ContainsKey($_.k) } | Select-Object *)
# Older labels remain available to reverse conversion. Reinsert their former
# candidates at the original input positions for GAS ordering; emit only live rows.
$retired=@{klementin=@{k='木';id='kle';band='piv';F=4;P=-1.884}}
$reservedSuffixes=@{}
$fixedIds=@{}
# Existing identifiers remain reserved for backwards reading. A compound never owns a bare group.
$independent=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_independent_singletons_followup_20261123.json') | ConvertFrom-Json
foreach($root in $independent.singletons){
  $former=$independent.changes.$root.old
  $reservedSuffixes[$former.groupkey]=@($former.id)
}
foreach($file in @('_six_assignments_followup_20261121.json', '_unci_fenikopter_followup_20261123.json', '_polen_otari_pakiderm_followup_20261123.json', '_impertinent_supermarkt_marine_followup_20261123.json', '_universitat_boac_karibu_followup_20261123.json', '_apotek_followup_20261124.json', '_banjan_koriz_knot_farmaci_eksterm_followup_20261124.json', '_kari_karton_kanin_tanka_tenis_followup_20261124.json', '_antarkt_followup_20261125.json', '_strob_miceli_bradip_followup_20261125.json', '_robur_auriculari_futbal_negund_citron_followup_20261127.json', '_dafodil_pumili_labrusk_kontralt_followup_20261128.json', '_aplaud_satelit_licen_followup_20261128.json', '_bibliotek_followup_20261128.json', '_kastane_hipermetrop_kalson_streptopeli_followup_20261128.json', '_malus_kolibr_unau_mebl_followup_20261128.json', '_gosipi_kupres_desmod_stakis_legend_followup_20261128.json', '_tazet_makaon_turbot_uter_pirus_eklezi_followup_20261128.json', '_karcin_ekv_pecaj_elektrod_followup_20261129.json', '_teleskop_pumik_and_nine_followup_20261129.json', '_centimetr_mikoriz_ding_followup_20261129.json', '_rose_bat_and_six_followup_20261129.json', '_instinkt_sfing_and_nine_followup_20261129.json', '_mushroom_assignments_followup_20261201.json', '_six_and_anticiklon_followup_20261201.json', '_veter_and_palms_followup_20261202.json', '_kalosom_cimbopogon_spalir_followup_20261203.json', '_harpal_spatang_tortrik_followup_20261205.json', '_beetles_orangutans_temperament_followup_20261205.json', '_smilodont_parlament_followup_20261205.json', '_taksodi_followup_20261205.json', '_ksestobi_followup_20261206.json', '_sorp_and_five_followup_20261206.json', '_antifraz_hemion_kulan_followup_20261206.json', '_biont_verbezen_kokcinel_izopropil_followup_20261206.json', '_geotrup_izopropil_followup_20261206.json', '_dromi_triceratop_followup_20261207.json', '_muskarden_anodont_followup_20261211.json', '_serval_pudu_ojstr_anod_followup_20261211.json', '_spat_cece_glosin_followup_20261211.json', '_vukeri_paleont_followup_20261212.json', '_holoste_onkocerk_followup_20261212.json', '_skafark_followup_20261212.json', '_deer_vine_followup_20261212.json', '_engineer_saccharide_followup_20261212.json', '_tang_anti_and_five_followup_20261212.json', '_kredit_trilobit_followup_20261213.json', '_fonograf_magnetofon_followup_20261213.json', '_megateri_telegraf_followup_20261213.json', '_latir_polikromi_followup_20261213.json', '_termometr_safran_followup_20261213.json', '_termoreguligil_insects_followup_20261213.json', '_venad_akumulator_ik_followup_20261213.json', '_glacier_ice_river_followup_20261213.json', '_sequoia_pterodactyl_followup_20261213.json', '_bonazi_grouse_and_ten_followup_20261214.json', '_metr_metri_followup_20261216.json', '_ephedra_pteraspid_followup_20261216.json', '_antheli_antistrof_followup_20261216.json', '_marsupial_kaupoks_paleozoik_followup_20261216.json', '_anticiklon_piral_and_five_followup_20261217.json', '_antifon_logi_and_animals_followup_20261217.json', '_antelope_beetle_dietik_followup_20261217.json', '_indikator_nautik_followup_20261217.json', '_particles_birds_followup_20261217.json', '_wings_birds_followup_20261218.json', '_aviation_and_birds_followup_20261219.json', '_grasses_and_animals_followup_20261219.json', '_anti_alignment_followup_20261219.json', '_particles_poaceae_followup_20261219.json', '_anaerobi_manometr_and_seven_followup_20261219.json', '_bonvol_five_followup_20261219.json', '_chemistry_ten_followup_20261219.json', '_ortografi_and_six_followup_20261220.json', '_antlion_four_20261220.json', '_rhino_six_20261220.json', '_kokolit_four_20261220.json', '_trap_two_20261220.json', '_resin_iz_20261220.json', '_pod_optics_20261220.json', '_but_simpati_20261220.json', '_seed_twelve_20261221.json', '_formi_nine_20261221.json', '_condor_20261221.json', '_raflezi_five_20261224.json', '_naft_20261224.json', '_nine_20261226.json', '_dafn_20261227.json', '_logi_seven_20261227.json', '_heir_20261227.json', '_inherit9_20261228.json', '_short16_20261228.json', '_lens17_20261228.json')){
  $approval=Get-Content -Raw -Encoding UTF8 (Join-Path $dir $file) | ConvertFrom-Json
  # Preserve approved suffixes when migrating established roots into a shared group.
  if($approval.fixed_identifier_group){
    $group=[string]$approval.fixed_identifier_group
    $ids=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    $fixedChanges=@($approval.changes)
    if($approval.retained_group_identifiers){$fixedChanges+=@($approval.retained_group_identifiers)}
    foreach($change in $fixedChanges){
      if($change.new_k -ceq $group -and $change.new_id){
        $ids.Add([string]$change.root,[string]$change.new_id)
      }
    }
    $fixedIds.Add($group,$ids)
  }
  if($approval.additional_identifier_groups){
    foreach($group in $approval.additional_identifier_groups){
      if(-not $fixedIds.ContainsKey($group)){
        $fixedIds[$group]=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
      }
      foreach($change in $approval.changes){
        if($change.new_k -ceq $group -and $change.new_id){
          $fixedIds[$group].Add([string]$change.root,[string]$change.new_id)
        }
      }
    }
  }
  # An owner may return to its own historical identifier after a later explicit adoption.
  if($approval.restored_identifiers){
    foreach($entry in $approval.restored_identifiers.PSObject.Properties){
      $former=$retired[$entry.Name]
      if(-not $former -or $former.k -cne $entry.Value.k -or $former.id -cne $entry.Value.id){
        throw "Historical identifier not held by $($entry.Name)"
      }
      $retired.Remove($entry.Name)
    }
  }
  # First restore a returning owner, then reserve the spelling it has just vacated.
  foreach($entry in $approval.retired_identifiers.PSObject.Properties){
    $retired[$entry.Name]=$entry.Value
  }
  if($approval.reserved_component_identifiers){
    foreach($entry in $approval.reserved_component_identifiers.PSObject.Properties){
      # Keep the historical multi-root group stable. Singleton compound reservations are superseded.
      if($entry.Value -notcontains ''){
        $reservedSuffixes[$entry.Name]=@($reservedSuffixes[$entry.Name] | Where-Object { $null -ne $_ }) + @($entry.Value)
      }
    }
  }
}
# Scope the active-only run to approved owners. Preserve the historical
# calculation for other members even when they share the same kanji.
$numbering=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_free114_20261229.json') | ConvertFrom-Json
$renumber=@{}
$affected=@{}
foreach($e in $numbering.changes){
  if($e.root -cin $numbering.identifier_only_roots){
    $renumber[$e.root]=$e
    $affected[$e.new_k]=$true
  }
}
if($renumber.Count -ne 81){ throw 'Unexpected active-only scope' }
# Reconstruct the previous allocation only for the historical pass.
# The active pass gives three freed wood labels to their current owners.
$woodWave=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_xyl5_20261230.json') | ConvertFrom-Json
foreach($entry in $woodWave.historical_priority_inputs.PSObject.Properties){
  if($retired.ContainsKey($entry.Name)){throw "Duplicate historical input: $($entry.Name)"}
  $retired[$entry.Name]=$entry.Value
}
foreach($change in $woodWave.changes){
  if($change.root -cnotin $woodWave.identifier_only_roots){continue}
  if($renumber.ContainsKey($change.root)){
    $prior=$renumber[$change.root]
    if($prior.new_id -cne $change.old_row.id -or $prior.new_k -cne $change.new_k){throw "Mismatched owner: $($change.root)"}
    $change.old_row.id=$prior.old_row.id
  }
  $renumber[$change.root]=$change
  $affected[$change.new_k]=$true
}
if($renumber.Count -ne 83){throw 'Unexpected wood scope'}
# Preserve previously approved identifiers for other members of 草, 木 and 学.
# Reproduce the preceding allocation before moving these three into their own groups.
$lipWave=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_lip8_20261230.json') | ConvertFrom-Json
$moved=@{}
foreach($entry in $lipWave.historical_priority_inputs.PSObject.Properties){
  $former=$entry.Value
  $row=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($row.Count -ne 1 -or $row[0].band -cne $former.band -or $row[0].F -ne $former.F){ throw "Prior priority drift: $($entry.Name)" }
  $moved[$entry.Name]=$row[0].k
  $row[0].k=$former.k
  $row[0].P=[double]$former.P
  $row[0].C=$BR[$former.band]*1000.0+$row[0].P
}
if($moved.Count -ne 3){throw 'Unexpected prior group scope'}
# Preserve the approved historical priority of cinar and saponari until the previous round is complete.
$omEight=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_om8_20261230.json') | ConvertFrom-Json
foreach ($plantRoot in @('cinar','saponari')) {
  $prior=$omEight.historical_priority_inputs.$plantRoot
  $expected=if ($plantRoot -ceq 'cinar'){'菊'}else{'皂草'}
  $plant=@($rows | Where-Object { $_.root -ceq $plantRoot })
  if($plant.Count -ne 1 -or $plant[0].k -cne $expected -or $prior.k -cne '草'){throw "Unexpected group for $plantRoot"}
  $plant[0].k=$prior.k
  $plant[0].P=[double]$prior.P
  $plant[0].C=$BR[$plant[0].band]*1000.0+$plant[0].P
}
# Keep both former groups stable before applying today's four changes.
$sapFour=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_sap4_20261230.json') | ConvertFrom-Json
foreach ($entry in $sapFour.historical_priority_inputs.PSObject.Properties) {
  $prior=$entry.Value
  $plant=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($plant.Count -ne 1 -or $plant[0].band -cne $prior.band -or $plant[0].F -ne $prior.F){throw "Prior priority drift: $($entry.Name)"}
  $plant[0].k=$prior.k
  $plant[0].P=[double]$prior.P
  $plant[0].C=$BR[$plant[0].band]*1000.0+$plant[0].P
}
# Replay the pre-migration priority inputs before changing the approved six owners.
$memSix=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_mem6_20261230.json') | ConvertFrom-Json
foreach ($entry in $memSix.historical_priority_inputs.PSObject.Properties) {
  $prior=$entry.Value
  $subject=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($subject.Count -ne 1 -or $subject[0].band -cne $prior.band -or $subject[0].F -ne $prior.F){throw "Prior priority drift: $($entry.Name)"}
  $subject[0].k=$prior.k
  $subject[0].P=[double]$prior.P
  $subject[0].C=$BR[$subject[0].band]*1000.0+$subject[0].P
}
# Replay the pre-migration priority inputs before changing the redstart.
$fenOne=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_fen1_20261230.json') | ConvertFrom-Json
foreach ($entry in $fenOne.historical_priority_inputs.PSObject.Properties) {
  $prior=$entry.Value
  $subject=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($subject.Count -ne 1 -or $subject[0].band -cne $prior.band -or $subject[0].F -ne $prior.F){throw "Prior priority drift: $($entry.Name)"}
  $subject[0].k=$prior.k
  $subject[0].P=[double]$prior.P
  $subject[0].C=$BR[$subject[0].band]*1000.0+$subject[0].P
}
# Reconstruct the two prior memberships before applying the six approved changes.
$tetSix=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_tet6_20261230.json') | ConvertFrom-Json
foreach ($entry in $tetSix.historical_priority_inputs.PSObject.Properties) {
  $prior=$entry.Value
  $subject=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($subject.Count -ne 1 -or $subject[0].band -cne $prior.band -or $subject[0].F -ne $prior.F){throw "Prior priority drift: $($entry.Name)"}
  $subject[0].k=$prior.k
  $subject[0].P=[double]$prior.P
  $subject[0].C=$BR[$subject[0].band]*1000.0+$subject[0].P
}
foreach ($entry in $flowers.historical_priority_inputs.PSObject.Properties) {
  $prior=$entry.Value
  $subject=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($subject.Count -ne 1 -or $subject[0].band -cne $prior.band -or $subject[0].F -ne $prior.F){throw "Prior priority drift: $($entry.Name)"}
  $subject[0].k=$prior.k
  $subject[0].P=[double]$prior.P
  $subject[0].C=$BR[$subject[0].band]*1000.0+$subject[0].P
}
# Replay interpol in its former group solely to verify the historical calculation.
$interThree=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_inter3_20270102.json') | ConvertFrom-Json
foreach ($entry in $interThree.historical_priority_inputs.PSObject.Properties) {
  $prior=$entry.Value
  $subject=@($rows | Where-Object { $_.root -ceq $entry.Name })
  if($subject.Count -ne 1 -or $subject[0].band -cne $prior.band -or $subject[0].F -ne $prior.F){throw "Prior priority drift: $($entry.Name)"}
  $subject[0].k=$prior.k
  $subject[0].P=[double]$prior.P
  $subject[0].C=$BR[$subject[0].band]*1000.0+$subject[0].P
}
$liveInput=$rows
foreach($pass in @('historical','previous','flowers')){
  if($pass -eq 'flowers'){
    # Run the original algorithm on current roots without reservations or fixed suffixes.
    $rows=$flowerInput
    $reservedSuffixes=@{}
    $retired=@{}
    $fixedIds=@{}
  } elseif($pass -eq 'previous'){
    $rows=@($liveInput | Where-Object { $affected.ContainsKey($_.k) })
    $reservedSuffixes=@{}
    $retired=@{}
  }
$rows=@(foreach($row in $rows){
  if($retired.ContainsKey($row.root)){
    $former=$retired[$row.root]
    [pscustomobject]@{root=$row.root;k=$former.k;band=$former.band;F=$former.F;P=$former.P;C=($BR[$former.band]*1000.0+$former.P);L=$row.L;len=$row.len;retiredId=$former.id}
  }
  $row
})
$out=New-Object System.Collections.ArrayList
foreach($grp in ($rows | Group-Object k)){
  # A group with only retired rows has no live output or owner.
  if(-not $liveBareOwners.ContainsKey([string]$grp.Name)){ continue }
  $G=@($grp.Group)
  if($G.Count -eq 1){ $null=$out.Add([pscustomobject]@{root=$G[0].root;k=$G[0].k;id='';band=$G[0].band;F=$G[0].F}); continue }
  # --- 安定挿入ソート(GAS比較器: pd<=1.0なら文字数, それ以外C) ---
  $a=New-Object System.Collections.ArrayList; foreach($x in $G){ [void]$a.Add($x) }
  for($i=1;$i -lt $a.Count;$i++){ $key=$a[$i]; $j=$i-1
    while($j -ge 0){ $x=$a[$j]; $pd=[math]::Abs($x.C-$key.C); $c=0
      if($pd -le 1.0){ if($x.len -ne $key.len){ $c=$x.len-$key.len } else { $c=[math]::Sign($x.C-$key.C) } } else { $c=[math]::Sign($x.C-$key.C) }
      if($c -gt 0){ $a[$j+1]=$a[$j]; $j-- } else { break } }
    $a[$j+1]=$key }
  # --- base上書き(_base_override.tsv): 指定語根を先頭(基本形)へ ---
  if($ovBase.ContainsKey($grp.Name)){ $ovr=$ovBase[$grp.Name]; $ovrH=ToHsys $ovr; $idx=-1
    for($t=0;$t -lt $a.Count;$t++){ $rt=$a[$t].root; if($rt -eq $ovr -or (ToHsys $rt) -eq $ovrH){ $idx=$t; break } }
    if($idx -ge 0){ $item=$a[$idx]; $a.RemoveAt($idx); $a.Insert(0,$item) } else { Write-Host ("  [override未適用] 群"+$grp.Name+" に語根 "+$ovr+" 無し") } }
  # --- processedRows: head/cons/all、sortedIndex ---
  $proc=@(); for($si=0;$si -lt $a.Count;$si++){ $L=$a[$si].L; $ah=AfterHead $L; $proc += [pscustomobject]@{ row=$a[$si]; sortedIndex=$si; head=$L[0]; cons=$ah.cons; all=$ah.all; id=$null } }
  # --- 頭文字でグループ化(出現順保持) ---
  $headOrder=New-Object System.Collections.ArrayList; $headGroups=@{}
  $groupIds=$fixedIds[$grp.Name]
  $claimedIds=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
  foreach($p in $proc){
    if($groupIds -and $groupIds.ContainsKey($p.row.root)){
      $id=$groupIds[$p.row.root]
      if($p.sortedIndex -eq 0 -or $reservedSuffixes[$grp.Name] -contains $id -or -not $claimedIds.Add($id)){
        throw "Conflicting approved identifier: $($grp.Name) $($p.row.root) $id"
      }
      $p.id=$id
      continue
    }
    if(-not $headGroups.ContainsKey($p.head)){ $headGroups[$p.head]=New-Object System.Collections.ArrayList; [void]$headOrder.Add($p.head) }; [void]$headGroups[$p.head].Add($p) }
  # --- 識別子安定化(2026-07-11): 同頭文字群内で新規(P>=5=隙間充填)は既存(P<5)に識別子を譲る(既存上付きの互換保持)。基本形(sortedIndex0)は先頭固定=base選定(C順)は不変。安定並べ替え(class内はC順保持)。
  foreach($h in $headOrder){ $lst=@($headGroups[$h]); if($lst.Count -le 1){ continue }
    $baseM=@(); $exist=@(); $newM=@()
    foreach($p in $lst){ if($p.sortedIndex -eq 0){ $baseM+=$p } elseif([double]$p.row.P -ge 5){ $newM+=$p } else { $exist+=$p } }
    $re=New-Object System.Collections.ArrayList; foreach($p in (@($baseM)+@($exist)+@($newM))){ [void]$re.Add($p) }
    $headGroups[$h]=$re }
  $used=New-Object System.Collections.Generic.HashSet[string]
  # Component sequences in older texts can already occupy whole-root spellings.
  foreach($id in $claimedIds){ [void]$used.Add($id) }
  foreach($reservedId in $reservedSuffixes[$grp.Name]){ [void]$used.Add($reservedId) }
  foreach($h in $headOrder){ $shr=$headGroups[$h]
    if($shr.Count -eq 1){ $p=$shr[0]; $idf=if($p.sortedIndex -eq 0){''}else{$h}
      # A component spelling may occupy the single initial. Use the existing GAS consonant-first order.
      if($idf -and $used.Contains($idf)){
        foreach($letter in (@($p.cons)+@($p.all))){
          $componentId="$h$letter"
          if(-not $used.Contains($componentId)){ $idf=$componentId; break }
        }
      }
      if($idf -and $used.Contains($idf)){ throw ("[識別子=数字禁止] 単独頭文字群の頭文字idが衝突: 漢字="+$grp.Name+" 語根="+$p.row.root+" id="+$idf+" — 設計上到達不能。到達したら要調査(数字添字は絶対に付与しない=エラー停止)") }
      $p.id=$idf; if($idf){[void]$used.Add($idf)} }
    else { $seenC=@{}; $seenA=@{}
      foreach($p in $shr){ $idf=''
        if($p.sortedIndex -eq 0){ $idf='' }
        elseif($p -eq $shr[0] -and -not $claimedIds.Contains($h)){ $idf=$h }
        else { $cd=FirstDivergent $p.cons $seenC
          if($cd){ $idf="$h$cd" } else { $ad=FirstDivergent $p.all $seenA
            if($ad){ $idf="$h$ad" } else { $fa=if($p.all.Count -gt 0){$p.all[0]}elseif($p.cons.Count -gt 0){$p.cons[0]}else{''}; $idf="$h$fa" } }   # 頭文字共有→必ず付す(青 ao→ao)
          if($used.Contains($idf)){   # §6a: 衝突→数字でなく別文字(子音列→全文字列で最初の未使用)
            $alt=$null; foreach($cc in (@($p.cons)+@($p.all))){ if(-not $used.Contains("$h$cc")){ $alt="$h$cc"; break } }
            if($alt){ $idf=$alt } else {
              # 2文字idが枯渇(巨大群=生物属§4.6救済等)→ 頭+語根後続文字の漸進プレフィックスで一意化(数字回避・全语根は別綴りゆえ必ず一意化)
              $cand=$h; for($z=0;$z -lt $p.all.Count;$z++){ $cand=$cand+[string]$p.all[$z]; if(-not $used.Contains($cand)){ break } }
              if($used.Contains($cand)){ throw ("[識別子=数字禁止] 漸進プレフィックス枯渇(綴り前方一致の入れ子語根): 漢字="+$grp.Name+" 語根="+$p.row.root+" cand="+$cand+" — 数字添字は絶対に付与しない。要: 当該群の入れ子語根の処理順見直し(エラー停止)") }   # 綴りが尽きる極稀ケース=数字を出さずエラー停止
              $idf=$cand } } }
        $p.id=$idf; if($idf){[void]$used.Add($idf)}
        UpdateSeen $p.cons $seenC; UpdateSeen $p.all $seenA } }
  }
  foreach($p in $proc){
    if($p.row.PSObject.Properties['retiredId']){
      if($p.id -cne $p.row.retiredId){throw "Retired identifier drift: $($p.row.root) $($p.row.k) / $($p.row.retiredId)"}
      continue
    }
    $null=$out.Add([pscustomobject]@{root=$p.row.root;k=$p.row.k;id=$p.id;band=$p.row.band;F=$p.row.F}) }
}
  if($pass -eq 'historical'){$history=$out}
  if($pass -eq 'previous'){$previousActive=$out}
}
$flowerByRoot=@{}
foreach($r in $out){$flowerByRoot[$r.root]=$r}
$activeByRoot=@{}
foreach($r in $previousActive){$activeByRoot[$r.root]=$r}
$applied=0
foreach($r in $history){
  if(-not $renumber.ContainsKey($r.root)){continue}
  $e=$renumber[$r.root]
  $a=$activeByRoot[$r.root]
  if($r.k -cne $e.new_k -or $r.id -cne $e.old_row.id -or $a.id -cne $e.new_id){throw "Recheck approved active allocation: $($r.root)"}
  $r.id=$a.id
  $applied++
}
if($applied -ne $renumber.Count){throw 'Missing approved active owner'}
$out=$history
# Only six suffixes were shortened in this release. Preserve all other active owners.
$shortWave=Get-Content -Raw -Encoding UTF8 (Join-Path $dir '_fag29_20261229.json') | ConvertFrom-Json
$shortened=0
foreach($change in $shortWave.changes){
  if($change.root -cnotin $shortWave.identifier_only_roots){continue}
  $owner=@($out | Where-Object {$_.root -ceq $change.root})
  if($owner.Count -ne 1 -or $owner[0].k -cne $change.new_k -or $owner[0].id -cnotin @($change.old_row.id,$change.new_id)){ throw "Recheck owner: $($change.root)" }
  if(@($out | Where-Object { $_.k -ceq $change.new_k -and $_.id -ceq $change.new_id -and $_.root -cne $change.root }).Count){ throw "Occupied identifier: $($change.root)" }
  $owner[0].id=$change.new_id
  $shortened++
}
if($shortened -ne 6){throw 'Unexpected shortening scope'}
foreach($entry in $moved.GetEnumerator()){
  $owner=@($out | Where-Object { $_.root -ceq $entry.Key })
  $prior=$lipWave.historical_priority_inputs.($entry.Key)
  if($owner.Count -ne 1 -or $owner[0].k -cne $prior.k -or $owner[0].id -cne $prior.id){ throw "Prior owner drift: $($entry.Key)" }
  if(@($out | Where-Object { $_.k -ceq $entry.Value }).Count){ throw "Occupied compound: $($entry.Value)" }
  $owner[0].k=$entry.Value
  $owner[0].id=''
}
# Reuse released labels in order. No other owner in these groups may move.
$liveByRoot=@{}
$usedByGroup=@{'草'=@{};'菊'=@{};'皂草'=@{}}
foreach($r in $out){
  if(-not $usedByGroup.ContainsKey($r.k)){continue}
  $liveByRoot[$r.root]=$r
  $usedByGroup[$r.k].Add([string]$r.id,$r.root)
}
$appliedEight=0
foreach($e in $omEight.changes){
  if($e.new_k -cnotin @('草','菊','皂草')){continue}
  $r=$liveByRoot[$e.root]
  if(-not $r -or $r.k -cne $e.old_k -or $r.id -cne $e.old_row.id){throw "Prior owner drift: $($e.root)"}
  if($usedByGroup[$e.new_k].ContainsKey($e.new_id)){throw "Occupied identifier: $($e.new_disp)"}
  $usedByGroup[$r.k].Remove($r.id)
  $usedByGroup[$e.new_k].Add($e.new_id,$e.root)
  $r.k=$e.new_k
  $r.id=$e.new_id
  $appliedEight++
}
if($appliedEight -ne 6){throw 'Unexpected plant scope'}
# Move only the four approved rows. A released suffix may be reused.
$liveByRoot=@{}
$usedByGroup=@{'草'=@{};'木'=@{};'鱼'=@{};'皂树'=@{};'剑鱼'=@{}}
foreach($r in $out){
  if(-not $usedByGroup.ContainsKey($r.k)){continue}
  $liveByRoot[$r.root]=$r
  $usedByGroup[$r.k].Add([string]$r.id,$r.root)
}
if($sapFour.changes.Count -ne 4){throw 'Unexpected change count'}
foreach($e in $sapFour.changes){
  $r=$liveByRoot[$e.root]
  if(-not $r -or $r.k -cne $e.old_k -or $r.id -cne $e.old_row.id){throw "Prior owner drift: $($e.root)"}
  if($usedByGroup[$e.new_k].ContainsKey($e.new_id)){throw "Occupied identifier: $($e.new_disp)"}
  $usedByGroup[$r.k].Remove($r.id)
  $usedByGroup[$e.new_k].Add($e.new_id,$e.root)
  $r.k=$e.new_k
  $r.id=$e.new_id
}
# Release permeabl and menisperm before assigning their former labels to perfor and melampir.
$liveByRoot=@{}
$usedByGroup=@{'草'=@{};'穿'=@{};'透'=@{};'石ᴸᵀ种ˢᴿ'=@{};'月种ˢᴿ'=@{}}
foreach($r in $out){
  if(-not $usedByGroup.ContainsKey($r.k)){continue}
  $liveByRoot[$r.root]=$r
  $usedByGroup[$r.k].Add([string]$r.id,$r.root)
}
if($memSix.changes.Count -ne 6){throw 'Unexpected change count'}
foreach($e in $memSix.changes){
  $r=$liveByRoot[$e.root]
  if(-not $r -or $r.k -cne $e.old_k -or $r.id -cne $e.old_row.id){throw "Prior owner drift: $($e.root)"}
  if($usedByGroup[$e.new_k].ContainsKey($e.new_id)){throw "Occupied identifier: $($e.new_disp)"}
  $usedByGroup[$r.k].Remove($r.id)
  $usedByGroup[$e.new_k].Add($e.new_id,$e.root)
  $r.k=$e.new_k
  $r.id=$e.new_id
}
# Use the existing unmarked displays for red and tail in the new spelling.
if($fenOne.changes.Count -ne 1){throw 'Unexpected change count'}
$redstart=$fenOne.changes[0]
$r=@($out | Where-Object { $_.root -ceq 'fenikur' })
if($r.Count -ne 1 -or $r[0].k -cne $redstart.old_k -or $r[0].id -cne $redstart.old_row.id){throw 'Prior owner drift: fenikur'}
if($redstart.new_id -cne '' -or $redstart.new_k -cne '红尾'){throw 'Unexpected redstart label'}
$r[0].k=$redstart.new_k
$r[0].id=$redstart.new_id
# Transfer kk only after krokiz has released it. Keep every other label outside the six approved rows.
$liveByRoot=@{}
$usedByGroup=@{'草'=@{};'木'=@{};'四ᵀᴬ角ᴳ'=@{};'黄木ᴷ'=@{}}
foreach($r in $out){
  if(-not $usedByGroup.ContainsKey($r.k)){continue}
  $liveByRoot[$r.root]=$r
  $usedByGroup[$r.k].Add([string]$r.id,$r.root)
}
if($tetSix.changes.Count -ne 6){throw 'Unexpected change count'}
foreach($e in ($tetSix.changes | Sort-Object { $_.root -ceq 'kalitrik' })){
  $r=$liveByRoot[$e.root]
  if(-not $r -or $r.k -cne $e.old_k -or $r.id -cne $e.old_row.id){throw "Prior owner drift: $($e.root)"}
  if($usedByGroup[$e.new_k].ContainsKey($e.new_id)){throw "Occupied identifier: $($e.new_disp)"}
  $usedByGroup[$r.k].Remove($r.id)
  $usedByGroup[$e.new_k].Add($e.new_id,$e.root)
  $r.k=$e.new_k
  $r.id=$e.new_id
}
# Use only the eight approved results of the live calculation. Check the prior
# spelling and ensure the new label is free before changing each row.
if($flowers.changes.Count -ne 8){throw 'Unexpected daylily release scope'}
foreach($e in $flowers.changes){
  $a=$flowerByRoot[$e.root]
  if(-not $a -or $a.k -cne $e.new_k -or $a.id -cne $e.new_id){throw "Recheck live identifier for $($e.root)"}
  $prior=@($out | Where-Object { $_.root -ceq $e.root })
  if($prior.Count -ne 1 -or $prior[0].k -cne $e.old_k -or $prior[0].id -cne $e.old_row.id){throw "Prior owner drift: $($e.root)"}
  if(@($out | Where-Object { $_.k -ceq $a.k -and $_.id -ceq $a.id }).Count){throw "Occupied identifier: $($e.new_disp)"}
  $prior[0].k=$a.k
  $prior[0].id=$a.id
}
# The three composed forms inherit the marks of their constituents.
if($interThree.changes.Count -ne 3){throw 'Unexpected composition scope'}
foreach($e in $interThree.changes){
  $item=@($out | Where-Object { $_.root -ceq $e.root })
  if($item.Count -ne 1 -or $e.new_id){throw "Unexpected label: $($e.root)"}
  if($e.root -ceq 'interpol'){
    if($item[0].k -cne $e.old_k -or $item[0].id -cne $e.old_row.id){throw "Prior identifier drift: $($e.root)"}
    $item[0].k=$e.new_k
    $item[0].id=''
  }
  if($item[0].k -cne $e.new_k -or $item[0].id -or @($out | Where-Object { $_.k -ceq $e.new_k }).Count -ne 1){throw "Check composition: $($e.root)"}
}
# The unmarked display always belongs to exactly one independent root.
# Check emitted rows after retired rows have been removed, before touching the output file.
foreach($assigned in $out){
  $key=[string]$assigned.k
  if(-not $liveBareOwners.ContainsKey($key)){ throw "Identifier output has no active group: $key" }
  if([string]::IsNullOrEmpty([string]$assigned.id)){ $liveBareOwners[$key]++ }
}
foreach($entry in $liveBareOwners.GetEnumerator()){
  if($entry.Value -ne 1){ throw "Expected exactly one unmarked live root: $($entry.Key) ($($entry.Value) owners)" }
}
$out | Export-Csv "$dir\_gas_identifier_out.csv" -Encoding UTF8 -NoTypeInformation
$dup=0; $out|Group-Object k|ForEach-Object{ ($_.Group|Group-Object id|Where-Object{$_.Count -gt 1 -and $_.Name -ne ''})|ForEach-Object{$dup++} }
$num=@($out|Where-Object{$_.id -match '\d'}).Count
Write-Host ("GAS移植 {0}行 / id重複 {1} / 数字id {2}" -f $out.Count,$dup,$num)

if($dup -ne 0 -or $num -ne 0){throw "Duplicate or numeric identifiers"}
