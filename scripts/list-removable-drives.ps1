<#
.SYNOPSIS
Daftar removable drive yang terhubung (read-only).
#>
Get-CimInstance Win32_LogicalDisk |
    Where-Object { $_.DriveType -eq 2 } |
    Select-Object DeviceID, VolumeName, FileSystem, Size, FreeSpace |
    Format-Table -AutoSize
