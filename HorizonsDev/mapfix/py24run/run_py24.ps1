# Runs py24_driver.py inside the game's own embedded interpreter (python24.dll, 32-bit) - no Python 2 install needed.
# Must be started with the 32-bit Windows PowerShell (SysWOW64). Read-only towards the game/mod: the DLL is only
# loaded, the driver and all outputs live in this scratch folder, no .py file is imported from the game directories.
param(
    [Parameter(Mandatory = $true)][string]$Script,
    [Parameter(Mandatory = $true)][string]$Out,
    [int]$Scale = 4,
    [int]$Extras = 1
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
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

$driver = Join-Path $here 'py24_driver.py'
$terr = Join-Path $here 'terrains.txt'
$scriptPath = Join-Path $here $Script
$outPath = Join-Path $here $Out
foreach ($p in @($driver, $terr, $scriptPath, $outPath)) { if ($p.Contains("'")) { throw "path contains an apostrophe: $p" } }
$code = "SCRIPT=r'$scriptPath'; OUT=r'$outPath'; TERRAINS=r'$terr'; SCALE=$Scale; EXTRAS=$Extras; execfile(r'$driver')"
$sw = [Diagnostics.Stopwatch]::StartNew()
$rc = [Py24]::PyRun_SimpleString($code)
$sw.Stop()
"PyRun_SimpleString returned $rc after $([int]$sw.Elapsed.TotalSeconds) s"
[Py24]::Py_Finalize()
if ($rc -ne 0) { exit 1 }
