# Regenera la página desde el XML y la hoja XSL. No necesita instalar programas.
$ErrorActionPreference = 'Stop'
$editionDirectory = $PSScriptRoot
$xmlPath = Join-Path $editionDirectory 'FrutosDigital_facs_M.xml'
$xslPath = Join-Path $editionDirectory 'frutos.xsl'
$htmlPath = Join-Path $editionDirectory 'index.html'
$temporaryPath = Join-Path $editionDirectory 'index.nuevo.html'
$transform = [System.Xml.Xsl.XslCompiledTransform]::new()
$readerSettings = [System.Xml.XmlReaderSettings]::new()
$readerSettings.DtdProcessing = [System.Xml.DtdProcessing]::Prohibit
$readerSettings.XmlResolver = $null
$stylesheetReader = [System.Xml.XmlReader]::Create($xslPath, $readerSettings)
try {
    $transform.Load($stylesheetReader, [System.Xml.Xsl.XsltSettings]::Default, $null)
} finally {
    $stylesheetReader.Dispose()
}
$sourceReader = [System.Xml.XmlReader]::Create($xmlPath, $readerSettings)
$outputWriter = [System.IO.StreamWriter]::new($temporaryPath, $false, [System.Text.UTF8Encoding]::new($false))
try {
    $outputWriter.WriteLine('<!DOCTYPE html>')
    $transform.Transform($sourceReader, $null, $outputWriter)
} finally {
    $outputWriter.Dispose()
    $sourceReader.Dispose()
}
Move-Item -LiteralPath $temporaryPath -Destination $htmlPath -Force
Write-Output 'Edición regenerada. Abre index.html para leerla.'
