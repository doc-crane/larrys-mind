param([int]$map=1,[string]$mod="../LarrysMind.pk3",[string]$root='Larrys Mind',[string]$commands='+wait 45 +screenshot test.png',[int]$seconds=17)
$ErrorActionPreference='Stop'
$work=(Resolve-Path -LiteralPath "$root/Engine").Path
$opts='-iwad freedoom2.wad -file ../LarrysMind.pk3 -config test.ini -noautoload -nojoy +snd_musicvolume 0.06 +snd_sfxvolume 0.18 -window -width 960 -height 540 -stdout -logfile qa.log +vid_preferbackend 1 +vid_rendermode 4 +gl_texture_filter 0 +screenblocks 10 +vid_scalemode 0 +cl_capfps 0 +vid_fullscreen 0 +win_w 960 +win_h 540 +wipetype 0 +m_pitch 0 -skill 3 -warp '+$map+' '+$commands; Set-Content -Path "$work/check.cfg" -Value (($commands.Replace('+','; ').Replace('@','+')).TrimStart('; ')+'; wait 4; quit'); $opts=$opts.Replace($commands,'-exec check.cfg').Replace('../LarrysMind.pk3',$mod)
$p=Start-Process -WindowStyle Hidden -FilePath "$work/uzdoom.exe" -WorkingDirectory $work -ArgumentList $opts -RedirectStandardOutput "$work/out.txt" -RedirectStandardError "$work/err.txt" -PassThru
if(!$p.WaitForExit(1000*$seconds)){ $p.Kill(); Write-Output 'Test timed out' }
Get-Content "$work/out.txt","$work/err.txt" -Tail 45
if(Test-Path "$work/qa.log"){Get-Content "$work/qa.log" -Tail 30}


