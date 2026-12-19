$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$syn=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$syn.SelectVoice('Microsoft Zira Desktop')
$lines=@('Rude!', 'Fucker!', 'Duke and Windsor, get over here!')
try {
 foreach($n in 0..2) {
  $syn.Rate=@(-2,-1,1)[$n]
  $syn.SetOutputToWaveFile("$PSScriptRoot/wine$n.wav")
  $syn.Speak($lines[$n])
  $syn.SetOutputToNull()
 }
} finally { $syn.Dispose() }
