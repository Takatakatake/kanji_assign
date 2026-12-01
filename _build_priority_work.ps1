[CmdletBinding()]
param(
  [string]$InputPath = '',
  [string]$OutputPath = '',
  [string]$BandDecisionPath = '',
  [string]$ManualReviewPath = '',
  [string]$RootAdditionPath = '',
  [string]$CsvPath = '',
  [string]$LearnerPath = '',
  [string]$AcademicPath = '',
  [string]$BandReviewPath = '',
  [string]$DiffPath = '',
  [double]$UnifiedWeight = 0.01
)

$ErrorActionPreference='Stop'
$dir=$PSScriptRoot
$inv=[Globalization.CultureInfo]::InvariantCulture
$srcDir=Join-Path $dir '20_PEJVO語彙リスト_原本・生成版_2024-2026'
if(-not $InputPath){ $InputPath=Join-Path $dir '_p_work.csv' }
if(-not $OutputPath){ $OutputPath=Join-Path $dir '_p_work.next.csv' }
if(-not $BandDecisionPath){ $BandDecisionPath=Join-Path $dir '_priority_band_decisions.tsv' }
if(-not $ManualReviewPath){ $ManualReviewPath=Join-Path $dir '_priority_manual_review_20260712.tsv' }
if(-not $RootAdditionPath){ $RootAdditionPath=Join-Path $dir '_priority_root_additions_20260712.tsv' }
if(-not $CsvPath){ $CsvPath=Join-Path $dir '30_重要語彙CSV_日中対照_2890語\2890 Gravaj Esperantaj Vortoj kun Signifoj en la Japana, Ĉina.csv' }
if(-not $LearnerPath){ $LearnerPath=Join-Path $srcDir '世界语全部单词_大约44100个(原pejvo.txt)_学習者版_utf8_20260416.txt' }
if(-not $AcademicPath){ $AcademicPath=Join-Path $srcDir '世界语全部单词_大约44100个(原pejvo.txt)_学術版_utf8_20260416.txt' }
if(-not $BandReviewPath){ $BandReviewPath=Join-Path $dir '_priority_band_review.tsv' }
if(-not $DiffPath){ $DiffPath=Join-Path $dir '_priority_work_diff.tsv' }

$canonical=[IO.Path]::GetFullPath((Join-Path $dir '_p_work.csv'))
if([IO.Path]::GetFullPath($OutputPath) -eq $canonical){ throw 'canonical _p_work.csv への直接上書きは禁止です。.next.csv を指定してください。' }
foreach($p in @($InputPath,$BandDecisionPath,$ManualReviewPath,$RootAdditionPath,$CsvPath,$LearnerPath,$AcademicPath)){
  if(-not (Test-Path -LiteralPath $p)){ throw "入力がありません: $p" }
}

function To-Hsys([string]$s){
  $s -replace 'ĉ','c^' -replace 'Ĉ','C^' -replace 'ĝ','g^' -replace 'Ĝ','G^' -replace 'ĥ','h^' -replace 'Ĥ','H^' -replace 'ĵ','j^' -replace 'Ĵ','J^' -replace 'ŝ','s^' -replace 'Ŝ','S^' -replace 'ŭ','u^' -replace 'Ŭ','U^'
}
function Parse-Double([object]$value,[string]$label){
  $v=0.0
  if(-not [double]::TryParse([string]$value,[Globalization.NumberStyles]::Float,$inv,[ref]$v)){ throw "数値を解釈できません: $label=$value" }
  $v
}
function Band-Family([string]$band){
  if($band -in @('suf','pref','prep','correl','num','func')){ return 'functional' }
  if($band -eq 'basic'){ return 'basic' }
  if($band -in @('pejvo','sci','elem','cal','rel')){ return 'pejvo' }
  if($band -in @('piv','proper')){ return 'piv' }
  $band
}
function Ensure-Parent([string]$path){
  $parent=Split-Path -Parent $path
  if($parent -and -not (Test-Path -LiteralPath $parent)){ New-Item -ItemType Directory -Path $parent | Out-Null }
}

$allInputRows=@(Import-Csv -LiteralPath $InputPath -Encoding UTF8)
$additionRows=@(Import-Csv -LiteralPath $RootAdditionPath -Delimiter "`t" -Encoding UTF8)
$existingInputNorm=New-Object System.Collections.Generic.HashSet[string] ([StringComparer]::Ordinal)
foreach($row in $allInputRows){ [void]$existingInputNorm.Add((To-Hsys ([string]$row.root))) }
# Optional explicit P=5 reservation for a newly approved root. Empty cells retain
# historical formula behavior; both cold addition and later regeneration honor it.
$additionPriority=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
foreach($a in $additionRows){
  if(-not [string]::IsNullOrWhiteSpace([string]$a.P_override)){
    $norm=To-Hsys ([string]$a.root)
    $fixedP=Parse-Double $a.P_override "$($a.root) P_override"
    if($fixedP -ne 5.0 -or $additionPriority.ContainsKey($norm)){throw "Invalid root-addition P=5 reservation: $($a.root)"}
    $additionPriority[$norm]=$fixedP
  }
}
$additionApplied=0
foreach($a in $additionRows){
  $norm=To-Hsys ([string]$a.root)
  if($existingInputNorm.Contains($norm)){
    $existing=@($allInputRows|Where-Object{(To-Hsys ([string]$_.root)) -eq $norm})
    if($existing.Count -ne 1 -or [string]$existing[0].k -ne [string]$a.kanji){ throw "追加語根の既存行が裁定と不一致: $($a.root)" }
    continue
  }
  $F=[int]$a.F; $E=Parse-Double $a.E "$($a.root) E"; $D=Parse-Double $a.D "$($a.root) D"
  $pBase=-[math]::Log($F+1.0)-0.3*$E+0.1*$D
  $rank=if($a.band -in @('basic','suf','pref','prep','correl','num','func')){0}elseif($a.band -in @('pejvo','sci','elem','cal','rel')){1}else{2}
  $allInputRows+=,[pscustomobject][ordered]@{
    root=$a.root;k=$a.kanji;band=$a.band;br=$rank;F=$F;st=$a.st;lat=$a.lat;E=$a.E;D=$a.D
    Unified_Level='';F_observed=$F;F_delta=0;P_base=$pBase.ToString('0.000000',$inv);P_unified='0.000000'
    P_total=$pBase.ToString('0.000000',$inv);P=$pBase.ToString('0.000000',$inv);P_original=$pBase.ToString('0.000000',$inv)
    band_original=$a.band;priority_evidence=('root-addition:'+$a.evidence);priority_status='root_addition_seed'
  }
  [void]$existingInputNorm.Add($norm); $additionApplied++
}
if($allInputRows.Count -lt 8000){ throw "_p_work 行数異常: 8000未満 actual=$($allInputRows.Count)" }
$manualRows=@(Import-Csv -LiteralPath $ManualReviewPath -Delimiter "`t" -Encoding UTF8)
$removeRows=@($manualRows|Where-Object{$_.decision -eq 'remove_stale'})
if($removeRows.Count -ne 35){ throw "remove_stale決定数異常: expected=35 actual=$($removeRows.Count)" }
$removeByNorm=@{}
foreach($d in $removeRows){
  $norm=To-Hsys ([string]$d.root)
  if($removeByNorm.ContainsKey($norm)){ throw "remove_stale重複: $($d.root)" }
  $removeByNorm[$norm]=$d
}
$presentRemoveCount=@($allInputRows|Where-Object{$removeByNorm.ContainsKey((To-Hsys ([string]$_.root)))}).Count
$inputRows=@($allInputRows|Where-Object{-not $removeByNorm.ContainsKey((To-Hsys ([string]$_.root)))})
if($inputRows.Count -ne $allInputRows.Count-$presentRemoveCount){ throw "remove_stale適用後行数異常" }

$rootByNorm=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
$observed=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
$firstPejvo=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
$firstPiv=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
foreach($row in $inputRows){
  $norm=To-Hsys ([string]$row.root)
  if($rootByNorm.ContainsKey($norm)){ throw "正規化後の語根重複: $norm" }
  $rootByNorm[$norm]=[string]$row.root
  $observed[[string]$row.root]=New-Object 'System.Collections.Generic.HashSet[int]'
}

# compact head -> learner/academic双方の分節。行番号は共通なのでFはHashSetでunionする。
$headIndex=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
foreach($source in @(
  [pscustomobject]@{version='learner';path=$LearnerPath},
  [pscustomobject]@{version='academic';path=$AcademicPath}
)){
  $lineNo=0
  foreach($line in [IO.File]::ReadLines($source.path,[Text.Encoding]::UTF8)){
    $lineNo++
    $colon=$line.IndexOf(':')
    $head=if($colon -ge 0){$line.Substring(0,$colon)}else{$line}
    $headNorm=To-Hsys $head
    $tokens=@($headNorm -split '[/\s-]+' | Where-Object { $_ })
    foreach($token in $tokens){
      if(-not $rootByNorm.ContainsKey($token)){ continue }
      $root=$rootByNorm[$token]
      [void]$observed[$root].Add($lineNo)
      if($lineNo -le 44104){
        if(-not $firstPejvo.ContainsKey($root) -or $lineNo -lt $firstPejvo[$root]){ $firstPejvo[$root]=$lineNo }
      } else {
        if(-not $firstPiv.ContainsKey($root) -or $lineNo -lt $firstPiv[$root]){ $firstPiv[$root]=$lineNo }
      }
    }
    $compact=$headNorm -replace '/',''
    if(-not $headIndex.ContainsKey($compact)){ $headIndex[$compact]=New-Object System.Collections.ArrayList }
    [void]$headIndex[$compact].Add([pscustomobject]@{version=$source.version;line=$lineNo;head=$headNorm;tokens=$tokens})
  }
  if($lineNo -ne 62313){ throw "$($source.version) 行数異常: expected=62313 actual=$lineNo" }
}

# RFC CSVとして読んだ後にだけ、Esperanto欄内のカンマ代替形を分ける。
$csvRows=@(Import-Csv -LiteralPath $CsvPath -Encoding UTF8)
if($csvRows.Count -ne 2890){ throw "CSV行数異常: expected=2890 actual=$($csvRows.Count)" }
$levelByRoot=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
$csvEvidence=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
$unmatched=New-Object System.Collections.ArrayList
$csvDataIndex=0
foreach($csvRow in $csvRows){
  $csvDataIndex++
  $csvLine=$csvDataIndex+1
  $u=Parse-Double $csvRow.Unified_Level "CSV:$csvLine Unified_Level"
  $matchedRow=$false
  foreach($rawTerm in ([string]$csvRow.Esperanto -split ',')){
    $term=$rawTerm.Trim()
    $norm=To-Hsys $term
    $compact=$norm -replace '/',''
    if($term -eq 'de/teni (sin)'){ $compact='deteni sin' }
    $entries=if($headIndex.ContainsKey($compact)){@($headIndex[$compact])}else{@()}
    # 見出し自体が解決でき、ただし全分節が方針上未対応の場合もCSV行は解決済みとする。
    if($entries.Count -gt 0){ $matchedRow=$true }
    foreach($entry in $entries){
      foreach($token in $entry.tokens){
        if(-not $rootByNorm.ContainsKey($token)){ continue }
        $root=$rootByNorm[$token]
        if(-not $levelByRoot.ContainsKey($root) -or $u -lt $levelByRoot[$root]){ $levelByRoot[$root]=$u }
        if(-not $csvEvidence.ContainsKey($root)){ $csvEvidence[$root]=New-Object 'System.Collections.Generic.HashSet[int]' }
        [void]$csvEvidence[$root].Add($csvLine)
        $matchedRow=$true
      }
    }
    # CSVだけにある接尾辞表記(-adi/-ado/-ebla等)を正規の語根へ解決。
    if($entries.Count -eq 0 -and $norm.StartsWith('-')){
      $stem=$norm.Trim('-')
      $candidates=@($stem)
      if($stem.Length -gt 1 -and $stem[$stem.Length-1] -in @('a','i','o')){ $candidates+=,$stem.Substring(0,$stem.Length-1) }
      foreach($candidate in $candidates){
        if(-not $rootByNorm.ContainsKey($candidate)){ continue }
        $root=$rootByNorm[$candidate]
        if(-not $levelByRoot.ContainsKey($root) -or $u -lt $levelByRoot[$root]){ $levelByRoot[$root]=$u }
        if(-not $csvEvidence.ContainsKey($root)){ $csvEvidence[$root]=New-Object 'System.Collections.Generic.HashSet[int]' }
        [void]$csvEvidence[$root].Add($csvLine)
        $matchedRow=$true
        break
      }
    }
  }
  if(-not $matchedRow -and [string]$csvRow.Esperanto -ne 'Islamo'){ [void]$unmatched.Add("$csvLine`t$($csvRow.Esperanto)") }
}
if($unmatched.Count -gt 0){ throw ("許可されていないCSV未解決:`n"+($unmatched -join "`n")) }

$decisionRows=@(Import-Csv -LiteralPath $BandDecisionPath -Delimiter "`t" -Encoding UTF8)
$applyDecisions=New-Object System.Collections.ArrayList
foreach($d in @($decisionRows|Where-Object{$_.status -eq 'apply'})){ [void]$applyDecisions.Add($d) }
foreach($d in @($manualRows|Where-Object{$_.decision -eq 'apply_band'})){
  [void]$applyDecisions.Add([pscustomobject]@{root=$d.root;from_band=$d.current_band;target_band=$d.candidate_band;status='apply';evidence=('manual151:'+$d.evidence);note=$d.note})
}
if($applyDecisions.Count -ne 170){ throw "band決定数異常: expected=170 actual=$($applyDecisions.Count)" }
$decisionByNorm=New-Object System.Collections.Hashtable ([StringComparer]::Ordinal)
foreach($d in $applyDecisions){
  $norm=To-Hsys ([string]$d.root)
  if($decisionByNorm.ContainsKey($norm)){ throw "band決定重複: $($d.root)" }
  if(-not $rootByNorm.ContainsKey($norm)){ throw "band決定の語根が_p_workにありません: $($d.root)" }
  $decisionByNorm[$norm]=$d
}

$br=@{'basic'=0;'suf'=0;'pref'=0;'prep'=0;'correl'=0;'num'=0;'func'=0;'pejvo'=1;'sci'=1;'elem'=1;'cal'=1;'rel'=1;'piv'=2;'proper'=2}
$nextRows=New-Object System.Collections.ArrayList
$diffRows=New-Object System.Collections.ArrayList
foreach($row in $inputRows){
  $root=[string]$row.root
  $rootNorm=To-Hsys $root
  $oldBand=[string]$row.band
  $newBand=$oldBand
  $evidence='formula:current_F'
  $status='recalculated'
  if($decisionByNorm.ContainsKey($rootNorm)){
    $d=$decisionByNorm[$rootNorm]
    if($oldBand -ne [string]$d.from_band -and $oldBand -ne [string]$d.target_band){ throw "band決定のfrom/target不一致: root=$root from=$($d.from_band) target=$($d.target_band) actual=$oldBand" }
    $newBand=[string]$d.target_band
    $evidence="band-decision:$($d.evidence)"
    $status=if($oldBand -eq [string]$d.target_band){'band_already_applied'}else{'band_applied'}
  }
  $F=[int]$row.F
  $FObserved=$observed[$root].Count
  $E=Parse-Double $row.E "$root E"
  $D=Parse-Double $row.D "$root D"
  $pBase=-[math]::Log($F+1.0)-0.3*$E+0.1*$D
  $pUnified=0.0
  $uText=''
  if($newBand -eq 'basic' -and $levelByRoot.ContainsKey($root)){
    $u=[double]$levelByRoot[$root]
    $uText=$u.ToString('0.00',$inv)
    $pUnified=$UnifiedWeight*($u-5.0)
    $evidence+=';csv:'+(($csvEvidence[$root] | Sort-Object) -join ',')
  }
  $pTotal=$pBase+$pUnified
  if($additionPriority.ContainsKey($rootNorm)){
    $pTotal=$additionPriority[$rootNorm]
    $evidence+=';root-addition:P_override=5'
    $status='root_addition_reserved_priority'
  }
  $oldP=Parse-Double $row.P "$root P"
  $rank=if($br.ContainsKey($newBand)){$br[$newBand]}else{1}
  $next=[pscustomobject][ordered]@{
    root=$root; k=$row.k; band=$newBand; br=$rank; F=$F; st=$row.st; lat=$row.lat; E=$row.E; D=$row.D
    Unified_Level=$uText; F_observed=$FObserved; F_delta=($FObserved-$F)
    P_base=$pBase.ToString('0.000000',$inv); P_unified=$pUnified.ToString('0.000000',$inv); P_total=$pTotal.ToString('0.000000',$inv)
    P=$pTotal.ToString('0.000000',$inv); P_original=$oldP.ToString('0.000000',$inv); band_original=$oldBand
    priority_evidence=$evidence; priority_status=$status
  }
  [void]$nextRows.Add($next)
  if($oldBand -ne $newBand -or [math]::Abs($oldP-$pTotal) -gt 0.0000005 -or $FObserved -ne $F){
    [void]$diffRows.Add([pscustomobject]@{root=$root;k=$row.k;band_old=$oldBand;band_new=$newBand;F_current=$F;F_observed=$FObserved;P_old=$oldP.ToString('0.000000',$inv);P_new=$pTotal.ToString('0.000000',$inv);status=$status;evidence=$evidence})
  }
}

# 監査済み170件以外は候補を出すだけで、nextのbandには決して適用しない。
$reviewRows=New-Object System.Collections.ArrayList
foreach($row in $inputRows){
  $root=[string]$row.root
  $oldFamily=Band-Family ([string]$row.band)
  if($oldFamily -eq 'functional'){ continue }
  $candidate=if($levelByRoot.ContainsKey($root)){'basic'}elseif($firstPejvo.ContainsKey($root)){'pejvo'}elseif($firstPiv.ContainsKey($root)){'piv'}else{'inactive'}
  if($candidate -eq $oldFamily){ continue }
  $norm=To-Hsys $root
  $applied=$decisionByNorm.ContainsKey($norm)
  [void]$reviewRows.Add([pscustomobject]@{
    root=$root;current_band=$row.band;current_family=$oldFamily;candidate_band=$candidate
    first_pejvo=if($firstPejvo.ContainsKey($root)){$firstPejvo[$root]}else{''}
    first_piv=if($firstPiv.ContainsKey($root)){$firstPiv[$root]}else{''}
    Unified_Level=if($levelByRoot.ContainsKey($root)){([double]$levelByRoot[$root]).ToString('0.00',$inv)}else{''}
    F_current=$row.F;F_observed=$observed[$root].Count
    action=if($applied){'applied_reviewed'}else{'review_only'}
    warning=if($applied){''}else{'homonym/偽分解の意味確認前に自動適用禁止'}
  })
}

foreach($path in @($OutputPath,$BandReviewPath,$DiffPath)){ Ensure-Parent $path }
$nextRows | Export-Csv -LiteralPath $OutputPath -Encoding UTF8 -NoTypeInformation
$reviewRows | Export-Csv -LiteralPath $BandReviewPath -Delimiter "`t" -Encoding UTF8 -NoTypeInformation
$diffRows | Export-Csv -LiteralPath $DiffPath -Delimiter "`t" -Encoding UTF8 -NoTypeInformation

$p5=@($nextRows | Where-Object { [math]::Abs((Parse-Double $_.P_total "$($_.root) P_total")-5.0) -lt 0.0000005 }).Count
$fReview=@($nextRows | Where-Object { [int]$_.F_delta -ne 0 }).Count
$pending=@($reviewRows | Where-Object { $_.action -eq 'review_only' }).Count
Write-Host ("priority next {0}行 / root追加(今回/決定) {1}/{2} / stale除去(今回/決定) {3}/{4} / band決定 {5} / λ={6} / P_total=5 {7} / F差review {8} / band候補review {9}" -f $nextRows.Count,$additionApplied,$additionRows.Count,$presentRemoveCount,$removeRows.Count,$applyDecisions.Count,$UnifiedWeight,$p5,$fReview,$pending)
Write-Host "出力: $OutputPath"
