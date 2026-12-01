# 逆転群の期待基本形assertion(2026-07-16 第10回監査で新設・2026-07-17 出力活性検査を追加)。
# PEJVO→PIV実効逆転群(方針書§14・ユーザー裁定=現状維持)の基本形(無印)が sidecar 上で期待どおりか検査(churn検出=fail)。
# さらに各群が【実注入出力】に現れるかで活性判定: 原本更新で語根が消える/融合形が分解され群漢字が
# 出力に出なくなると「非活性(逆転でない)」→advisory警告(§14更新の合図)。sidecarはオーファン割当を
# 残すため(fototip/fototipi=原本が fot/o/tip 分解でオーファン化)、活性判定は出力を正とする。
$ErrorActionPreference='Stop'
$dir=$PSScriptRoot
# 群漢字 => @(基本形, partner語根...)
# 2026-07-26 第27回続28(第8レンズ): 20群のうち★7群の期待基本形をPIV側→PEJVO本体側へ更新した。
#   气学 气学家 高计 肠炎 速计 乐主义 乐家 = _base_override.tsv で無印を上位層へ移した群(学術版20行のみ変化・漢字不変)。
#   残り13群は現状維持(据置理由は _base_override.tsv および方針書§14の続28項を参照)。
$groups=[ordered]@{
  '蛾'=@('mote','bombiks'); '气学家'=@('meteolog','aerolog'); '气学'=@('meteologi','aerologi')
  '气计'=@('gasmetr','aerometr','gasometr'); '高计'=@('altometr','altimetr','hipsometr'); '高测'=@('altometri','hipsometri')
  '脉炎'=@('flebit','vejnit'); '菌学'=@('mikologi','bakteriologi'); '苔植'=@('brifit','briofit')
  '胚源'=@('embrigenez','embriogenez'); '拍型'=@('fototip','fototipi'); '胃炎'=@('gastrit','stomakit')
  '乐主义'=@('optimism','hedonism'); '乐家'=@('optimist','hedonist'); '肠炎'=@('enterit','ileit')
  '色计'=@('kolormetr','kolorometr'); '神经学'=@('nervologi','neu^rologi'); '振具'=@('vibrator','oscilator')
  '渗计'=@('osmozmetr','osmozometr'); '速计'=@('rapidometr','takimetr')
}
# 2026-10-17: follow the historically approved root owner, not an obsolete
# glyph-only groupkey. Internal component IDs are part of the current key.
$side=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
foreach($row in (Import-Csv "$dir\_identifier_sidecar.tsv" -Delimiter "`t" -Encoding UTF8)){ $side.Add($row.root,$row) }
$approved=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
$manifest=Get-Content "$dir\_mirror_identifier_sync_20261017.json" -Raw -Encoding UTF8 | ConvertFrom-Json
foreach($row in $manifest.changes){ $approved.Add($row.root,$row.new_k) }
$rendered=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach($ln in [IO.File]::ReadAllLines("$dir\漢字注入_学術版_20260620.txt")){
  $lb=$ln.IndexOf([char]0x27E6);if($lb -lt 0){continue};$rb=$ln.IndexOf([char]0x27E7,$lb);if($rb -lt 0){continue}
  foreach($seg in ($ln.Substring($lb+1,$rb-$lb-1) -split '[ /\-]')){if($seg){[void]$rendered.Add($seg)}}
}
$bad=[Collections.Generic.List[string]]::new();$warn=[Collections.Generic.List[string]]::new();$activeGroups=0
foreach($oldKey in $groups.Keys){
  $owner=[string]$groups[$oldKey][0]
  $expectedKey=if($approved.ContainsKey($owner)){$approved[$owner]}else{$oldKey}
  if(-not $side.ContainsKey($owner) -or $side[$owner].groupkey -cne $expectedKey -or $side[$owner].id -cne ''){
    $bad.Add("$oldKey : approved owner $owner must remain bare in $expectedKey");continue
  }
  $base=$side[$owner]
  $activePartner=$false
  foreach($partner in @($groups[$oldKey]|Select-Object -Skip 1)){
    if($side.ContainsKey($partner)){
      $p=$side[$partner]
      if($p.groupkey -ceq $expectedKey -and $p.id -cne '' -and $rendered.Contains($p.disp)){$activePartner=$true}
    }
  }
  if($rendered.Contains($base.disp) -and $activePartner){$activeGroups++}
  else{$warn.Add("$oldKey => $expectedKey ($owner): no rendered partner in the same current group")}
}
Write-Host ("[H] 逆転群assertion: 基本形不一致={0}(0が正=churn無) / 非活性群={1}(advisory) / 活性群={2} / 既裁定owner検証={3}" -f $bad.Count,$warn.Count,$activeGroups,$groups.Count)
$bad|ForEach-Object{Write-Host ("    !!基本形変動 "+$_)}
$warn|ForEach-Object{Write-Host ("    ~非活性 "+$_)}
if($bad.Count){exit 1}else{exit 0}
