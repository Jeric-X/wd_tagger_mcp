$ErrorActionPreference = "Stop"

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptRoot
$ConfigPath = Join-Path $ProjectRoot "config.toml"
$LogDir = Join-Path $ProjectRoot "logs"
$LogPath = Join-Path $LogDir "wd14-mcp.log"
$TranscriptLog = Join-Path $LogDir "wd14-mcp-transcript.log"
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$TranscriptStarted = $false

try {
    Start-Transcript -Path $TranscriptLog -Append | Out-Null
    $TranscriptStarted = $true
}
catch {
    Add-Content -Path $LogPath -Value "[$(Get-Date -Format "yyyy-MM-dd HH:mm:ss")] Failed to start transcript: $($_.Exception.Message)"
}

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogPath -Value "[$timestamp] $Message"
}

function Get-ConfiguredPort {
    $content = Get-Content -Raw -Path $ConfigPath
    $match = [regex]::Match($content, "(?m)^\s*port\s*=\s*(\d+)\s*$")
    if (-not $match.Success) {
        throw "Cannot find server port in config.toml"
    }
    return [int]$match.Groups[1].Value
}

function Test-PortListening {
    param([int]$Port)
    try {
        $client = [System.Net.Sockets.TcpClient]::new()
        $asyncResult = $client.BeginConnect("127.0.0.1", $Port, $null, $null)
        $connected = $asyncResult.AsyncWaitHandle.WaitOne(500, $false)
        if ($connected) {
            $client.EndConnect($asyncResult)
        }
        $client.Close()
        return $connected
    }
    catch {
        return $false
    }
}

try {
    $port = Get-ConfiguredPort
    if (Test-PortListening -Port $port) {
        Write-Log "WD14 MCP already appears to be listening on port $port. Nothing to start."
        return
    }

    if (-not (Test-Path $VenvPython)) {
        Write-Log "Missing virtual environment Python: $VenvPython"
        exit 1
    }

    Write-Log "Starting WD14 MCP on port $port."
    Set-Location $ProjectRoot
    $PreviousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & $VenvPython -m wd14_mcp.server --config $ConfigPath *>> $LogPath
    }
    finally {
        $ErrorActionPreference = $PreviousErrorActionPreference
    }
}
catch {
    Write-Log "Startup failed: $($_.Exception.Message)"
    exit 1
}
finally {
    if ($TranscriptStarted) {
        Stop-Transcript | Out-Null
    }
}
