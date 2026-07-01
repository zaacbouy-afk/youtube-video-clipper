# ponytail: EAP must stay Continue - claude.exe writes warnings to stderr, and
# PS5.1 + Stop + *> turns those into terminating NativeCommandErrors (killed runs).
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot

$prompt = Get-Content -Raw ".\factory_cycle_prompt.txt"
$stamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
New-Item -ItemType Directory -Force -Path "logs" | Out-Null
$log = "logs\cycle_$stamp.log"

# $null | ... closes stdin so the CLI doesn't stall waiting for piped input.
# Swap this line for another AI coding CLI's headless invocation if you're not
# using Claude Code - factory_cycle_prompt.txt itself is tool-agnostic.
$null | & claude -p $prompt `
    --allowedTools "Bash Read Edit Write Glob Grep" `
    --permission-mode acceptEdits `
    *> $log
