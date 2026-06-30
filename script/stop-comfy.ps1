$ErrorActionPreference = "Stop"

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptRoot
$ConfigPath = Join-Path $ProjectRoot "config.toml"
$LogDir = Join-Path $ProjectRoot "logs"
$LogPath = Join-Path $LogDir "stop-comfy.log"
$TranscriptLog = Join-Path $LogDir "stop-comfy-transcript.log"
$ComfyPort = 48000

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

function Get-ConfiguredMcpPort {
    $content = Get-Content -Raw -Path $ConfigPath
    $match = [regex]::Match($content, "(?m)^\s*port\s*=\s*(\d+)\s*$")
    if (-not $match.Success) {
        throw "Cannot find MCP server port in config.toml"
    }
    return [int]$match.Groups[1].Value
}

function Stop-ListenerOnPort {
    param(
        [int]$Port,
        [string]$Name
    )

    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if (-not $connections) {
        Write-Log "No $Name listener found on port $Port."
        return
    }

    $processIds = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($processId in $processIds) {
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        if ($process) {
            Write-Log "Stopping $Name process $processId ($($process.ProcessName)) on port $Port."
        }
        else {
            Write-Log "Stopping $Name process $processId on port $Port."
        }
        Stop-Process -Id $processId -Force
    }
}

try {
    $mcpPort = Get-ConfiguredMcpPort
    Stop-ListenerOnPort -Port $mcpPort -Name "WD14 MCP"
    Stop-ListenerOnPort -Port $ComfyPort -Name "ComfyUI"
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

