param(
  [ValidateSet("project", "global")]
  [string]$Mode = "project",
  [string]$TargetDir = (Get-Location).Path,
  [ValidateSet("opencode", "antigravity", "dsh", "all")]
  [string]$Harness = "opencode",
  [switch]$ForceConfig,
  [switch]$OpencodeV1,
  [switch]$ApplyDshProfiles,
  [ValidateSet("full", "minimal", "web", "systems")]
  [string]$Profile = "full"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$HorusVersion = if (Test-Path (Join-Path $ScriptDir "VERSION")) {
  (Get-Content -TotalCount 1 (Join-Path $ScriptDir "VERSION")).Trim()
} else {
  "0.12.0"
}

function Copy-JsoncAsStrictJson {
  param(
    [string]$SourcePath,
    [string]$DestPath,
    [string]$ContextModeServerPath = ""
  )
  $lines = Get-Content -Path $SourcePath -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*//' }
  $cleaned = ($lines -join "`n") -replace ',(\s*[}\]])', '$1'
  if ($ContextModeServerPath) {
    $escaped = $ContextModeServerPath.Replace('\', '/')
    $cleaned = $cleaned.Replace('.opencode/context-mode/server.js', $escaped)
  }
  # Validate JSON before writing
  $null = $cleaned | ConvertFrom-Json
  [System.IO.File]::WriteAllText($DestPath, $cleaned + "`n", [System.Text.UTF8Encoding]::new($false))
}

function Backup-File {
  param([string]$Path)
  $dst = "$Path.bak"
  $n = 1
  while (Test-Path $dst) {
    $dst = "$Path.bak$n"
    $n++
  }
  Copy-Item $Path $dst
  return $dst
}

function Invoke-HarnessAdapter {
  param([string]$AdapterName)
  $pyCmd = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } elseif (Get-Command python3 -ErrorAction SilentlyContinue) { "python3" } else { throw "Python 3.8+ is required to install the $AdapterName harness adapter." }
  $argsList = @(
    (Join-Path $ScriptDir "scripts/install_harness.py"),
    "--harness", $AdapterName,
    "--mode", $Mode,
    "--target-dir", $TargetDir,
    "--profile", $Profile
  )
  if ($ForceConfig) { $argsList += "--force-config" }
  if ($ApplyDshProfiles) { $argsList += "--apply-dsh-profiles" }
  & $pyCmd @argsList
  if ($LASTEXITCODE -ne 0) { throw "Harness adapter install failed for $AdapterName (exit $LASTEXITCODE)." }
}

if ($Harness -eq "opencode" -or $Harness -eq "all") {
  if ($Mode -eq "global") {
    $Base = Join-Path $HOME ".config/opencode"
    $Cfg  = $Base
  } else {
    $Base = Join-Path $TargetDir ".opencode"
    $Cfg  = $TargetDir
  }

  New-Item -ItemType Directory -Force -Path $Base, (Join-Path $Cfg "scripts") | Out-Null
  $havePython = [bool](Get-Command python -ErrorAction SilentlyContinue)
  if ($havePython) {
    # Overlay copy: nothing is deleted, and any file that differs is backed up first.
    $copyArgs = @(
      (Join-Path $ScriptDir "scripts/install_harness.py"),
      "--harness", "opencode", "--mode", $Mode, "--target-dir", $TargetDir,
      "--profile", $Profile
    )
    if ($OpencodeV1) { $copyArgs += "--opencode-v1" }
    & python @copyArgs
    if ($LASTEXITCODE -ne 0) { throw "OpenCode file install failed (exit $LASTEXITCODE)." }
  } else {
    if ($OpencodeV1 -or $Mode -eq "global" -or $Profile -ne "full") { throw "Python 3.8+ is required for global, -OpencodeV1, and non-full -Profile installs (profile filtering needs the Python copier)." }
    # Without Python: snapshot whatever is already there, then overlay.
    $stamp = Join-Path $Base ("horus-backup/" + (Get-Date -Format "yyyyMMdd-HHmmss") + "-$PID")
    foreach ($d in "agents", "skills", "commands", "context-mode", "dashboard") {
      $dir = Join-Path $Base $d
      if (Test-Path $dir) {
        New-Item -ItemType Directory -Force -Path $stamp | Out-Null
        Copy-Item -Recurse $dir (Join-Path $stamp $d)
        Write-Host "Backed up $dir to $(Join-Path $stamp $d)"
      }
      New-Item -ItemType Directory -Force -Path $dir | Out-Null
      Copy-Item -Recurse -Force (Join-Path $ScriptDir ".opencode/$d/*") $dir
    }
    foreach ($s in "sync_upstream.py", "validate_horus.py", "migrate-opencode-db.py", "horus_foundry.py", "horus_todo.py", "install_harness.py", "doctor.py", "gen_skills_index.py", "benchmark_catalog.py", "bump_version.py") {
      Copy-Item -Force (Join-Path $ScriptDir "scripts/$s") (Join-Path $Cfg "scripts/$s")
    }
  }

  $configSrc = if ($OpencodeV1) { "opencode.v1.json" } else { "opencode.jsonc" }
  $ctxServer = if ($Mode -eq "global") { Join-Path $Base "context-mode/server.js" } else { "" }

  foreach ($f in "AGENTS.md", $configSrc) {
    $destFile = Join-Path $Cfg $f
    $writeStrictJson = $false

    if ($f -eq "opencode.v1.json") {
      $destFile = Join-Path $Cfg "opencode.json"
      $writeStrictJson = $true
      if (Test-Path (Join-Path $Cfg "opencode.jsonc")) {
        Write-Host "Skipped $destFile (opencode.jsonc already exists; merge opencode.v1.json by hand)"
        continue
      }
    } elseif ($f -eq "opencode.jsonc" -and $Mode -eq "global") {
      $existingJson = Join-Path $Cfg "opencode.json"
      if (Test-Path $existingJson) {
        Write-Host "Skipped $destFile (opencode.json already exists; add permissions manually)"
        continue
      }
      $destFile = $existingJson
      $writeStrictJson = $true
    }

    $srcFile = Join-Path $ScriptDir $f
    if (Test-Path $destFile) {
      if ($ForceConfig) {
        $saved = Backup-File $destFile
        if ($writeStrictJson) {
          Copy-JsoncAsStrictJson -SourcePath $srcFile -DestPath $destFile -ContextModeServerPath $ctxServer
        } else {
          Copy-Item -Force $srcFile $destFile
        }
        Write-Host "Updated $destFile (backup saved to $saved)"
      } else {
        Write-Host "Kept existing $destFile (pass -ForceConfig to upgrade with .bak backup)"
        $rulesVersion = [regex]::Match((Get-Content -TotalCount 1 (Join-Path $ScriptDir "AGENTS.md")), 'v([0-9.]+)\)').Groups[1].Value
        $currentRules = "Horus Super Agent Harness Rules.*v" + [regex]::Escape($rulesVersion) + "\)"
        if ($f -eq "AGENTS.md" -and -not (Select-String -Quiet -Pattern $currentRules $destFile)) {
          if (Select-String -Quiet -SimpleMatch "Horus" $destFile) {
            Write-Warning "$destFile is from an older Horus and lacks the always-on rules of this release. Copy the new AGENTS.md over it by hand. (-ForceConfig also does this, but replaces your other config files too, keeping .bak copies.)"
          } else {
            Write-Warning "$destFile is your own file and has no Horus rules, so the always-on behaviour is not active. Append the Horus AGENTS.md to it by hand."
          }
        }
      }
    } else {
      if ($writeStrictJson) {
        Copy-JsoncAsStrictJson -SourcePath $srcFile -DestPath $destFile -ContextModeServerPath $ctxServer
      } else {
        Copy-Item $srcFile $destFile
      }
    }
  }

  if ($Mode -eq "global" -and $havePython) {
    python (Join-Path $ScriptDir "scripts/install_harness.py") --harness opencode-global --mode global --target-dir $Base
  }
  Write-Host "Installed Horus v$HorusVersion ($Mode) to $Base"

  if (Get-Command python -ErrorAction SilentlyContinue) {
    python (Join-Path $Cfg "scripts/validate_horus.py") --harness opencode
  }
}

if ($Harness -eq "antigravity" -or $Harness -eq "all") {
  Invoke-HarnessAdapter -AdapterName "antigravity"
}

if ($Harness -eq "dsh" -or $Harness -eq "all") {
  Invoke-HarnessAdapter -AdapterName "dsh"
}

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host "Note: Horus Context Mode MCP requires Node.js >= 22.5.0 (built-in node:sqlite)."
} else {
  $nodeVer = (node -v 2>$null) -replace '^v', ''
  $parts = $nodeVer.Split('.')
  if ($parts.Length -ge 2 -and (([int]$parts[0] -lt 22) -or ([int]$parts[0] -eq 22 -and [int]$parts[1] -lt 5))) {
    Write-Host "Note: Horus Context Mode MCP requires Node.js >= 22.5.0 (found v$nodeVer)."
  }
}
if (-not (Get-Command graphify -ErrorAction SilentlyContinue)) {
  Write-Host 'Note: Graphify CLI not found (AST knowledge graphs):  uv tool install --upgrade "graphifyy[mcp]"'
}
if (Get-Command python -ErrorAction SilentlyContinue) {
  cmd /c "python -c ""import playwright"" >nul 2>&1"
  if ($LASTEXITCODE -ne 0) {
    Write-Host "Note: 'webapp-testing' needs Playwright:  pip install playwright; python -m playwright install chromium"
  }
}
