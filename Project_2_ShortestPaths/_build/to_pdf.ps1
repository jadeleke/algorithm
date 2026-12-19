param([string[]]$Docs)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
  foreach ($d in $Docs) {
    $full = (Resolve-Path $d).Path
    $pdf = [System.IO.Path]::ChangeExtension($full, ".pdf")
    $doc = $word.Documents.Open($full, $false, $true)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.ExportAsFixedFormat($pdf, 17)
    $doc.Close($false)
    "$([System.IO.Path]::GetFileName($pdf)) pages=$pages words=$words"
  }
} finally { $word.Quit() }
