Add-Type -TypeDefinition @"
using System;
using System.Drawing;
using System.Runtime.InteropServices;

public class ShellThumbnail
{
    [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = false)]
    public static extern void SHCreateItemFromParsingName(
        [In] string pszPath,
        [In] IntPtr pbc,
        [In, MarshalAs(UnmanagedType.LPStruct)] Guid riid,
        [Out, MarshalAs(UnmanagedType.Interface)] out object ppv);

    [Guid("bcc18b79-ba16-442f-80c4-859c074c7723"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    [ComImport]
    public interface IShellItemImageFactory
    {
        [PreserveSig]
        int GetImage(
            [In, MarshalAs(UnmanagedType.Struct)] SIZE size,
            [In] int flags,
            [Out] out IntPtr phbm);
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct SIZE
    {
        public int cx;
        public int cy;
        public SIZE(int cx, int cy) { this.cx = cx; this.cy = cy; }
    }

    public static Bitmap GetThumbnail(string path, int width, int height)
    {
        Guid imageFactoryGuid = new Guid("bcc18b79-ba16-442f-80c4-859c074c7723");
        object item;
        SHCreateItemFromParsingName(path, IntPtr.Zero, imageFactoryGuid, out item);
        IShellItemImageFactory factory = (IShellItemImageFactory)item;
        IntPtr hBitmap;
        // SIIGBF_RESIZETOFIT = 0, SIIGBF_BIGGERSIZEOK = 1, SIIGBF_MEMORYONLY = 2, SIIGBF_ICONONLY = 4, SIIGBF_THUMBNAILONLY = 8
        int hr = factory.GetImage(new SIZE(width, height), 0x0, out hBitmap);
        if (hr != 0 || hBitmap == IntPtr.Zero) return null;
        Bitmap bmp = Image.FromHbitmap(hBitmap);
        return bmp;
    }
}
"@ -ReferencedAssemblies System.Drawing

$videoPath = (Resolve-Path "media\raw_footage\E5 - Uber - Power.MOV").Path
Write-Output "Extracting shell thumbnail from $videoPath"
$bmp = [ShellThumbnail]::GetThumbnail($videoPath, 1920, 1080)
if ($bmp -ne $null) {
    $outPath = "media\filmora_exports\dr_yahya_raw_frame.png"
    $bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Output "SUCCESS: Saved thumbnail to $outPath"
} else {
    Write-Output "FAILED: Windows Shell could not extract frame"
}
