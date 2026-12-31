param(
    [string]$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
)

$ErrorActionPreference = 'Stop'
$contextPath = Join-Path $ProjectRoot 'PROJECT_CONTEXT.md'
if (-not (Test-Path -LiteralPath $contextPath)) {
    throw "PROJECT_CONTEXT.md introuvable: $contextPath"
}

Push-Location $ProjectRoot
try {
    $previousErrorAction = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $branch = ((git branch --show-current 2>&1) | Where-Object { $_ -notmatch '^warning:' } | Select-Object -First 1).ToString().Trim()
    if (-not $branch) { $branch = '(branche non déterminée)' }
    $status = @(git status --short 2>&1 | Where-Object { $_ -notmatch '^warning:' -and $_ -notmatch '^error:' })
    $ErrorActionPreference = $previousErrorAction
    $statusText = if ($status.Count) { $status -join "`n" } else { '(arbre de travail propre)' }
    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
    $block = @"
<!-- AGENT_STATUS_START -->
Dernière synchronisation : $timestamp
Branche Git : $branch

Fichiers modifiés/non suivis :
```
$statusText
```
<!-- AGENT_STATUS_END -->
"@

    $content = Get-Content -LiteralPath $contextPath -Raw
    $pattern = '(?s)<!-- AGENT_STATUS_START -->.*?<!-- AGENT_STATUS_END -->'
    $updated = [regex]::Replace($content, $pattern, $block.TrimEnd())
    Set-Content -LiteralPath $contextPath -Value $updated -Encoding utf8
    Write-Host "Contexte synchronisé: $contextPath"
}
finally {
    Pop-Location
}

