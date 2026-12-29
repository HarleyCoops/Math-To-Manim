# Runs the three gln explainers through the Mythos chain, one after another.
# A stopped run (exit 3: usage limit or login; other: crash) is resumed. No model call is made here.
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $repo
$env:CLAUDE_CONFIG_DIR = "$env:USERPROFILE\.claude-personal"
$env:PYTHONUTF8 = '1'; $env:PYTHONUNBUFFERED = '1'
$py = "$repo\.venv\Scripts\python.exe"
$q = "$repo\runs\gln_queue"
New-Item -ItemType Directory -Force $q | Out-Null
function Note($m) { "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) $m" | Add-Content "$q\status.log" -Encoding utf8 }
Note "queue started, pid $PID"
foreach ($name in '1_reciprocity','2_circle_and_line','3_points_are_loops') {
  $idFile = "$q\$name.runid"; $log = "$q\$name.log"; $done = $false
  for ($try = 1; $try -le 12 -and -not $done; $try++) {
    $a = @('-m','mythos.cli','run')
    if (Test-Path $idFile) { $a += @('--resume', (Get-Content $idFile -Raw).Trim()) }
    else { $a += @('--brief-file', "$repo\papers\gln\prompt_$name.txt") }
    $a += @('--render','-q','h','--fps','30','--seconds','240','--acts','8','--workers','2')
    $before = @(Get-ChildItem "$repo\runs\mythos" -Directory | ForEach-Object Name)
    Note "$name attempt $try start"
    $p = Start-Process $py -ArgumentList $a -WorkingDirectory $repo -WindowStyle Hidden -PassThru -RedirectStandardError "$log.$try.err" -RedirectStandardOutput "$log.$try.out"
    $null = $p.Handle
    if (-not (Test-Path $idFile)) {
      for ($i = 0; $i -lt 60 -and -not (Test-Path $idFile); $i++) {
        Start-Sleep 2
        $new = Get-ChildItem "$repo\runs\mythos" -Directory | Where-Object { $before -notcontains $_.Name -and $_.Name -ne '_cache' } | Select-Object -First 1
        if ($new) { Set-Content $idFile $new.Name -Encoding ascii; Note "$name run id $($new.Name)" }
        if ($p.HasExited) { break }
      }
    }
    $p.WaitForExit()
    Note "$name attempt $try exit $($p.ExitCode)"
    if ($p.ExitCode -eq 0) { $done = $true }
    elseif ($p.ExitCode -eq 3) { Start-Sleep 1800 }
    else { Start-Sleep 60 }
  }
  Note "$name $(if ($done) {'finished'} else {'gave up'})"
}
Note 'queue ended'
