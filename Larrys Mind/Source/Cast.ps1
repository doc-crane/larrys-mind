$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$voice=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$cast=@(
 @("Microsoft David","What's up, my dude?",0),
 @("Microsoft David","Fuckin' A!",0),
 @("Microsoft David","Back in a flash!",1),
 @("Microsoft Mark","Huh?!",-2),
 @("Microsoft Mark","What the fuck did you say?!",1),
 @("Microsoft Mark","I'll beat you in a foot race!",2))
for($i=0;$i -lt $cast.Count;$i++){
 $voice.SelectVoice($cast[$i][0])
 $voice.Rate=$cast[$i][2]
 $voice.SetOutputToWaveFile("$PSScriptRoot/cast$i.wav")
 $voice.Speak($cast[$i][1])
 $voice.SetOutputToNull()
}
$voice.Dispose()
