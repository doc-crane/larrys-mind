$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
Add-Type -AssemblyName System.Drawing
function Ink($color) {return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))}
function Print-Label($str,$x,$y,$size,$c,$face='Impact',$a='Near'){
 $font=[Drawing.Font]::new($face,$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $fmt=[Drawing.StringFormat]::new()
 $fmt.Alignment=$a
 $g.DrawString($str,$font,(Ink $c),$x,$y,$fmt)
 $font.Dispose()
}
function Draw-Pose($name,$x,$y,$size) {
 $im=[Drawing.Bitmap]::new("$PSScriptRoot/indexed/sprites/$name.png")
 $g.DrawImage($im,[int]$x,[int]$y,[int]$size,[int]$size)
 $im.Dispose()
}
$sheet=[Drawing.Bitmap]::new(1536,1740)
$g=[Drawing.Graphics]::FromImage($sheet)
$g.TextRenderingHint='AntiAliasGridFit'
$g.InterpolationMode='NearestNeighbor'
$g.PixelOffsetMode='Half'
$g.Clear([Drawing.ColorTranslator]::FromHtml('#111316'))
$cream='#fff1cf';$muted='#c0bdb6';$orange='#ff8542'
Print-Label "LARRY'S MIND" 34 9 71 $cream
Print-Label 'CHAPTER 1   /   FOUR MAPS' 1496 29 34 $orange 'Impact' 'Far'
Print-Label 'ENEMY SPRITES     /     24 POSES  +  8 EFFECT FRAMES' 1494 77 17 $muted 'Consolas' 'Far'
foreach($row in 0,1,2) {
 $top=123+315*$row
 $col=@('#b6ee5b','#72dcff','#ffcf68')[$row]
 $prefix=@('LMSM','LMKT','LMWN')[$row]
 $g.FillRectangle((Ink $col),42,$top,1452,3)
 Print-Label @('SMOKE DUDE','FOOT RACER','WINE LADY')[$row] 37 ($top+9) 40 $col
 Print-Label @('RANGED   /   BONG SMOKE','MELEE   /   KATANA','RANGED   /   WHITE WINE')[$row] 1495 ($top+26) 22 $muted 'Consolas' 'Far'
 for($i=0;$i -lt 8;$i++){
  $x=42+182*$i
  $g.FillRectangle((Ink '#22262a'),$x,($top+69),178,178)
  Draw-Pose ($prefix+'ABCDEFGH'[$i]+'0') ($x+2) ($top+71) 174
  $action=@('READY','STRIDE 1','STRIDE 2','INHALE','EXHALE','HIT','FALL','DOWN')[$i]
  if($row -eq 1 -and $i -eq 3){$action='WINDUP'}
  if($row -eq 1 -and $i -eq 4){$action='SLASH'}
  if($row -eq 2){$action=@('READY','STRIDE 1','STRIDE 2','SCOWL','WINDUP','THROW','HIT','DOWN')[$i]}
  Print-Label $action ($x+89) ($top+255) 20 $cream 'Consolas' 'Center'
 }
}
$g.FillRectangle((Ink '#6d7777'),42,1071,1452,2)
Print-Label 'SMOKE CLOUD' 38 1113 40 '#b6ee5b'
Print-Label 'PROJECTILE   /   56 PX' 42 1169 20 $muted 'Consolas'
foreach($i in 0..3){
 $x=532+250*$i
 Draw-Pose ('LMPF'+'ABCD'[$i]+'0') ($x-64) 1089 128
 Print-Label @('FORM','FLY','BURST','FADE')[$i] $x 1218 19 $cream 'Consolas' 'Center'
}
Print-Label 'WHITE WINE' 38 1302 40 '#ffcf68'
Print-Label 'PROJECTILE   /   56 PX' 42 1358 20 $muted 'Consolas'
foreach($i in 0..3){
 $x=532+250*$i
 Draw-Pose ('LMRS'+'ABCD'[$i]+'0') ($x-64) 1278 128
 Print-Label @('FORM','FLY','SPLASH','DROPS')[$i] $x 1407 19 $cream 'Consolas' 'Center'
}
$g.FillRectangle((Ink '#ff8550'),42,1464,1452,3)
Print-Label 'PLAYER   /   STATUS BAR' 38 1472 40 $orange
Print-Label '9 EXPRESSIONS' 1495 1488 22 $muted 'Consolas' 'Far'
$faces='STFST00','STFST01','STFST02','STFEVL0','STFOUCH0','STFKILL0','STFST20','STFST40','STFDEAD0'
foreach($i in 0..8) {
 $x=42+162*$i
 $g.FillRectangle((Ink '#22262a'),$x,1533,156,142)
 $img=[Drawing.Bitmap]::new("$PSScriptRoot/indexed/graphics/"+$faces[$i]+".png")
 $g.DrawImage($img,($x+10),1540,136,128)
 $img.Dispose()
 Print-Label @('READY','LEFT','RIGHT','GRIN','HIT','FIRE','HURT','CRITICAL','DOWN')[$i] ($x+78) 1683 19 $cream 'Consolas' 'Center'
}
$g.Dispose()
$sheet.Save("$PSScriptRoot/../Sprite Sheet.png",[Drawing.Imaging.ImageFormat]::Png)
