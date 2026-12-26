# Round 10 (agent r10-eng-core1, 2026-11-17): sizeof of named types from the PDB beside a CvGameCoreDLL.dll (dbghelp).
#   powershell -ExecutionPolicy Bypass -File typesize.ps1 -Dll <dir>\CvGameCoreDLL.dll CvPlot CvUnit ...
param([Parameter(Mandatory = $true)][string]$Dll, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Types)
$src = @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class HzTypeSize
{
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymInitialize(IntPtr hp, string path, bool invade);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern uint SymSetOptions(uint opt);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern ulong SymLoadModuleEx(IntPtr hp, IntPtr file, string image, string module, ulong baseAddr, uint size, IntPtr data, uint flags);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymGetTypeFromName(IntPtr hp, ulong baseOfDll, string name, IntPtr sym);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymGetTypeInfo(IntPtr hp, ulong modBase, uint typeId, int getType, out ulong info);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymCleanup(IntPtr hp);
    public static string Run(string dll, string dir, string[] types)
    {
        StringBuilder sb = new StringBuilder();
        IntPtr hp = new IntPtr(0x48A2);
        SymSetOptions(0x00000002);
        if (!SymInitialize(hp, dir, false)) return "ERROR SymInitialize";
        ulong mb = SymLoadModuleEx(hp, IntPtr.Zero, dll, null, 0x10000000, 0, IntPtr.Zero, 0);
        if (mb == 0) return "ERROR SymLoadModuleEx";
        IntPtr buf = Marshal.AllocHGlobal(88 + 1024);
        foreach (string t in types)
        {
            for (int i = 0; i < 88; i++) Marshal.WriteByte(buf, i, 0);
            Marshal.WriteInt32(buf, 0, 88); Marshal.WriteInt32(buf, 80, 1000);
            if (!SymGetTypeFromName(hp, mb, t, buf)) { sb.AppendLine(t + "\tNOT FOUND"); continue; }
            uint ti = (uint)Marshal.ReadInt32(buf, 4);
            ulong len;
            if (SymGetTypeInfo(hp, mb, ti, 2, out len)) sb.AppendLine(t + "\t" + len);   // TI_GET_LENGTH
            else sb.AppendLine(t + "\tNO LENGTH");
        }
        Marshal.FreeHGlobal(buf); SymCleanup(hp);
        return sb.ToString();
    }
}
'@
Add-Type -TypeDefinition $src -Language CSharp
$full = (Resolve-Path $Dll).Path
Write-Output ([HzTypeSize]::Run($full, (Split-Path $full), $Types))
