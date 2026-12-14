# Instant serial driver: press a key, it sends immediately (no Enter)
$com  = "COM10"
$baud = 9600
try {
    $p = New-Object System.IO.Ports.SerialPort($com, $baud, [System.IO.Ports.Parity]::None, 8, [System.IO.Ports.StopBits]::One)
    $p.ReadTimeout = 50
    $p.Open()
} catch {
    Write-Host ("OPEN FAILED: " + $_.Exception.Message) -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""
Write-Host ("Port " + $com + " opened (" + $baud + ", 8, N, 1)") -ForegroundColor Green
Write-Host "Keys: F forward | B back | L left | R right | Q spin-left | E spin-right | S stop | 1-9 speed" -ForegroundColor Cyan
Write-Host "Press ESC to quit" -ForegroundColor DarkGray
Write-Host ""
while ($true) {
    if ([Console]::KeyAvailable) {
        $k = [Console]::ReadKey($true)
        if ($k.Key -eq 'Escape') { break }
        $ch = $k.KeyChar
        if ($ch -ne [char]0) {
            $p.Write([string]$ch)
            Write-Host ("-> " + $ch) -ForegroundColor Yellow
        }
    }
    try {
        $n = $p.BytesToRead
        if ($n -gt 0) {
            $buf = New-Object byte[] $n
            $p.Read($buf, 0, $n) | Out-Null
            $s = [System.Text.Encoding]::ASCII.GetString($buf)
            Write-Host ("ECHO: " + $s) -ForegroundColor Green
        }
    } catch { }
    Start-Sleep -Milliseconds 15
}
$p.Close()
Write-Host "Port closed" -ForegroundColor Green
