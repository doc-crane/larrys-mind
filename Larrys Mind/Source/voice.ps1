$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$syn=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$syn.GetInstalledVoices() | ForEach-Object {$_.VoiceInfo.Name}
$syn.SelectVoice('Microsoft David Desktop')
$lines=@("That isn't efficient!", "Productivity!", "You're a rookie!", "You're an amateur!")
for ($i=0; $i -lt 4; $i++){
    $syn.Rate=@(0,-2,-1,0)[$i]
    $syn.SetOutputToWaveFile("$PSScriptRoot/voice$i.wav")
    $syn.Speak($lines[$i])
    $syn.SetOutputToNull()
}
$syn.Dispose()
