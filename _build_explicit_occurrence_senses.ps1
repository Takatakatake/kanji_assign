# Explicit user-selected senses never participate in automatic root decomposition.
[CmdletBinding()]
param([switch]$Check)
$ErrorActionPreference='Stop'
$dir=$PSScriptRoot
$inputs=@(Import-Csv "$dir\_explicit_occurrence_senses.tsv" -Encoding UTF8 -Delimiter "`t")
$reservations=@(Import-Csv "$dir\_explicit_occurrence_reserved.tsv" -Encoding UTF8 -Delimiter "`t")
$core=@(Import-Csv "$dir\_identifier_sidecar.tsv" -Encoding UTF8 -Delimiter "`t")
$coreMap=@{};foreach($row in $core){$coreMap[$row.root]=$row}
# This initial scope is intentionally narrow. New senses require a reviewed expansion.
if($inputs.Count -ne 1 -or $inputs[0].sense_key -cne 'nefrit.mineral' -or $inputs[0].root -cne 'nefrit' -or $inputs[0].kanji -cne '软玉'){throw 'Unreviewed explicit sense scope'}
if($coreMap['nefrit'].disp -cne '肾ᴺ炎ᵀ'){throw 'Default nephritis display changed'}
# Only explicit mineral selection may use the bare composite in this release.
if($reservations.Count -ne 0){throw 'No composite seat is reserved for the mineral sense'}
if(($coreMap['mol'].disp+$coreMap['gem'].disp) -cne '软玉'){throw 'Existing component spelling drifted'}
$work=@(Import-Csv "$dir\_p_work.csv" -Encoding UTF8)
$rows=@($inputs|ForEach-Object{
  if($_.edition -cne 'current' -or $_.selection -cne 'explicit_occurrence'){throw 'Explicit-only current-edition policy changed'}
  $k=$_.kanji
  if(@($work|Where-Object{$_.k -ceq $k}).Count){throw 'Existing core allocation group cannot be reallocated implicitly'}
  if(@($core|Where-Object{$_.groupkey -ceq $k}).Count){throw 'Existing core group cannot be reallocated implicitly'}
  if($k -cne '软玉'){throw 'Unexpected explicit sense'}
  [pscustomobject]@{root=$_.root;k=$k;id=''}
})
$out=$rows
$otherDisplays=@($core.disp)+@(Import-Csv "$dir\_context_identifier_sidecar.tsv" -Encoding UTF8 -Delimiter "`t"|ForEach-Object{$_.disp})+@(Import-Csv "$dir\_homonym_disp.tsv" -Encoding UTF8 -Delimiter "`t"|ForEach-Object{$_.overrideDisp})
$generated=@();$jsonSenses=@()
foreach($senseRecord in $inputs){
  $allocated=@($out|Where-Object{$_.root -ceq $senseRecord.root -and $_.k -ceq $senseRecord.kanji})
  if($allocated.Count -ne 1 -or $allocated[0].id -cne ''){throw 'Invalid sense identifier allocation'}
  $id=[string]$allocated[0].id;$super='';$display=$senseRecord.kanji+$super
  if($otherDisplays -ccontains $display){throw 'Sense display collides with an existing owner'}
  $generated += [pscustomobject][ordered]@{sense_key=$senseRecord.sense_key;root=$senseRecord.root;kanji=$senseRecord.kanji;id=$id;id_super=$super;disp=$display;edition=$senseRecord.edition;selection=$senseRecord.selection;default_disp=$coreMap[$senseRecord.root].disp;reserved_bare='';annotation_ja=$senseRecord.annotation_ja;annotation_zh=$senseRecord.annotation_zh;annotation_ko=$senseRecord.annotation_ko}
  $jsonSenses += [ordered]@{sense_key=$senseRecord.sense_key;root=$senseRecord.root;display=$display;edition='current';selection='explicit_occurrence';default_display=$coreMap[$senseRecord.root].disp;reserved_bare='';annotations=[ordered]@{JA=$senseRecord.annotation_ja;ZH=$senseRecord.annotation_zh;KO=$senseRecord.annotation_ko}}
}
$payload=[ordered]@{schema_version=1;policy='Only explicit selected occurrences in the current bundled edition; never infer from spelling alone.';senses=@($jsonSenses)}
$tsv=($generated|ConvertTo-Csv -NoTypeInformation -Delimiter "`t") -join "`n"
$OutputEncoding=[Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
# Normalize whitespace for Windows PowerShell 5 and PowerShell 7.
$json=($payload|ConvertTo-Json -Depth 7 -Compress)|python -B -X utf8 -c "import sys,json;print(json.dumps(json.loads(sys.stdin.buffer.read().decode('utf-8-sig')),ensure_ascii=False,indent=2))"
if($LASTEXITCODE){throw 'Invalid explicit occurrence output'}
$json=$json -join "`n"
$outputs=@{'_explicit_occurrence_identifier_sidecar.tsv'=$tsv+"`n";'_explicit_occurrence_senses.json'=$json+"`n"}
foreach($name in $outputs.Keys){
  $path=Join-Path $dir $name
  if($Check){if(-not (Test-Path -LiteralPath $path) -or [IO.File]::ReadAllText($path) -cne $outputs[$name]){throw "Explicit sense output drift: $name"}}
  else{[IO.File]::WriteAllText($path,$outputs[$name],[Text.UTF8Encoding]::new($false))}
}
Write-Host ("Explicit senses PASS: {0}; core 10470 default assignments untouched; explicit soft jade uses the bare form" -f $generated.Count)
