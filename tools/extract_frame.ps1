[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Editing.MediaClip, Windows.Media.Editing, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Editing.MediaComposition, Windows.Media.Editing, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Editing.VideoFramePrecision, Windows.Media.Editing, ContentType = WindowsRuntime] | Out-Null

$videoPath = (Resolve-Path "media\raw_footage\E5 - Uber - Power.MOV").Path
Write-Output "Opening $videoPath ..."

$asTaskGeneric = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod } | Select-Object -First 1

Function Await-WinRT($winRtAsyncOp, $resultType) {
    $genericMethod = $asTaskGeneric.MakeGenericMethod($resultType)
    $task = $genericMethod.Invoke($null, @($winRtAsyncOp))
    $task.Wait()
    return $task.Result
}

$fileOp = [Windows.Storage.StorageFile]::GetFileFromPathAsync($videoPath)
$storageFile = Await-WinRT $fileOp ([Windows.Storage.StorageFile])

$clipOp = [Windows.Media.Editing.MediaClip]::CreateFromFileAsync($storageFile)
$clip = Await-WinRT $clipOp ([Windows.Media.Editing.MediaClip])

$comp = New-Object Windows.Media.Editing.MediaComposition
$comp.Clips.Add($clip)

$time = [TimeSpan]::FromSeconds(45)
$thumbOp = $comp.GetThumbnailAsync($time, 1920, 1080, [Windows.Media.Editing.VideoFramePrecision]::NearestFrame)
$stream = Await-WinRT $thumbOp ([Windows.Storage.Streams.ImageStream])

# Read from ImageStream
$readStream = $stream.GetInputStreamAt(0)
$reader = New-Object Windows.Storage.Streams.DataReader($readStream)
[Windows.Storage.Streams.DataReaderLoadOperation, Windows.Storage.Streams, ContentType = WindowsRuntime] | Out-Null
$loadOp = $reader.LoadAsync($stream.Size)
$loadTask = [System.WindowsRuntimeSystemExtensions]::AsTask($loadOp)
$loadTask.Wait()

$bytes = New-Object byte[] $stream.Size
$reader.ReadBytes($bytes)
$reader.Dispose()
$readStream.Dispose()
$stream.Dispose()

$outPath = "media\filmora_exports\dr_yahya_raw_frame.jpg"
[System.IO.File]::WriteAllBytes($outPath, $bytes)
Write-Output ("Saved frame to " + $outPath + " size: " + (Get-Item $outPath).Length)
