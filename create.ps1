$dirs = @(
    "backend/config",
    "backend/services",
    "backend/models",
    "backend/db",
    "backend/routes",
    "backend/utils",
    "frontend/public",
    "frontend/src/components",
    "frontend/src/services",
    "data",
    "tokens",
    "logs",
    "DOCS"
)

foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
}

$files = @(
    "backend/__init__.py",
    "backend/config/__init__.py",
    "backend/services/__init__.py",
    "backend/models/__init__.py",
    "backend/db/__init__.py",
    "backend/routes/__init__.py",
    "backend/utils/__init__.py",
    "data/.gitkeep",
    "tokens/.gitkeep",
    "logs/.gitkeep"
)

foreach ($file in $files) {
    New-Item -ItemType File -Path $file -Force | Out-Null
}

Write-Host "✅ Structure created!"
