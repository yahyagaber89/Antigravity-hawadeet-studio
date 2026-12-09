Add-Type -AssemblyName PresentationCore, PresentationFramework, WindowsBase, System.Drawing

[System.Threading.Thread]::CurrentThread.SetApartmentState([System.Threading.ApartmentState]::STA)

$fontPath = (Resolve-Path "media\fonts\Cairo.ttf").Path
$fontUri = New-Object System.Uri($fontPath)
$fontFamily = New-Object System.Windows.Media.FontFamily($fontUri, "./#Cairo")

$width = 1200
$height = 200

$visual = New-Object System.Windows.Media.DrawingVisual
$dc = $visual.RenderOpen()

$bgBrush = New-Object System.Windows.Media.SolidColorBrush([System.Windows.Media.Color]::FromArgb(255, 15, 23, 42))
$dc.DrawRectangle($bgBrush, $null, (New-Object System.Windows.Rect(0, 0, $width, $height)))

$typeFace = New-Object System.Windows.Media.Typeface($fontFamily, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::Black, [System.Windows.FontStretches]::Normal)
$textBrush = New-Object System.Windows.Media.SolidColorBrush([System.Windows.Media.Color]::FromArgb(255, 255, 255, 255))

$text = "قرار الـ 45 مليار: إنقاذ آبل من الإفلاس"
$formattedText = New-Object System.Windows.Media.FormattedText(
    $text,
    [System.Globalization.CultureInfo]::GetCultureInfo("ar-EG"),
    [System.Windows.FlowDirection]::RightToLeft,
    $typeFace,
    58,
    $textBrush,
    1.25
)

$dc.DrawText($formattedText, (New-Object System.Windows.Point(50, 50)))
$dc.Close()

$rtb = New-Object System.Windows.Media.Imaging.RenderTargetBitmap($width, $height, 96, 96, [System.Windows.Media.PixelFormats]::Pbgra32)
$rtb.Render($visual)

$encoder = New-Object System.Windows.Media.Imaging.PngBitmapEncoder
$frame = [System.Windows.Media.Imaging.BitmapFrame]::Create($rtb)
$encoder.Frames.Add($frame)

$outPath = "media\filmora_exports\test_directwrite_cairo.png"
$fs = [System.IO.File]::Create($outPath)
$encoder.Save($fs)
$fs.Close()

Write-Output "SUCCESS: DirectWrite rendered Cairo to $outPath"
