[CmdletBinding()]
param(
    [ValidateSet("all", "imagej", "bridge")]
    [string] $Target = "all",
    [string] $Python = "python",
    [switch] $Test
)
$ErrorActionPreference = "Stop"
$buildArgs = @("-B", "-X", "utf8", (Join-Path $PSScriptRoot "build.py"), "--target", $Target)
if ($Test) { $buildArgs += "--test" }
& $Python @buildArgs
if ($LASTEXITCODE -ne 0) { throw "Build failed (exit $LASTEXITCODE)" }
