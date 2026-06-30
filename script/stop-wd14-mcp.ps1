$ErrorActionPreference = "Stop"

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptRoot
$ConfigPath = Join-Path $ProjectRoot "config.toml"
$LogDir = Join-Path $ProjectRoot "logs"
$LogPath = Join-Path $LogDir "wd14-mcp.log"
$TranscriptLog = Join-Path $LogDir "stop-wd14-mcp-transcript.log"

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

try {
    $content = Get-Content -Raw -Path $ConfigPath
    $match = [regex]::Match($content, "(?m)^\s*port\s*=\s*(\d+)\s*$")
    if (-not $match.Success) {
        throw "Cannot find server port in config.toml"
    }

    $port = [int]$match.Groups[1].Value
    $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue

    if (-not $connections) {
        Write-Log "No WD14 MCP listener found on port $port."
        return
    }

    $processIds = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($processId in $processIds) {
        Write-Log "Stopping WD14 MCP process $processId on port $port."
        Stop-Process -Id $processId -Force
    }
}
catch {
    Write-Log "Stop failed: $($_.Exception.Message)"
    exit 1
}
finally {
    if ($TranscriptStarted) {
        Stop-Transcript | Out-Null
    }
}
