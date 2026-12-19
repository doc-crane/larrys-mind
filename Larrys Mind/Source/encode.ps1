$ErrorActionPreference='Stop'
$i=0
foreach ($line in (Get-Content -LiteralPath "$PSScriptRoot/PlayerLines.txt")){
 if([string]::IsNullOrWhiteSpace($line)){continue}
 ffmpeg -loglevel error -y -i "$PSScriptRoot/ranger$i.wav" -af "aresample=22050,asetrate=21100,aresample=44100,highpass=f=72,lowpass=f=8000,bass=g=3:f=130,acompressor=threshold=0.07:ratio=4:makeup=3,volume=1.5,asoftclip=type=tanh:threshold=0.88,alimiter=limit=0.93" -c:a libvorbis -q:a 5 "$PSScriptRoot/mod/sounds/ranger$i.ogg"
 if($LASTEXITCODE){throw 'Player audio conversion failed'}
 $i++
}
