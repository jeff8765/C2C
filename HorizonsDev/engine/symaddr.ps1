# Prints the RVA and size of functions in CvGameCoreDLL.dll, looked up by name in the mod's own PDB (no game needed).
#   powershell -ExecutionPolicy Bypass -File symaddr.ps1 "CvPlayer::recalculateAllResourceConsumption" ["Other::name" ...]
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Names)

$src = @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class HzSym
{
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymInitialize(IntPtr hp, string path, bool invade);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern uint SymSetOptions(uint opt);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern ulong SymLoadModuleEx(IntPtr hp, IntPtr file, string image, string module, ulong baseAddr, uint size, IntPtr data, uint flags);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymFromName(IntPtr hp, string name, IntPtr sym);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymCleanup(IntPtr hp);
    public static string Find(string dll, string dir, string[] names)
    {
        var sb = new StringBuilder();
        IntPtr hp = new IntPtr(0x48A0);                      // any unique value: no live process is involved
        SymSetOptions(0x00000002);
        if (!SymInitialize(hp, dir, false)) return "SymInitialize failed " + Marshal.GetLastWin32Error();
        const ulong BASE = 0x10000000;
        ulong mb = SymLoadModuleEx(hp, IntPtr.Zero, dll, null, BASE, 0, IntPtr.Zero, 0);
        if (mb == 0) return "SymLoadModuleEx failed " + Marshal.GetLastWin32Error();
        IntPtr buf = Marshal.AllocHGlobal(88 + 1024);
        foreach (string n in names)
        {
            for (int i = 0; i < 88; i++) Marshal.WriteByte(buf, i, 0);
            Marshal.WriteInt32(buf, 0, 88); Marshal.WriteInt32(buf, 80, 1000);
            if (SymFromName(hp, n, buf))
                sb.AppendLine(string.Format("{0}\t0x{1:X}\t{2}", n, (ulong)Marshal.ReadInt64(buf, 56) - BASE, Marshal.ReadInt32(buf, 28)));
            else sb.AppendLine(n + "\tNOT FOUND\t" + Marshal.GetLastWin32Error());
        }
        Marshal.FreeHGlobal(buf); SymCleanup(hp);
        return sb.ToString();
    }
}
'@
Add-Type -TypeDefinition $src -Language CSharp
$assets = Join-Path (Split-Path (Split-Path $PSScriptRoot)) 'Assets'
[HzSym]::Find((Join-Path $assets 'CvGameCoreDLL.dll'), $assets, $Names)
