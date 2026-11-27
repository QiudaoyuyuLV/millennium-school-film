param([string]$Tag,[string]$JobsFile,[string]$Quality='--final')
# R12N: like run_jobs12.ps1, but also yields to ARI-11: before every job, stop if ARI-11 queue has pending work or any blender runs.
cd C:\Users\marko\render\ARI8\r11
$b='C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
$base=@('--albedo','0.8','--sun_col','1.0,0.86,0.70','--look','AgX - Punchy','--azim','50','--aniso','0.65','--sky','0.02','--sky_tint','0.75,0.88,1.25','--exposure','-0.8')
$q='C:\Users\marko\render\ARI11'
foreach($line in Get-Content $JobsFile){ if(-not $line.Trim()){continue}
  $pending=@(Get-Content "$q\queue.txt" | ? { $_.Trim() } | ? { -not (Test-Path "$q\done_$($_.Trim()).txt") })
  if($pending.Count -gt 0){ "ABORT ARI-11 pending: $($pending -join ',') $(Get-Date -Format o)" | Out-File -Append "logs\${Tag}_progress.txt"; exit 4 }
  if(Get-Process | Where-Object { $_.ProcessName -eq 'blender' }){ "ABORT other blender running $(Get-Date -Format o)" | Out-File -Append "logs\${Tag}_progress.txt"; exit 3 }
  $parts=$line.Split(' ',[StringSplitOptions]::RemoveEmptyEntries); $name=$parts[0]; $args2=$parts[1..($parts.Length-1)]
  "START $name $(Get-Date -Format o)" | Out-File -Append "logs\${Tag}_progress.txt"
  & $b -b ..\scene_in\ARI8_surface_d3.blend -P build_r12.py -- @base @($Quality.Split(' ')) --tag "${Tag}_$name" @args2 *> "logs\${Tag}_$name.log"
  Select-String -Path "logs\${Tag}_$name.log" -Pattern 'R10_FRAME|R11_|Error|Traceback' | % { $_.Line } | Out-File -Append "logs\${Tag}_progress.txt" }
"ALLDONE $(Get-Date -Format o)" | Out-File -Append "logs\${Tag}_progress.txt"
