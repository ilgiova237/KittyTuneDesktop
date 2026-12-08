param([Parameter(Mandatory=$true)][ValidateSet('prepare','inspect','exercise')][string]$Stage)
$ErrorActionPreference = 'Stop'
$env:RUNNER_KIND = $env:RUNNER_ENVIRONMENT
$root = Join-Path $env:RUNNER_TEMP 'kittytune-install-smoke'
New-Item -ItemType Directory -Force $root | Out-Null
Start-Transcript -Path (Join-Path $root "$Stage.log") -Force
try {
    if ($Stage -eq 'prepare') {
        & python -m unittest discover -s packaging/install-checks/tests -v
        if ($LASTEXITCODE) { throw 'Installer unit tests failed' }
    }
    $stageArgs = @('--kind','msi','--from-tag',$env:FROM_TAG,'--to-tag',$env:TO_TAG)
    if ($Stage -eq 'prepare') { $stageArgs += '--prepare-only' }
    if ($Stage -eq 'inspect') { $stageArgs += '--inspect-only' }
    & python -u packaging/install-checks/smoke.py @stageArgs
    if ($LASTEXITCODE) { throw "Windows $Stage phase failed with exit $LASTEXITCODE" }
} finally {
    Stop-Transcript
}
