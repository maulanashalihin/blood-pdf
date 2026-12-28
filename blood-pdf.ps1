# blood-pdf launcher for PowerShell (Windows terminal).
# Runs the extensionless blood-pdf script in the same directory via py/python.
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) {
    & py -3 "$PSScriptRoot\blood-pdf" @args
    exit $LASTEXITCODE
}
& python "$PSScriptRoot\blood-pdf" @args
exit $LASTEXITCODE
