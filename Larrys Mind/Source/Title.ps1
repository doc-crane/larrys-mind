$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
Add-Type -AssemblyName System.Drawing
function Make-Wordmark($g,$size,$x,$y) {
 $g.TextRenderingHint='SingleBitPerPixelGridFit'
 $font=[Drawing.Font]::new('Impact',$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $fmt=[Drawing.StringFormat]::new()
 $fmt.Alignment="Center"
 $words="LARRY'S MIND"
 $warm=[Drawing.Drawing2D.LinearGradientBrush]::new([Drawing.Rectangle]::new(0,0,640,($size+5)),[Drawing.Color]::FromArgb(255,247,191),[Drawing.Color]::FromArgb(255,65,12),[Drawing.Drawing2D.LinearGradientMode]::Vertical)
 $rust=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(117,27,8))
 $g.DrawString($words,$font,[Drawing.Brushes]::Black,($x+2),($y+5),$fmt)
 foreach($i in 3,2,1){$g.DrawString($words,$font,$rust,$x,($y+$i),$fmt)}
 $g.DrawString($words,$font,[Drawing.Brushes]::Cornsilk,$x,($y-1),$fmt)
 $g.DrawString($words,$font,$warm,$x,$y,$fmt)
}
$logo=[Drawing.Bitmap]::new(170,36)
$g=[Drawing.Graphics]::FromImage($logo)
Make-Wordmark $g 27 85 0
$g.Dispose()
$logo.Save("$PSScriptRoot/mod/graphics/M_DOOM.png",[Drawing.Imaging.ImageFormat]::Png)
$title=[Drawing.Bitmap]::new(640,400)
$g=[Drawing.Graphics]::FromImage($title)
$g.InterpolationMode='HighQualityBicubic'
$sky=[Drawing.Bitmap]::new("$PSScriptRoot/sky.png")
$g.DrawImage($sky,[Drawing.Rectangle]::new(0,0,640,400),290,8,1510,713,[Drawing.GraphicsUnit]::Pixel)
Make-Wordmark $g 102 320 0
$g.InterpolationMode='NearestNeighbor'
$g.PixelOffsetMode='Half'
foreach ($obj in @(@('LMSME0',-13,136,228),@('LMKTA0',426,133,225),@('RMFOD0',110,107,264),@('LMWNF0',295,140,235))){
 $im=[Drawing.Bitmap]::new("$PSScriptRoot/mod/sprites/"+$obj[0]+".png")
 $g.DrawImage($im,[int]$obj[1],[int]$obj[2],[int]$obj[3],[int]$obj[3])
 $im.Dispose()
}
$g.FillRectangle([Drawing.Brushes]::Black,0,357,640,43)
$font=[Drawing.Font]::new('Impact',18,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
$f=[Drawing.StringFormat]::new()
$f.Alignment='Center'
$g.DrawString('CH. 1   /   ARIZONA   /   ELK GROVE VILLAGE   /   WOODFIELD MALL   /   ROTARY FEST',$font,[Drawing.Brushes]::Cornsilk,320,361,$f)
$g.Dispose()
$title.Save("$PSScriptRoot/mod/graphics/LMTITLE.png",[Drawing.Imaging.ImageFormat]::Png)
