# (Copied from staging/KP/_work for batch DT, round 13.) Runs the test script inside the game's own embedded interpreter (python24.dll, Python 2.4.1, 32-bit) - no Python 2
# install needed and the game is NOT started: the DLL is only loaded into this console process. Read-only towards the
# game and the mod; the only file written is -Out. Must be started with the 32-bit Windows PowerShell (SysWOW64).
# Adapted from HorizonsDev\mapfix\py24run\run_py24.ps1 (paths are passed in double quotes because the mod path
# contains an apostrophe).
param(
    [Parameter(Mandatory = $true)][string]$Script,
    [Parameter(Mandatory = $true)][string]$Dir,
    [Parameter(Mandatory = $true)][string]$Out
)
$ErrorActionPreference = 'Stop'
$bts = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword"
$dll = Join-Path $bts 'python24.dll'
if ([Environment]::Is64BitProcess) { throw "needs the 32-bit PowerShell (python24.dll is a 32-bit DLL)" }
if (-not (Test-Path -LiteralPath $dll)) { throw "python24.dll not found at $dll" }

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class Py24 {
    [DllImport("kernel32", SetLastError = true, CharSet = CharSet.Unicode)] public static extern IntPtr LoadLibraryW(string path);
    [DllImport("kernel32", SetLastError = true, CharSet = CharSet.Unicode)] public static extern bool SetDllDirectoryW(string path);
    [DllImport("kernel32", SetLastError = true, CharSet = CharSet.Ansi)] public static extern IntPtr GetProcAddress(IntPtr h, string name);
    [DllImport("python24.dll", CallingConvention = CallingConvention.Cdecl)] public static extern void Py_Initialize();
    [DllImport("python24.dll", CallingConvention = CallingConvention.Cdecl)] public static extern int Py_IsInitialized();
    [DllImport("python24.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Ansi)] public static extern int PyRun_SimpleString(string code);
    [DllImport("python24.dll", CallingConvention = CallingConvention.Cdecl)] public static extern IntPtr Py_GetVersion();
    [DllImport("python24.dll", CallingConvention = CallingConvention.Cdecl)] public static extern void Py_Finalize();
}
"@

[void][Py24]::SetDllDirectoryW($bts)
$h = [Py24]::LoadLibraryW($dll)
if ($h -eq [IntPtr]::Zero) { throw "LoadLibrary failed for $dll (error $([Runtime.InteropServices.Marshal]::GetLastWin32Error()))" }

# do not try to import site.py / the standard library: nothing but builtin modules is needed
$pNoSite = [Py24]::GetProcAddress($h, 'Py_NoSiteFlag')
if ($pNoSite -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::WriteInt32($pNoSite, 1) }

[Py24]::Py_Initialize()
if ([Py24]::Py_IsInitialized() -eq 0) { throw "Py_Initialize failed" }
$ver = [Runtime.InteropServices.Marshal]::PtrToStringAnsi([Py24]::Py_GetVersion())
"embedded interpreter: Python $ver"

foreach ($p in @($Script, $Dir, $Out)) { if ($p.Contains('"')) { throw "path contains a double quote: $p" } }
$d = $Dir.Replace('\', '/')
$code = "HZ_DIR=r""$d""; HZ_OUT=r""$Out""; execfile(r""$Script"")"
$rc = [Py24]::PyRun_SimpleString($code)
"PyRun_SimpleString returned $rc"
[Py24]::Py_Finalize()
if ($rc -ne 0) { exit 1 }
