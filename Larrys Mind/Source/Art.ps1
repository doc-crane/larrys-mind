$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
Add-Type -AssemblyName System.Drawing
foreach ($dir in 'textures','sprites','sounds','maps','graphics') {New-Item -ItemType Directory -Force "mod/$dir" | Out-Null}
function Export-Texture($img,$path) {
 $img.Save("$PSScriptRoot/mod/$path.png",[Drawing.Imaging.ImageFormat]::Png)
}
function Get-AtlasRegion($im,$x,$y,$w,$h,$width,$height){
 $pic=[Drawing.Bitmap]::new($width,$height)
 $g=[Drawing.Graphics]::FromImage($pic)
 $g.InterpolationMode='HighQualityBicubic'
 $g.PixelOffsetMode='HighQuality'
 $g.DrawImage($im,[Drawing.Rectangle]::new(0,0,$width,$height),$x,$y,$w,$h,[Drawing.GraphicsUnit]::Pixel)
 $g.Dispose()
 return $pic
}
$enemy=[Drawing.Bitmap]::new("$PSScriptRoot/enemy.png")
$flora=[Drawing.Bitmap]::new("$PSScriptRoot/plants.png")
foreach ($n in 0..5){
 $t=Get-AtlasRegion $enemy (($n%3)*512) ([math]::Floor($n/3)*512) 512 512 144 144
 Export-Texture $t ("sprites/RMFO"+'ABCDEF'[$n]+'0')
}
$x=@(0,421,818,1312,$flora.Width)
foreach ($n in 0..3){
 $w=$x[$n+1]-$x[$n]
 $t=Get-AtlasRegion $flora $x[$n] 0 $w 810 ([int]($w/5)) 162
 # The neighbouring saguaro leans into the empty space above the pear.
 if ($n -eq 2) {
  $cut=[Drawing.Graphics]::FromImage($t)
  $cut.CompositingMode='SourceCopy'
  $cut.FillRectangle([Drawing.Brushes]::Transparent,0,0,10,94)
  $cut.Dispose()
 }
 Export-Texture $t ("sprites/RMPL"+'ABCD'[$n]+'0')
}
$atlas=[Drawing.Bitmap]::new("$PSScriptRoot/tiles.png")
foreach($n in 0..3) {
 $size=@(256,256,128,128)[$n]
 $t=Get-AtlasRegion $atlas (4+627*($n%2)) (4+627*[math]::Floor($n/2)) 619 619 $size $size
 Export-Texture $t ('textures/'+@('RMROCK','RMSAND','RMPIPE','RMDECK')[$n])
}
$sky=[Drawing.Bitmap]::new("$PSScriptRoot/sky.png")
$s=[Drawing.Bitmap]::new(1024,256)
$g=[Drawing.Graphics]::FromImage($s)
$g.InterpolationMode='HighQualityBicubic'
# Wrap the bicubic filter at the panorama edges. Sampling transparent
# pixels just outside the bitmap darkened a whole column at each join.
$g.PixelOffsetMode='Half'
$wrap=[Drawing.Imaging.ImageAttributes]::new()
$wrap.SetWrapMode('Tile')
# One sun across the full wrap, including the 1024px arrival strip.
foreach($i in -64,960){
 $g.DrawImage($sky,[Drawing.Rectangle]::new($i,0,1024,256),0,128,$sky.Width,543,[Drawing.GraphicsUnit]::Pixel,$wrap)
}
$wrap.Dispose()
$sky.Dispose()
$g.Dispose()
Export-Texture $s 'textures/RMSKY'
function Add-Sign($name,$label,$accent,$size,$w=128,$h=128,$y=48,$band=34) {
 $base=Get-AtlasRegion $atlas 4 631 619 619 $w $h
 $g=[Drawing.Graphics]::FromImage($base)
 $g.TextRenderingHint='SingleBitPerPixelGridFit'
 $color=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($accent))
 $black=[Drawing.Brushes]::Black
 $g.FillRectangle($black,0,$y-6,$w,$band+12)
 foreach($j in 0,($y-5),($y+$band+2),($h-4)){
   for($i=0;$i -lt $w;$i+=8){$g.FillRectangle($color,$i,$j,6,3)}
 }
 $font=[Drawing.Font]::new('Impact',$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $format=[Drawing.StringFormat]::new()
 $format.Alignment='Center'
 $format.LineAlignment='Center'
 $g.DrawString($label,$font,$color,[Drawing.RectangleF]::new(0,$y,$w,$band),$format)
 $g.Dispose()
 Export-Texture $base "textures/$name"
}
Add-Sign RMEXIT 'EXIT' '#91ff72' 28 64 128 51 36
Add-Sign RMLIFT 'RED KEY' '#ff3920' 28
Add-Sign RMGATE 'YELLOW KEY' '#ffce17' 22
Add-Sign RMMINE '<  MINE' '#ffdb66' 29
Add-Sign RMYARD 'YARD  >' '#ffdc7a' 28
Add-Sign RMBOSS 'CLOCK OUT' '#ff6337' 23
Add-Sign RMKEY 'KEY' '#ffdf20' 27 64
Add-Sign RMWARN 'DANGER' '#ff6229' 26
Add-Sign RMCACHE 'B-07' '#a5b2b1' 16 64
Add-Sign RMLAMP ' ' '#ffe493' 10 32 128 20 1
foreach($n in 0..3) {
 $rate=@(19900,19250,20200,19600)[$n]
 ffmpeg -loglevel error -y -i "voice$n.wav" -af "aresample=22050,asetrate=$rate,aresample=44100,highpass=f=90,lowpass=f=6600,acompressor=threshold=0.08:ratio=4:makeup=3,volume=2,asoftclip=type=tanh:threshold=0.8,aecho=0.85:0.85:55|132:0.25|0.16,alimiter=limit=0.96" -c:a libvorbis -q:a 5 "mod/sounds/taunt$n.ogg"
 if($LASTEXITCODE){throw 'Audio conversion failed'}
}
$page=Get-AtlasRegion $sky 0 0 $sky.Width $sky.Height 640 400
$g=[Drawing.Graphics]::FromImage($page)
$g.TextRenderingHint='SingleBitPerPixelGridFit'
foreach($txt in @(@("LARRY'S MIND   /   CHAPTER 1 COMPLETE",20,35),@('SHIFT OVER',83,65),@('QUOTA EXCEEDED',34,285),@('ESC   /   MENU',17,353))) {
 $font=[Drawing.Font]::new('Impact',$txt[1],[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $fmt=[Drawing.StringFormat]::new()
 $fmt.Alignment='Center'
 $g.DrawString($txt[0],$font,[Drawing.Brushes]::Black,323,($txt[2]+4),$fmt)
 $g.DrawString($txt[0],$font,[Drawing.Brushes]::Cornsilk,320,$txt[2],$fmt)
}
$g.Dispose()
Export-Texture $page 'graphics/RMDONE'
Add-Sign RMHEAD 'WEST MINE' '#ffcf45' 28 224 48 8 32
Add-Sign RMEAST 'EAST GATE' '#ffcf45' 28 256 48 8 32
Add-Sign RMOUT 'CLOCK OUT' '#ff6747' 28 256 48 8 32
Add-Sign RMRETN 'TO EAST GATE' '#ffcf45' 26 224 48 8 32
