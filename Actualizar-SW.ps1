# Actualiza la huella de caché del service worker (sw.js) tras cambiar el CSS, el JS o el HTML.
# La huella son los primeros 12 caracteres hexadecimales del SHA-256 de frutos.css + frutos.js + index.html
# (en ese orden). Si cambia, quien instaló la edición como PWA recibe la versión nueva en su próximo uso.
# Con -Android copia además los archivos web a la carcasa de Android (ver android/COMO_COMPILAR.md).
# Uso: powershell -ExecutionPolicy Bypass -File .\Actualizar-SW.ps1 [-Android]
param([switch]$Android)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$sha = [System.Security.Cryptography.SHA256]::Create()
foreach ($name in 'frutos.css', 'frutos.js', 'index.html') {
    $bytes = [System.IO.File]::ReadAllBytes((Join-Path $root $name))
    [void]$sha.TransformBlock($bytes, 0, $bytes.Length, $null, 0)
}
[void]$sha.TransformFinalBlock([byte[]]@(), 0, 0)
$hex = -join ($sha.Hash | ForEach-Object { $_.ToString('x2') })
$cacheName = 'frutos-' + $hex.Substring(0, 12)
$swPath = Join-Path $root 'sw.js'
$utf8 = [System.Text.UTF8Encoding]::new($false)
$text = [System.IO.File]::ReadAllText($swPath, $utf8)
$updated = [regex]::Replace($text, "CACHE_NAME = 'frutos-[0-9a-f]+'", "CACHE_NAME = '$cacheName'")
if ($updated -eq $text) { Write-Output "sw.js ya tenía la huella $cacheName" }
else { [System.IO.File]::WriteAllText($swPath, $updated, $utf8); Write-Output "sw.js actualizado: $cacheName" }
if ($Android) {
    $assets = Join-Path $root 'android\app\src\main\assets\frutos'
    foreach ($name in 'frutos.css', 'frutos.js', 'sw.js') { Copy-Item (Join-Path $root $name) (Join-Path $assets $name) -Force }
    # El HTML de la carcasa no lleva la colación (pesa casi 20 MB): su enlace apunta a GitHub Pages.
    $html = [System.IO.File]::ReadAllText((Join-Path $root 'index.html'), $utf8)
    $html = $html.Replace('href="colacion.html"', 'href="https://estebanaeiou.github.io/FrutosDigital2.0/colacion.html" target="_blank" rel="noopener noreferrer"')
    [System.IO.File]::WriteAllText((Join-Path $assets 'index.html'), $html, $utf8)
    Write-Output 'Carcasa de Android sincronizada.'
}
