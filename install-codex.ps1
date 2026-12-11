# One-line installer for Codex Desktop (Windows PowerShell)
$ErrorActionPreference = "Stop"
$Dest = Join-Path $env:USERPROFILE ".codex\pets"
$BaseUrl = "https://raw.githubusercontent.com/SHOCKY47/soundwave-tfp-pet/main/pets/codex-v2"
$Slug = "soundwave-tfp-s5"

$target = Join-Path $Dest $Slug
Write-Host "Installing $Slug -> $target ..."
New-Item -ItemType Directory -Force -Path $target | Out-Null
Invoke-WebRequest -UseBasicParsing "$BaseUrl/$Slug/pet.json" -OutFile (Join-Path $target "pet.json")
Invoke-WebRequest -UseBasicParsing "$BaseUrl/$Slug/spritesheet.webp" -OutFile (Join-Path $target "spritesheet.webp")

Write-Host "`nDone! Restart or refresh Codex Desktop pet picker to select Soundwave (TFP · S5)."
