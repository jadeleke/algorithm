param([string]$Pptx, [string]$OutDir, [string]$Pdf = "")
# Export each slide to PNG (and optionally the deck to PDF) with PowerPoint COM.
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force $OutDir | Out-Null
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open((Resolve-Path $Pptx).Path, $true, $false, $false)
    $i = 1
    foreach ($s in $pres.Slides) { $s.Export((Join-Path (Resolve-Path $OutDir).Path ("slide{0:D2}.png" -f $i)), "PNG", 1600, 900); $i++ }
    if ($Pdf) { $pres.SaveAs($Pdf, 32) }
    $pres.Close()
    "exported $($i-1) slides"
} finally { $app.Quit() }
