param(
  [string]$Serial = "192.168.3.80:34639",
  [string]$OutDir = "C:\Users\Админ\Documents\MobileSlicer\qa\results\v115\screens"
)
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
function Adb { param([Parameter(ValueFromRemainingArguments=$true)][string[]]$AdbArgs) & $adb -s $Serial @AdbArgs }

function Get-UiXml {
  Adb shell "uiautomator dump /sdcard/uidump.xml" 2>$null | Out-Null
  Start-Sleep -Milliseconds 400
  $local = Join-Path $OutDir "_uidump.xml"
  Adb pull "/sdcard/uidump.xml" $local 2>$null | Out-Null
  [xml]$x = Get-Content -Raw $local
  return $x
}

function Find-Nodes {
  param([xml]$Xml, [string]$Pattern)
  $nodes = @()
  foreach ($n in $Xml.hierarchy.node) { $nodes += $n }
  function Walk($node) {
    foreach ($c in $node.node) {
      $script:nodes += $c
      Walk $c
    }
  }
  Walk $Xml.hierarchy
  return $nodes | Where-Object {
    $_.text -match $Pattern -or $_.'content-desc' -match $Pattern
  }
}

function Tap-Node {
  param($node)
  if (-not $node.bounds) { return $false }
  if ($node.bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
    $x = ([int]$Matches[1] + [int]$Matches[3]) / 2
    $y = ([int]$Matches[2] + [int]$Matches[4]) / 2
    Adb shell input tap $x $y | Out-Null
    Start-Sleep -Milliseconds 600
    return $true
  }
  return $false
}

function Tap-Text {
  param([string]$Pattern, [int]$Retries = 8)
  for ($i = 0; $i -lt $Retries; $i++) {
    $xml = Get-UiXml
    $hit = Find-Nodes $xml $Pattern | Select-Object -First 1
    if ($hit -and (Tap-Node $hit)) { return $true }
    Start-Sleep -Milliseconds 300
  }
  return $false
}

function Shot {
  param([string]$Name, [int]$DisplayId = -1)
  $path = "/sdcard/qa_$Name.png"
  if ($DisplayId -ge 0) {
    Adb shell screencap -d $DisplayId $path | Out-Null
  } else {
    Adb shell screencap $path | Out-Null
  }
  $dest = Join-Path $OutDir "$Name.png"
  Adb pull $path $dest 2>$null | Out-Null
}

function PressBack { Adb shell input keyevent 4 | Out-Null; Start-Sleep -Milliseconds 400 }
function PressHome { Adb shell input keyevent 3 | Out-Null; Start-Sleep -Milliseconds 400 }

function LaunchApp {
  Adb shell am start -n ru.mobile.slicer/.MainActivity | Out-Null
  Start-Sleep -Seconds 2
}

function Set-FontScale([string]$Scale) {
  Adb shell settings put system font_scale $Scale | Out-Null
  Start-Sleep -Seconds 2
}

function Get-EnvTag {
  $fs = (Adb shell settings get system font_scale).Trim()
  $cfg = (Adb shell dumpsys activity ru.mobile.slicer.MainActivity 2>$null | Select-String "mCurrentConfig=\{([^}]+)" | Select-Object -First 1).Line
  return "font$fs" + $(if ($cfg -match 'sw(\d+)dp') { "_sw$($Matches[1])" } else { "" })
}

# dot-source helpers; no Export-ModuleMember