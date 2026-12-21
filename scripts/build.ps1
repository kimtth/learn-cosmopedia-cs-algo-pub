param(
    [ValidateSet('doctor', 'validate', 'prepare-review', 'render', 'clean', 'test')]
    [string]$Command = 'doctor',
    [switch]$Sample,
    [switch]$Publish,
    [string]$Date = (Get-Date -Format 'yyyy-MM-dd')
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    if ($Command -eq 'test') {
        & uv run --locked python -m unittest discover -s tests -v
    } else {
        $arguments = @('run', '--locked', 'python', 'scripts\encyclopedia.py', $Command, '--date', $Date)
        if ($Sample) { $arguments += '--sample' }
        if ($Publish) { $arguments += '--publish' }
        & uv @arguments
    }
    if ($LASTEXITCODE -ne 0) { throw "Encyclopedia command failed (exit $LASTEXITCODE)." }
} finally {
    Pop-Location
}
