$ErrorActionPreference="Stop"
. "$PSScriptRoot/Art.ps1"
foreach($id in 'smoke','blade','puff','white','gold'){
 $im=[Drawing.Bitmap]::new("$PSScriptRoot/$id.png")
 $prefix=@{smoke='LMSM';blade='LMKT';puff='LMPF';white='LMWN';gold='LMRS'}[$id]
 $count=if($id -in 'puff','gold'){4}else{8}
 for($n=0;$n -lt $count;$n++){
  $w=$im.Width/4
  $x=[int](($n%4)*$w)
  $y=if($n -gt 3){444}else{0}
  if($id -eq 'gold'){
   $x=@(0,529,1035,1660)[$n]
   $len=@(529,506,625,512)[$n]
   $frame=Get-AtlasRegion $im $x 70 $len 575 56 56
  }elseif($id -eq "puff"){
   $frame=Get-AtlasRegion $im $x 85 ([int]$w) 543 56 56
  }else{
   $len=443
   if($id -eq 'smoke' -and $n -eq 7){$x=1298;$len=476}
   if($id -eq 'smoke' -and $n -eq 6){$len=402}
   $frame=Get-AtlasRegion $im $x $y $len 443 144 144
  }
  Export-Texture $frame ("sprites/"+$prefix+"ABCDEFGH"[$n]+"0")
 }
 $im.Dispose()
}
foreach($i in 0..5){
 $fx=if($i -lt 3){"asetrate=18100,bass=g=4:f=180,lowpass=f=4900"}else{"asetrate=23750,highpass=f=155,treble=g=3:f=3400"}
 ffmpeg -loglevel error -y -i "cast$i.wav" -af "aresample=22050,$fx,aresample=22050,acompressor=threshold=0.07:ratio=4:makeup=3,volume=2.2,asoftclip=type=tanh:threshold=0.93,aecho=0.93:0.85:70:0.18,alimiter=limit=0.98" -c:a libvorbis -q:a 3 "mod/sounds/cast$i.ogg"
 if($LASTEXITCODE){throw "Dialogue export failed"}
}
ffmpeg -loglevel error -y -f lavfi -i 'anoisesrc=color=pink:duration=0.85:r=22050:seed=572' -af 'highpass=f=530,lowpass=f=4800,afade=t=in:d=0.15,afade=t=out:st=0.17:d=0.68,volume=3' -c:a libvorbis -q:a 2 mod/sounds/exhale.ogg
ffmpeg -loglevel error -y -f lavfi -i 'anoisesrc=color=white:duration=0.37:r=22050:seed=88' -f lavfi -i 'sine=frequency=2440:duration=0.37:sample_rate=22050' -filter_complex '[0:a]bandpass=f=1140:w=1900,afade=t=in:d=0.08,afade=t=out:st=0.08:d=0.18[a];[1:a]afade=t=out:st=0.02:d=0.34[b];[a][b]amix=inputs=2,volume=1.8' -c:a libvorbis -q:a 2 mod/sounds/slash.ogg
if($LASTEXITCODE){throw "FX export failed"}
foreach($n in 0..2) {
 $rate=@(22200,21800,22400)[$n]
 ffmpeg -loglevel error -y -i "wine$n.wav" -af "aresample=22050,asetrate=$rate,aresample=22050,highpass=f=95,acompressor=threshold=0.06:ratio=4:makeup=3,volume=2,asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96" -c:a libvorbis -q:a 3 "mod/sounds/wine$n.ogg"
 if($LASTEXITCODE){throw "Wine voice export failed"}
}
ffmpeg -loglevel error -y -f lavfi -i 'anoisesrc=color=pink:duration=0.45:r=22050:seed=184' -f lavfi -i 'sine=frequency=2810:duration=0.42:sample_rate=22050' -filter_complex '[0:a]highpass=f=980,lowpass=f=5400,afade=t=in:d=0.045,afade=t=out:st=0.055:d=0.38,apulsator=hz=15:amount=0.52[a];[1:a]afade=t=out:st=0.01:d=0.24,volume=0.5[b];[a][b]amix=inputs=2,volume=3' -ac 1 -c:a libvorbis -q:a 2 mod/sounds/pour.ogg
if($LASTEXITCODE){throw 'Splash audio export failed'}
$ill=[Drawing.Bitmap]::new("$PSScriptRoot/illtiles.png")
$objects=[Drawing.Bitmap]::new("$PSScriptRoot/village.png")
foreach($n in 0..3){
 $t=Get-AtlasRegion $ill (5+627*($n%2)) (5+627*[math]::Floor($n/2)) 617 617 128 128
 Export-Texture $t ('textures/'+@('ILGRASS','ILROAD','ILBRICK','ILCARGO')[$n])
}
foreach($n in 0..7) {
 $x=@(0,433,891,1350,0,447,890,1327)[$n]
 $y=@(0,0,0,0,444,445,444,445)[$n]
 $w=@(430,457,456,424,446,440,437,447)[$n]
 $h=@(436,436,436,439,410,410,428,392)[$n]
 $s=@(108,180,180,192,220,168,140,184)[$n]
 $t=Get-AtlasRegion $objects $x $y $w $h $s ([int]($s*$h/$w))
 Export-Texture $t ('sprites/LMIL'+'ABCDEFGH'[$n]+'0')
}
$midwest=[Drawing.Bitmap]::new("$PSScriptRoot/ilsky.png")
$backdrop=[Drawing.Bitmap]::new(1024,256)
$g=[Drawing.Graphics]::FromImage($backdrop)
$g.InterpolationMode='HighQualityBicubic'
foreach($i in -25,487,999){
 $g.DrawImage($midwest,[Drawing.Rectangle]::new($i,0,512,60),0,0,2172,40,[Drawing.GraphicsUnit]::Pixel)
 $g.DrawImage($midwest,$i,59,512,174)
 $g.DrawImage($midwest,[Drawing.Rectangle]::new($i,232,512,24),0,704,2172,20,[Drawing.GraphicsUnit]::Pixel)
}
$g.Dispose()
Export-Texture $backdrop 'textures/ILSKY'
Add-Sign ILBLUE 'BLUE KEY' '#56c6ff' 26
Add-Sign ILPARK 'BUSSE RD   /   IL 83' '#ffedb3' 24 224 48 8 32
Add-Sign ILPORT 'BUSINESS PARK' '#92ddff' 24 224 48 8 32
Add-Sign ILHOME 'DOCK  06' '#ffedb3' 24 224 48 8 32
Add-Sign ILCOVE "PIRATES' COVE" '#ffcf45' 23 192 48 8 32
Add-Sign ILWOOD 'BUSSE WOODS' '#a5f186' 21 160 48 8 32
Add-Sign ILDOCK 'LOADING  03' '#ffcc63' 22 160 128 50 32
foreach($id in 'YELLOW','WHITE','PLANK','CURB'){
 $pic=[Drawing.Bitmap]::new(64,64)
 $g=[Drawing.Graphics]::FromImage($pic)
 $g.Clear([Drawing.ColorTranslator]::FromHtml(@{YELLOW='#eabe47';WHITE='#e4dbba';PLANK='#87503b';CURB='#928780'}[$id]))
 $rand=[Random]::new(71)
 foreach($k in 0..880){
  $b=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb($rand.Next(15,90),20,12,10))
  $g.FillRectangle($b,$rand.Next(64),$rand.Next(64),$(if($id -eq 'PLANK'){8}else{1}),1)
  $b.Dispose()
 }
 if($id -eq 'PLANK'){foreach($yy in 0,16,32,48){$g.FillRectangle([Drawing.Brushes]::Black,0,$yy,64,1)}}
 $g.Dispose()
 Export-Texture $pic ("textures/IL"+$id)
}
