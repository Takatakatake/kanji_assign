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
if($reservations.Count -ne 1 -or $reservations[0].sense_key -cne 'nefrit.mineral' -or $reservations[0].groupkey -cne '软玉' -or $reservations[0].components -cne 'mol+gem'){throw 'Unreviewed composite reservation'}
foreach($r in $reservations){
  $parts=@($r.components -split '\+')
  $display=($parts|ForEach-Object{if(-not $coreMap.ContainsKey($_)){throw 'Unknown reserved component'};$coreMap[$_].disp}) -join ''
  if($display -cne $r.groupkey){throw 'Existing component spelling drifted'}
}
# Reuse the exact production GAS helper and allocation body. Do not duplicate its
# letter-selection rules and do not add this sense to the default 10,469 roots.
$gas=[IO.File]::ReadAllText("$dir\_gas_identifier.ps1")
$helperStart=$gas.IndexOf('$BR=@{');$helperEnd=$gas.IndexOf('$ovBase=@{}')
$bodyStart=$gas.IndexOf('$out=New-Object');$bodyEnd=$gas.IndexOf('$out | Export-Csv')
if($helperStart -lt 0 -or $helperEnd -lt $helperStart -or $bodyStart -lt 0 -or $bodyEnd -lt $bodyStart){throw 'Original GAS allocation boundary changed'}
. ([scriptblock]::Create($gas.Substring($helperStart,$helperEnd-$helperStart)))
$ovBase=@{}
$ReservedKeys=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach($r in $reservations){if(-not $ReservedKeys.Add([string]$r.groupkey)){throw 'Duplicate reservation'}}
$work=@(Import-Csv "$dir\_p_work.csv" -Encoding UTF8)
$rows=@($inputs|ForEach-Object{
  if($_.edition -cne 'current' -or $_.selection -cne 'explicit_occurrence'){throw 'Explicit-only current-edition policy changed'}
  $k=$_.kanji
  if(@($work|Where-Object{$_.k -ceq $k}).Count){throw 'Existing core allocation group cannot be reallocated implicitly'}
  if(@($core|Where-Object{$_.groupkey -ceq $k}).Count){throw 'Existing core group cannot be reallocated implicitly'}
  if(-not $ReservedKeys.Contains($k)){throw 'Bare composite must stay reserved'}
  $lat=(EoLetters (ToUni $_.root)).Count
  $expected=-[math]::Log([int]$_.F+1)-.3*($lat/[int]$_.st)+.1*[int]$_.st
  if([math]::Abs([double]$_.P-[math]::Round($expected,3)) -gt .00001){throw 'Sense priority does not follow existing formula'}
  [pscustomobject]@{root=$_.root;k=$k;band=$_.band;F=[int]$_.F;P=[double]$_.P;C=($BR[$_.band]*1000.0+[double]$_.P);L=(EoLetters (ToUni $_.root));len=$lat}
})
. ([scriptblock]::Create($gas.Substring($bodyStart,$bodyEnd-$bodyStart)))
$side=[IO.File]::ReadAllText("$dir\_make_sidecar.ps1")
$superStart=$side.IndexOf('$sup=@{');$superEnd=$side.IndexOf('$ov=@{}')
if($superStart -lt 0 -or $superEnd -lt $superStart){throw 'Original superscript helper boundary changed'}
. ([scriptblock]::Create($side.Substring($superStart,$superEnd-$superStart)))
$otherDisplays=@($core.disp)+@(Import-Csv "$dir\_context_identifier_sidecar.tsv" -Encoding UTF8 -Delimiter "`t"|ForEach-Object{$_.disp})+@(Import-Csv "$dir\_homonym_disp.tsv" -Encoding UTF8 -Delimiter "`t"|ForEach-Object{$_.overrideDisp})
$generated=@();$jsonSenses=@()
foreach($senseRecord in $inputs){
  $allocated=@($out|Where-Object{$_.root -ceq $senseRecord.root -and $_.k -ceq $senseRecord.kanji})
  if($allocated.Count -ne 1 -or -not $allocated[0].id -or $allocated[0].id -match '\d'){throw 'Invalid sense identifier allocation'}
  $id=[string]$allocated[0].id;$super=ToSuper $id;$display=$senseRecord.kanji+$super
  if($otherDisplays -ccontains $display){throw 'Sense display collides with an existing owner'}
  $generated += [pscustomobject][ordered]@{sense_key=$senseRecord.sense_key;root=$senseRecord.root;kanji=$senseRecord.kanji;id=$id;id_super=$super;disp=$display;edition=$senseRecord.edition;selection=$senseRecord.selection;default_disp=$coreMap[$senseRecord.root].disp;reserved_bare=$senseRecord.kanji;annotation_ja=$senseRecord.annotation_ja;annotation_zh=$senseRecord.annotation_zh;annotation_ko=$senseRecord.annotation_ko}
  $jsonSenses += [ordered]@{sense_key=$senseRecord.sense_key;root=$senseRecord.root;display=$display;edition='current';selection='explicit_occurrence';default_display=$coreMap[$senseRecord.root].disp;reserved_bare=$senseRecord.kanji;annotations=[ordered]@{JA=$senseRecord.annotation_ja;ZH=$senseRecord.annotation_zh;KO=$senseRecord.annotation_ko}}
}
$payload=[ordered]@{schema_version=1;policy='Only explicit selected occurrences in the current bundled edition; never infer from spelling alone.';senses=@($jsonSenses)}
$tsv=($generated|ConvertTo-Csv -NoTypeInformation -Delimiter "`t") -join "`n"
$json=($payload|ConvertTo-Json -Depth 7).Replace("`r`n","`n")
$outputs=@{'_explicit_occurrence_identifier_sidecar.tsv'=$tsv+"`n";'_explicit_occurrence_senses.json'=$json+"`n"}
foreach($name in $outputs.Keys){
  $path=Join-Path $dir $name
  if($Check){if(-not (Test-Path -LiteralPath $path) -or [IO.File]::ReadAllText($path) -cne $outputs[$name]){throw "Explicit sense output drift: $name"}}
  else{[IO.File]::WriteAllText($path,$outputs[$name],[Text.UTF8Encoding]::new($false))}
}
Write-Host ("Explicit senses PASS: {0}; core 10469 default assignments untouched; reserved soft jade stays mol+gem" -f $generated.Count)
