$ErrorActionPreference = "Stop"

$container = "tv3-recovery-lab-postgres-1"
$dbUser = "keycloak"

$restoreDb = "keycloak_restore_test"
$backupDir = Join-Path $PSScriptRoot "backups"

$backup = Get-ChildItem $backupDir -Filter "*.dump" |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if (-not $backup) {
    throw "No backup file found."
}

$timer = [System.Diagnostics.Stopwatch]::StartNew()

Write-Host "Restoring from: $($backup.Name)"

docker cp "$($backup.FullName)" "${container}:/tmp/restore.dump"

if ($LASTEXITCODE -ne 0) {
    throw "Cannot copy backup file."
}

try {
    docker exec $container createdb -U $dbUser $restoreDb

    if ($LASTEXITCODE -ne 0) {
        throw "Cannot create test database."
    }

    docker exec $container pg_restore `
        -U $dbUser `
        -d $restoreDb `
        --exit-on-error `
        /tmp/restore.dump

    if ($LASTEXITCODE -ne 0) {
        throw "Restore failed."
    }

    $timer.Stop()

    Write-Host "Restore completed successfully!" -ForegroundColor Green
    Write-Host "Database: $restoreDb"
    Write-Host "Recovery time: $($timer.Elapsed.TotalSeconds) seconds"
}
finally {
    docker exec $container rm -f /tmp/restore.dump
}