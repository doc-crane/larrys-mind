$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$syn=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$syn.SelectVoice('Microsoft Mark')
$i=0
foreach($line in (Get-Content -LiteralPath "$PSScriptRoot/PlayerLines.txt")){
 if([string]::IsNullOrWhiteSpace($line)){continue}
 $syn.Rate=-1
 $syn.SetOutputToWaveFile("$PSScriptRoot/ranger$i.wav")
 $syn.Speak($line)
 $syn.SetOutputToNull()
 $i++
}
$syn.Dispose()
