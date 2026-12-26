# Probe of the INSTALLED CvGameCoreDLL.dll (32-bit PowerShell): what does a default-constructed CvFractal look like
# and what happens when getHeight() is called on it without fracInit()?  This is exactly what
# MGU.FractalWorld.generatePlotTypes() does when the map script never calls initFractal().
# Read-only: the DLL is only loaded and three exported member functions are called on a scratch buffer.
$ErrorActionPreference = 'Stop'
$bts = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword"
$dll = Join-Path $bts "Mods\Caveman2Cosmos\Assets\CvGameCoreDLL.dll"
if ([Environment]::Is64BitProcess) { throw "needs the 32-bit PowerShell" }
if (Test-Path -LiteralPath (Join-Path $bts "Mods\Caveman2Cosmos\git_directory.txt")) { throw "dev-environment token present - not loading the DLL" }

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
using System.Runtime.ExceptionServices;
using System.Security;
public static class FracProbe {
    [DllImport("kernel32", SetLastError = true, CharSet = CharSet.Unicode)] public static extern IntPtr LoadLibraryW(string p);
    [DllImport("kernel32", SetLastError = true, CharSet = CharSet.Unicode)] public static extern bool SetDllDirectoryW(string p);
    [DllImport("kernel32", SetLastError = true, CharSet = CharSet.Ansi)] public static extern IntPtr GetProcAddress(IntPtr h, string name);
    [UnmanagedFunctionPointer(CallingConvention.ThisCall)] public delegate IntPtr CtorFn(IntPtr self);
    [UnmanagedFunctionPointer(CallingConvention.ThisCall)] public delegate int GetHFP(IntPtr self, int pct);
    [UnmanagedFunctionPointer(CallingConvention.ThisCall)] public delegate int GetH(IntPtr self, int x, int y);

    public static IntPtr Construct(IntPtr fn, IntPtr self) {
        CtorFn c = (CtorFn)Marshal.GetDelegateForFunctionPointer(fn, typeof(CtorFn));
        return c(self);
    }
    public static int HeightFromPercent(IntPtr fn, IntPtr self, int pct) {
        GetHFP g = (GetHFP)Marshal.GetDelegateForFunctionPointer(fn, typeof(GetHFP));
        return g(self, pct);
    }
    [HandleProcessCorruptedStateExceptions, SecurityCritical]
    public static string TryGetHeight(IntPtr fn, IntPtr self, int x, int y) {
        try {
            GetH g = (GetH)Marshal.GetDelegateForFunctionPointer(fn, typeof(GetH));
            int v = g(self, x, y);
            return "returned " + v;
        }
        catch (AccessViolationException e) { return "ACCESS VIOLATION (" + e.Message + ")"; }
        catch (Exception e) { return "EXCEPTION " + e.GetType().Name + ": " + e.Message; }
    }
}
"@

[void][FracProbe]::SetDllDirectoryW($bts)
$h = [FracProbe]::LoadLibraryW($dll)
if ($h -eq [IntPtr]::Zero) { throw "LoadLibrary failed (error $([Runtime.InteropServices.Marshal]::GetLastWin32Error()))" }
"loaded: $dll"
$pCtor = [FracProbe]::GetProcAddress($h, '??0CvFractal@@QAE@XZ')
$pHFP = [FracProbe]::GetProcAddress($h, '?getHeightFromPercent@CvFractal@@QAEHH@Z')
$pH = [FracProbe]::GetProcAddress($h, '?getHeight@CvFractal@@QAEHHH@Z')
"exports found: ctor=$($pCtor -ne [IntPtr]::Zero) getHeightFromPercent=$($pHFP -ne [IntPtr]::Zero) getHeight=$($pH -ne [IntPtr]::Zero)"
if ($pCtor -eq [IntPtr]::Zero -or $pHFP -eq [IntPtr]::Zero -or $pH -eq [IntPtr]::Zero) { throw "export missing" }

$size = 256
$buf = [Runtime.InteropServices.Marshal]::AllocHGlobal($size)
for ($i = 0; $i -lt $size; $i += 4) { [Runtime.InteropServices.Marshal]::WriteInt32($buf, $i, 0x5A5A5A5A) }   # sentinel fill
[void][FracProbe]::Construct($pCtor, $buf)
$names = @('vptr', 'm_iXs', 'm_iYs', 'm_iFlags', 'm_iFracX', 'm_iFracY', 'm_iFracXExp', 'm_iFracYExp', 'm_iXInc', 'm_iYInc', 'm_aaiFrac', '(past end)')
"default-constructed CvFractal (CyFractal() in Python), sentinel 0x5A5A5A5A = never written by the constructor:"
for ($i = 0; $i -lt 12; $i++) {
    $v = [Runtime.InteropServices.Marshal]::ReadInt32($buf, $i * 4)
    "  +{0,2}  {1,-12} = {2,11}  (0x{3:X8})" -f ($i * 4), $names[$i], $v, $v
}
"getHeightFromPercent(78) on the uninitialised fractal -> " + [FracProbe]::HeightFromPercent($pHFP, $buf, 78)
"getHeight(0, 0)          on the uninitialised fractal -> " + [FracProbe]::TryGetHeight($pH, $buf, 0, 0)
"getHeight(10, 10)        on the uninitialised fractal -> " + [FracProbe]::TryGetHeight($pH, $buf, 10, 10)
"probe finished"
