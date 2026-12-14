# Serial console for STM32 (auto-detect CH340, auto-reconnect)
# Commands: F/B/L/R/Q/E/S, 1-9 speed, 0 motor self-test, K track view (60s), exit

$baud = 9600
$script:p = $null

function Find-Com {
    $dev = Get-CimInstance Win32_PnPEntity -ErrorAction SilentlyContinue |
           Where-Object { $_.Name -match '\((COM\d+)\)' -and $_.Name -match 'CH340|USB-SERIAL' } |
           Select-Object -First 1
    if ($dev -and $dev.Name -match '\((COM\d+)\)') { return $matches[1] }
    $ports = [System.IO.Ports.SerialPort]::GetPortNames()
    if ($ports.Count -ge 1) { return $ports[0] }
    return $null
}

function Open-Port {
    $com = Find-Com
    if (-not $com) { return $false }
    try {
        $sp = New-Object System.IO.Ports.SerialPort($com, $baud, [System.IO.Ports.Parity]::None, 8, [System.IO.Ports.StopBits]::One)
        $sp.ReadTimeout = 200
        $sp.Open()
        $script:p = $sp
        Write-Host ("Port " + $com + " opened (" + $baud + ", 8, N, 1)") -ForegroundColor Green
        return $true
    } catch {
        return $false
    }
}

function Close-Port {
    if ($script:p) {
        try { $script:p.Close() } catch { }
        try { $script:p.Dispose() } catch { }
        $script:p = $null
    }
}

Write-Host ""
Write-Host "F/B/L/R move | Q/E spin | S stop | 1-9 speed | 0 motor self-test | K track view | exit" -ForegroundColor Cyan
Write-Host ""

while ($true) {
    # make sure the port is open
    if (-not $script:p -or -not $script:p.IsOpen) {
        if (-not (Open-Port)) {
            Write-Host "waiting for CH340 ... plug it in" -ForegroundColor DarkYellow
            Start-Sleep -Seconds 2
            continue
        }
    }

    # flush anything waiting
    try {
        $r = $script:p.ReadExisting()
        if ($r) { Write-Host $r -NoNewline -ForegroundColor Green }
    } catch {
        Write-Host "port lost, reconnecting ..." -ForegroundColor Yellow
        Close-Port
        continue
    }

    $cmd = Read-Host "cmd"
    if ($null -eq $cmd) { break }
    $cmd = $cmd.Trim()
    if ($cmd -eq "exit") { break }
    if ($cmd.Length -eq 0) { continue }

    $ok = $true
    foreach ($ch in $cmd.ToCharArray()) {
        try {
            $script:p.Write([string]$ch)
        } catch {
            $ok = $false
            break
        }
        Start-Sleep -Milliseconds 60
    }

    if (-not $ok) {
        Write-Host "port lost while sending, reconnecting ..." -ForegroundColor Yellow
        Close-Port
        continue
    }

    if ($cmd -eq "K" -or $cmd -eq "k") {
        Write-Host "--- track view, 60 seconds (wait for it to end) ---" -ForegroundColor Yellow
        $end = (Get-Date).AddSeconds(60)
        while ((Get-Date) -lt $end) {
            try {
                $s = $script:p.ReadExisting()
                if ($s) { Write-Host $s -NoNewline -ForegroundColor Green }
            } catch {
                Write-Host ""
                Write-Host "port lost, reconnecting ..." -ForegroundColor Yellow
                Close-Port
                break
            }
            Start-Sleep -Milliseconds 50
        }
        Write-Host ""
        Write-Host "--- view ended (K is a TOGGLE: sending K again turns it OFF) ---" -ForegroundColor DarkGray
    }
    else {
        Start-Sleep -Milliseconds 200
        try {
            $r = $script:p.ReadExisting()
            if ($r) { Write-Host ("ECHO: " + $r) -ForegroundColor Yellow }
        } catch {
            Write-Host "port lost, reconnecting ..." -ForegroundColor Yellow
            Close-Port
        }
    }
}

Close-Port
Write-Host "Port closed" -ForegroundColor Green
