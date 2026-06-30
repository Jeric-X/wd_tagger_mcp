$ErrorActionPreference = "Stop"

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptRoot
$LogDir = Join-Path $ProjectRoot "logs"
$LauncherLog = Join-Path $LogDir "start-comfy.log"
$TranscriptLog = Join-Path $LogDir "start-comfy-transcript.log"
$ComfyLog = Join-Path $LogDir "comfyui.log"
$McpStartScript = Join-Path $ScriptRoot "start-wd14-mcp.ps1"
$McpConfigPath = Join-Path $ProjectRoot "config.toml"

$ComfyRoot = "C:\Users\ddjia\Desktop\run\ComfyUI_windows_portable"
$ComfyPython = Join-Path $ComfyRoot "python_embeded\python.exe"
$ComfyMain = Join-Path $ComfyRoot "ComfyUI\main.py"
$ComfyPort = 48000

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$TranscriptStarted = $false

try {
    Start-Transcript -Path $TranscriptLog -Append | Out-Null
    $TranscriptStarted = $true
}
catch {
    Add-Content -Path $LauncherLog -Value "[$(Get-Date -Format "yyyy-MM-dd HH:mm:ss")] Failed to start transcript: $($_.Exception.Message)"
}

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LauncherLog -Value "[$timestamp] $Message"
}

function Get-ConfiguredMcpPort {
    $content = Get-Content -Raw -Path $McpConfigPath
    $match = [regex]::Match($content, "(?m)^\s*port\s*=\s*(\d+)\s*$")
    if (-not $match.Success) {
        throw "Cannot find MCP server port in config.toml"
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

function Wait-Port {
    param(
        [int]$Port,
        [int]$TimeoutSeconds = 45
    )
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-PortListening -Port $Port) {
            return $true
        }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

try {
    $mcpPort = Get-ConfiguredMcpPort
    if (Test-PortListening -Port $mcpPort) {
        Write-Log "WD14 MCP already listening on port $mcpPort."
    }
    else {
        Write-Log "Starting WD14 MCP with $McpStartScript."
        Start-Process -FilePath "powershell.exe" `
            -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $McpStartScript) `
            -WindowStyle Hidden `
            -WorkingDirectory $ProjectRoot

        if (Wait-Port -Port $mcpPort -TimeoutSeconds 60) {
            Write-Log "WD14 MCP is listening on port $mcpPort."
        }
        else {
            Write-Log "Timed out waiting for WD14 MCP on port $mcpPort. Continuing to start ComfyUI."
        }
    }

    if (Test-PortListening -Port $ComfyPort) {
        Write-Log "ComfyUI already listening on port $ComfyPort. Nothing to start."
        return
    }

    if (-not (Test-Path $ComfyPython)) {
        throw "Missing ComfyUI Python: $ComfyPython"
    }
    if (-not (Test-Path $ComfyMain)) {
        throw "Missing ComfyUI main.py: $ComfyMain"
    }

    Write-Log "Starting ComfyUI on port $ComfyPort without browser auto-launch."
    Set-Location $ComfyRoot
    $PreviousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & $ComfyPython -s $ComfyMain `
            --windows-standalone-build `
            --listen 0.0.0.0 `
            --port $ComfyPort `
            --enable-manager `
            --disable-auto-launch *>> $ComfyLog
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
