# Runs driver.py inside the game's own embedded interpreter (python24.dll, Python 2.4.1, 32-bit).
# No Python 2 install is needed and nothing is written to the game or mod folders: the DLL is only
# loaded, and every .py that is executed lives in this scratch folder (the map script under test, a
# byte-identical copy of the mod's CvMapGeneratorUtil.py, civstub.py, driver.py, the stub data).
#
# Must be started with the 32-bit Windows PowerShell:
#   %WINDIR%\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File run_py24.ps1 -Jobs jobs_cross.txt -Out out_cross_py24.txt
param(
    [Parameter(Mandatory = $true)][string]$Jobs,
    [Parameter(Mandatory = $true)][string]$Out,
    [string]$Script = "",
    [string]$Data = "stubdata.py"
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($Script -eq "") { $Script = Join-Path (Split-Path -Parent $here) 'C2C_Sol.py' }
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

# no site.py, no standard library: only modules built into the DLL (sys, math) are used
$pNoSite = [Py24]::GetProcAddress($h, 'Py_NoSiteFlag')
if ($pNoSite -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::WriteInt32($pNoSite, 1) }

[Py24]::Py_Initialize()
if ([Py24]::Py_IsInitialized() -eq 0) { throw "Py_Initialize failed" }
$ver = [Runtime.InteropServices.Marshal]::PtrToStringAnsi([Py24]::Py_GetVersion())
"embedded interpreter: Python $ver"

$jobsPath = Join-Path $here $Jobs
$outPath = Join-Path $here $Out
$dataPath = Join-Path $here $Data
$mgu = Join-Path $here 'mgu_copy\CvMapGeneratorUtil.py'
foreach ($p in @($here, $jobsPath, $outPath, $dataPath, $mgu, $Script)) { if ($p.Contains("'")) { throw "path contains an apostrophe: $p" } }
$lines = @(
    "import sys",
    "def _lit(p):",
    "    d = {}",
    "    execfile(p, d)",
    "    return d",
    "def LOAD(p, d):",
    "    execfile(p, d)",
    "STUBDATA = _lit(r'$dataPath')",
    "APIDATA = _lit(r'$here\apidata.py')",
    "SCRIPT = r'$Script'",
    "MGU = r'$mgu'",
    "OUT = r'$outPath'",
    "PYTAG = 'python24.dll ' + sys.version.split(' ')[0]",
    "_f = open(r'$jobsPath', 'r')",
    "JOBS = eval(_f.read())",
    "_f.close()",
    "execfile(r'$here\civstub.py')",
    "execfile(r'$here\driver.py')"
)
$code = [string]::Join("`n", $lines) + "`n"
$sw = [Diagnostics.Stopwatch]::StartNew()
$rc = [Py24]::PyRun_SimpleString($code)
$sw.Stop()
"PyRun_SimpleString returned $rc after $([int]$sw.Elapsed.TotalSeconds) s"
[Py24]::Py_Finalize()
if ($rc -ne 0) { exit 1 }
