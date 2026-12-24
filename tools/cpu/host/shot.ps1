Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$b = [System.Windows.Forms.SystemInformation]::VirtualScreen
$m = New-Object System.Drawing.Bitmap $b.Width, $b.Height
[System.Drawing.Graphics]::FromImage($m).CopyFromScreen($b.X, $b.Y, 0, 0, $m.Size)
$m.Save($args[0], [System.Drawing.Imaging.ImageFormat]::Png)
