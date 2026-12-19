$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
foreach($dir in 'sprites','textures','graphics'){
 New-Item -ItemType Directory -Path "indexed/$dir" -Force | Out-Null
 foreach($file in (Get-ChildItem "mod/$dir/*.png")){
  $out="indexed/$dir/"+$file.Name
  if((Test-Path $out) -and (Get-Item $out).LastWriteTime -ge $file.LastWriteTime){continue}
  ffmpeg -loglevel error -y -i $file.FullName -filter_complex '[0:v]split[v1][v2];[v1]palettegen=reserve_transparent=1:stats_mode=single[p];[v2][p]paletteuse=dither=none:alpha_threshold=118' -frames:v 1 -compression_level 9 $out
  if($LASTEXITCODE){throw "Index failed $out"}
 }
}
