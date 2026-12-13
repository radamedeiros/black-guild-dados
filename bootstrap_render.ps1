# bootstrap_render.ps1 — baixa Python portavel, renderiza x18 e V4
$ErrorActionPreference = 'Stop'

$PYEMBED = "C:\Users\Public\bg_work\pyembed"
$RENDER = "C:\Users\Public\bg_work\render_tmp"
$FFMPEG = "C:\Users\Public\bg_work\bin\ffmpeg.exe"
$GITHUB_BRANCH = "tmp/v4-assets"

# URLs de narracao (ElevenLabs CDN, validas por ~2 anos)
$NARR_X18 = "https://elevenlabsusercontent.com/database/workspace/3801d8f0085b4fcb98868ca473534b72/content_generation/7C87T2ES8vUmx0hkTN2o/8bw2ZN73Zn1TlQikpMpA/content.mp3?Expires=1797159600&KeyName=assets-cdn-key-1&Signature=uK2sqbWN7EWSE9MuLyKRgRSIA3U="
$NARR_V4  = "https://elevenlabsusercontent.com/database/workspace/3801d8f0085b4fcb98868ca473534b72/content_generation/Z2j4YHPL6lepqr4FYSHR/V7ZaqqV4W0vEOTw1OL8C/content.mp3?Expires=1797159600&KeyName=assets-cdn-key-1&Signature=yyxr31yAq39EZBDhtqFYunZw8EM="

New-Item -ItemType Directory -Force $PYEMBED, $RENDER | Out-Null

# ── 1. Python embeddable AMD64 ──────────────────────────────────────────────
$PY = "$PYEMBED\python.exe"
if (-not (Test-Path $PY)) {
    Write-Host "Baixando Python 3.12.9 embeddable..."
    $zip = "$PYEMBED\py312.zip"
    Invoke-WebRequest "https://www.python.org/ftp/python/3.12.9/python-3.12.9-embed-amd64.zip" -OutFile $zip
    Expand-Archive $zip $PYEMBED -Force
    Remove-Item $zip
    Write-Host "Python extraido."
}

# ── 2. Habilitar pip no embeddable ──────────────────────────────────────────
$pth = "$PYEMBED\python312._pth"
$lines = Get-Content $pth
if ($lines -match '^#import site') {
    ($lines -replace '^#import site', 'import site') | Set-Content $pth
}

if (-not (Test-Path "$PYEMBED\Scripts\pip.exe")) {
    Write-Host "Instalando pip..."
    $getpip = "$PYEMBED\get-pip.py"
    Invoke-WebRequest "https://bootstrap.pypa.io/get-pip.py" -OutFile $getpip
    & $PY $getpip
    Remove-Item $getpip
}

# ── 3. Instalar Pillow ───────────────────────────────────────────────────────
if (-not (& $PY -c "import PIL; print('ok')" 2>&1 | Select-String 'ok')) {
    Write-Host "Instalando Pillow..."
    & $PY -m pip install Pillow
}

# ── 4. Clonar/atualizar repositorio de assets ───────────────────────────────
if (-not (Test-Path "$RENDER\.git")) {
    Write-Host "Clonando assets do GitHub..."
    git clone --branch $GITHUB_BRANCH --depth 1 https://github.com/radamedeiros/black-guild-dados.git $RENDER
} else {
    Write-Host "Atualizando assets..."
    Push-Location $RENDER; git pull; Pop-Location
}

# ── 5. Baixar narracoes ──────────────────────────────────────────────────────
$n18 = "$RENDER\x18\narration.mp3"
if (-not (Test-Path $n18)) {
    Write-Host "Baixando narracao x18..."
    Invoke-WebRequest $NARR_X18 -OutFile $n18
}
$nv4 = "$RENDER\piratas\narration_v4.mp3"
if (-not (Test-Path $nv4)) {
    Write-Host "Baixando narracao V4..."
    Invoke-WebRequest $NARR_V4 -OutFile $nv4
}

# ── 6. Render x18 ───────────────────────────────────────────────────────────
Write-Host "`n=== RENDERIZANDO x18 ==="
$env:IN  = "$RENDER\x18"
$env:OUT = "$RENDER\x18\out"
$env:FFMPEG = $FFMPEG
New-Item -ItemType Directory -Force $env:OUT | Out-Null
& $PY -I "$RENDER\x18\render_x18_pc.py"
Write-Host "x18 pronto: $RENDER\x18\out\final_x18.mp4"

# ── 7. Render V4 ────────────────────────────────────────────────────────────
Write-Host "`n=== RENDERIZANDO V4 ==="
$env:IN  = "$RENDER\piratas"
$env:OUT = "$RENDER\piratas\out"
$env:FFMPEG = $FFMPEG
New-Item -ItemType Directory -Force $env:OUT | Out-Null
& $PY -I "$RENDER\piratas\render_v4_pc.py"
Write-Host "V4 pronto: $RENDER\piratas\out\final_v4.mp4"

Write-Host "`n✓ Renders concluidos!"
Write-Host "  x18: $RENDER\x18\out\final_x18.mp4"
Write-Host "  V4:  $RENDER\piratas\out\final_v4.mp4"
