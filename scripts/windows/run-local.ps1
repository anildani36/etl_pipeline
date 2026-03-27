$ErrorActionPreference = "Stop"

docker compose stop server client

docker compose rm -f server client

$dbStatus = docker compose ps db | Select-String "Up"

if (-not $dbStatus) {
    docker compose up --build -d db
}

docker compose up --build server client
