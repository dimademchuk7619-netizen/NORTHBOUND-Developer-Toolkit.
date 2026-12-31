# Run the toolkit from a source checkout. Set NBTK_NO_COPY=1 to keep the clipboard untouched.
$root = Split-Path -Parent $PSScriptRoot
$paths = @((Join-Path $root 'python'), $root)
if ($env:PYTHONPATH) { $paths += $env:PYTHONPATH }
$oldPythonPath = $env:PYTHONPATH
$env:PYTHONPATH = $paths -join [IO.Path]::PathSeparator
$python = if ($env:PYTHON) { $env:PYTHON } else { 'python' }
$arguments = @()
if (-not $env:NBTK_NO_COPY) { $arguments += '--copy' }
$arguments += $args
try {
    & $python -m nbtk @arguments
    $code = $LASTEXITCODE
} finally {
    $env:PYTHONPATH = $oldPythonPath
}
exit $code
