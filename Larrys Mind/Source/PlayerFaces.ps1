# Compile the nine transparent portraits into the standard status bar slots.
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
# faces.png is a private master that stays on the dev PC. The compiled faces in indexed/graphics already ship.
if(!(Test-Path -LiteralPath faces.png)){Write-Output 'No faces.png here, keeping the HUD faces in indexed/graphics.';return}
$slots=@{}
foreach($tier in 0..4){
 $normal=@(0,0,6,6,7)[$tier]
 $slots["STFST${tier}0"]=$normal
 $slots["STFST${tier}1"]=if($tier -lt 2){1}else{$normal}
 $slots["STFST${tier}2"]=if($tier -lt 2){2}else{$normal}
 $slots["STFTL${tier}0"]=1
 $slots["STFTR${tier}0"]=2
 $slots["STFOUCH$tier"]=4
 $slots["STFEVL$tier"]=3
 $slots["STFKILL$tier"]=5
}
$slots['STFGOD0']=3
$slots['STFDEAD0']=8
foreach($i in 0..8){
 $x=@(68,486,904)[$i%3]
 $y=@(0,418,836)[[math]::Floor($i/3)]
 $filter="format=rgba,crop=288:394:${x}:${y},scale=28:30:flags=lanczos,format=yuva444p,unsharp=3:3:0.9:3:3:0.55,format=rgba,pad=34:32:3:1:color=black@0,split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=single[p];[b][p]paletteuse=dither=none:alpha_threshold=118"
 $targets=@($slots.Keys | Where-Object {$slots[$_] -eq $i} | Sort-Object)
 $out="indexed/graphics/"+$targets[0]+".png"
 ffmpeg -loglevel error -y -i faces.png -filter_complex $filter -frames:v 1 -compression_level 9 $out
 if($LASTEXITCODE){throw "HUD face $i could not be compiled"}
 foreach($slot in ($targets | Select-Object -Skip 1)){Copy-Item -LiteralPath $out -Destination "indexed/graphics/$slot.png"}
}
