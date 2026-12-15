# deploy-gas.ps1 — Build + (optionally) push + redeploy the GAS portfolio.
# RULE (2026-12-15): bản online chỉ thay thế khi user nói rõ "golive".
#   Mặc định (không -Golive): build local + verify markers + THÔI — chạy để
#   test trên máy, không chạm Google.
#   .\deploy-gas.ps1 -Golive  : mới push + redeploy lên deployment id hiện
#   tại (.clasp-deploy-id.txt) — URL /exec giữ nguyên vĩnh viễn.
param([switch]$Golive)
$ErrorActionPreference = "Stop"
$here = $MyInvocation.MyCommand.Path | Split-Path -Parent

Write-Host "1/4 build warm-editorial…"
& python "C:\Workspace\personal\portfolio\warm-editorial\build.py"
if ($LASTEXITCODE -ne 0) { throw "warm build failed" }

Write-Host "2/4 refresh gas\index.html + preflight…"
& python (Join-Path $here "build.py")   # có sẵn assert: route marker, {{, >=30 img
if ($LASTEXITCODE -ne 0) { throw "gas build failed" }

if (-not $Golive) {
    Write-Host "LOCAL-ONLY: build xong, KHÔNG deploy (thiếu -Golive). Verify local bằng browser."
    exit 0
}

Write-Host "3/4 clasp push (golive)…"
Push-Location $here
& npx @google/clasp push --force
if ($LASTEXITCODE -ne 0) { Pop-Location; throw "clasp push failed" }

Write-Host "4/4 redeploy SAME deployment (URL không đổi)…"
$idFile = Join-Path $here ".clasp-deploy-id.txt"
if (-not (Test-Path $idFile)) { Pop-Location; throw "missing .clasp-deploy-id.txt — không tự tạo deployment mới (link phải cố định)" }
$DeploymentId = (Get-Content $idFile -Raw).Trim()
& npx @google/clasp deploy -i $DeploymentId -d "golive $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
if ($LASTEXITCODE -ne 0) { Pop-Location; throw "clasp redeploy failed" }
Pop-Location

Write-Host "Deployed. Smoke test: python C:\Workspace\personal\infrastructure\verify-gas.py"
