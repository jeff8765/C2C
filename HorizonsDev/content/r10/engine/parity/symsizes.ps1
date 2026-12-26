# Round 10 "Strata" (agent r10-eng-core1, 2026-11-17): lists every FUNCTION of a CvGameCoreDLL.dll with its code size,
# from the PDB beside it (dbghelp, no game, no process). Used to compare two builds function by function
# (ENGINE_PARITY_FIX.md section 3): a function whose source and inlined callees are equal has the same size.
#   powershell -ExecutionPolicy Bypass -File symsizes.ps1 -Dll <dir>\CvGameCoreDLL.dll -Out <file.tsv>
# Read only: the DLL and the PDB are only opened by dbghelp.
param([Parameter(Mandatory = $true)][string]$Dll, [Parameter(Mandatory = $true)][string]$Out)

$src = @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;
public static class HzSymSizes
{
    public delegate bool EnumCb(IntPtr pSymInfo, uint symbolSize, IntPtr ctx);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymInitialize(IntPtr hp, string path, bool invade);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern uint SymSetOptions(uint opt);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern ulong SymLoadModuleEx(IntPtr hp, IntPtr file, string image, string module, ulong baseAddr, uint size, IntPtr data, uint flags);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymEnumSymbols(IntPtr hp, ulong baseOfDll, string mask, EnumCb cb, IntPtr ctx);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymCleanup(IntPtr hp);
    static Dictionary<string, long> s_sizes;
    static bool Cb(IntPtr p, uint symbolSize, IntPtr ctx)
    {
        int tag = Marshal.ReadInt32(p, 72);
        if (tag != 5) return true;                           // SymTagFunction only
        int len = Marshal.ReadInt32(p, 76);
        string name = Marshal.PtrToStringAnsi(new IntPtr(p.ToInt64() + 84), len);
        long size = Marshal.ReadInt32(p, 28);
        if (s_sizes.ContainsKey(name)) s_sizes[name] += size; else s_sizes[name] = size;   // overloads summed
        return true;
    }
    public static string Run(string dll, string dir)
    {
        s_sizes = new Dictionary<string, long>();
        IntPtr hp = new IntPtr(0x48A1);
        SymSetOptions(0x00000002);                           // SYMOPT_UNDNAME
        if (!SymInitialize(hp, dir, false)) return "ERROR SymInitialize " + Marshal.GetLastWin32Error();
        ulong mb = SymLoadModuleEx(hp, IntPtr.Zero, dll, null, 0x10000000, 0, IntPtr.Zero, 0);
        if (mb == 0) return "ERROR SymLoadModuleEx " + Marshal.GetLastWin32Error();
        EnumCb cb = new EnumCb(Cb);
        bool ok = SymEnumSymbols(hp, mb, "*", cb, IntPtr.Zero);
        GC.KeepAlive(cb);
        SymCleanup(hp);
        if (!ok) return "ERROR SymEnumSymbols " + Marshal.GetLastWin32Error();
        List<string> keys = new List<string>(s_sizes.Keys);
        keys.Sort(StringComparer.Ordinal);
        StringBuilder sb = new StringBuilder();
        foreach (string k in keys) sb.Append(k).Append('\t').Append(s_sizes[k]).Append('\n');
        return sb.ToString();
    }
}
'@
Add-Type -TypeDefinition $src -Language CSharp
$full = (Resolve-Path $Dll).Path
$text = [HzSymSizes]::Run($full, (Split-Path $full))
[System.IO.File]::WriteAllText($Out, $text, [System.Text.Encoding]::ASCII)
if ($text.StartsWith("ERROR")) { Write-Output $text; exit 1 }
Write-Output ("{0} functions -> {1}" -f ($text.Split("`n").Length - 1), $Out)
