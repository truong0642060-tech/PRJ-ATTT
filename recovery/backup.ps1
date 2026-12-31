$ErrorActionPreference = "Stop"

$container = "tv3-recovery-lab-postgres-1"
$database = "keycloak"
$dbUser = "keycloak"

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = Join-Path $PSScriptRoot "backups"

New-Item -ItemType Directory `
    -Path $backupDir -Force | Out-Null

$backupFile = Join-Path $backupDir "keycloak_$timestamp.dump"
$tempFile = "/tmp/keycloak_$timestamp.dump"

Write-Host "Starting backup..."

docker exec $container pg_dump `
    -U $dbUser `
    -d $database `
    -Fc `
    -f $tempFile

if ($LASTEXITCODE -ne 0) {
    throw "Database backup failed."
}

docker cp "${container}:${tempFile}" $backupFile

if ($LASTEXITCODE -ne 0) {
    throw "Cannot copy backup file."
}

docker exec $container rm -f $tempFile

if ((Get-Item $backupFile).Length -eq 0) {
    throw "Backup file is empty."
}

Write-Host "Backup completed successfully!" -ForegroundColor Green
Write-Host "Backup file: $backupFile"

Get-Item $backupFile |
    Select-Object Name, Length, LastWriteTime