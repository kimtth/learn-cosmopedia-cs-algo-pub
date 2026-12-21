
param(
    [string]$Source = ".",
    [string]$Output = "svg-gallery.html",
    [switch]$Recurse
)

$sourcePath = (Resolve-Path $Source).Path
$outputPath = Join-Path (Get-Location).Path $Output

$searchParams = @{
    Path = $sourcePath
    Filter = "*.svg"
    File = $true
}

if ($Recurse) {
    $searchParams.Recurse = $true
}

$files = Get-ChildItem @searchParams | Sort-Object Name

$items = foreach ($file in $files) {
    $relativePath = [System.IO.Path]::GetRelativePath(
        (Get-Location).Path, $file.FullName
    ).Replace('\', '/')

    $svg = [System.IO.File]::ReadAllText($file.FullName)

    $width = if ($svg -match 'width=["'']([^"'']+)') {
        $Matches[1]
    } else { "auto" }

    $height = if ($svg -match 'height=["'']([^"'']+)') {
        $Matches[1]
    } else { "auto" }

    $name = [System.Net.WebUtility]::HtmlEncode($file.Name)
    $url = [System.Net.WebUtility]::HtmlEncode(
        [System.Uri]::new($file.FullName).AbsoluteUri
    )

    @"
    <article class="item">
        <div class="preview">
            <img src="$url" loading="lazy" alt="$name"
                 onclick="showImage(this.src)">
        </div>
        <div class="info">
            <strong>$name</strong>
            <small>$width × $height</small>
        </div>
    </article>
"@
}

$html = @"
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SVG Gallery</title>
<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    padding: 28px;
    font-family: "Segoe UI", Arial, sans-serif;
    background: #ffffff;
    color: #242424;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
}

h1 { font-size: 24px; }

.gallery {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 18px;
}

.item {
    background: #ffffff;
    border: 1px solid #e5e5e5;
    border-radius: 8px;
    overflow: hidden;
    transition: box-shadow 0.2s;
}

.item:hover {
    box-shadow: 0 3px 12px #00000012;
}

.preview {
    height: 180px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
    background: #f8f9fa;
}

.preview img {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    cursor: zoom-in;
}

.info {
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 5px;
    overflow-wrap: anywhere;
}

small { color: #777777; }

#modal {
    display: none;
    position: fixed;
    inset: 0;
    background: #00000099;
    align-items: center;
    justify-content: center;
    cursor: zoom-out;
}

#modal img {
    max-width: 90vw;
    max-height: 90vh;
    background: white;
}
</style>
</head>
<body>
<header>
    <h1>SVG Gallery</h1>
    <span>$($files.Count) SVG files</span>
</header>
<main class="gallery">
$($items -join "`n")
</main>
<div id="modal" onclick="this.style.display='none'">
    <img id="large">
</div>
<script>
function showImage(src) {
    document.getElementById('large').src = src;
    document.getElementById('modal').style.display = 'flex';
}
</script>
</body>
</html>
"@

[System.IO.File]::WriteAllText(
    $outputPath,
    $html,
    [System.Text.UTF8Encoding]::new($false)
)

Write-Host "Gallery created: $outputPath"
Write-Host "SVG files: $($files.Count)"
