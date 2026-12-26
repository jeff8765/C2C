# Round 10 (agent r10-eng-core1, 2026-11-17): names the caller of every line of an RNG trace (apply_patches8trace.py).
# Reads the trace, resolves each caller RVA with the PDB beside the DLL (dbghelp, no game), writes the trace again
# with "function+offset" appended to each line.
#   powershell -ExecutionPolicy Bypass -File tracenames.ps1 -Dll <dir>\CvGameCoreDLL.dll -Trace rng_trace.txt -Out named.txt
# Use the DLL the trace was made with (the RVAs are build specific).
param([Parameter(Mandatory = $true)][string]$Dll, [Parameter(Mandatory = $true)][string]$Trace, [Parameter(Mandatory = $true)][string]$Out)
$src = @'
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
public static class HzTraceNames
{
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymInitialize(IntPtr hp, string path, bool invade);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern uint SymSetOptions(uint opt);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern ulong SymLoadModuleEx(IntPtr hp, IntPtr file, string image, string module, ulong baseAddr, uint size, IntPtr data, uint flags);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymFromAddr(IntPtr hp, ulong addr, out ulong disp, IntPtr sym);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymCleanup(IntPtr hp);
    public static string Run(string dll, string dir, string trace, string outp)
    {
        IntPtr hp = new IntPtr(0x48A3);
        SymSetOptions(0x00000002);
        if (!SymInitialize(hp, dir, false)) return "ERROR SymInitialize";
        const ulong BASE = 0x10000000;
        if (SymLoadModuleEx(hp, IntPtr.Zero, dll, null, BASE, 0, IntPtr.Zero, 0) == 0) return "ERROR SymLoadModuleEx";
        IntPtr buf = Marshal.AllocHGlobal(88 + 1024);
        Dictionary<string, string> names = new Dictionary<string, string>();
        StringBuilder sb = new StringBuilder();
        int n = 0;
        foreach (string line in File.ReadAllLines(trace))
        {
            if (line.StartsWith("#")) { sb.Append(line).Append('\n'); continue; }
            string[] f = line.Split('\t');
            string name = "?";
            if (f.Length >= 8)
            {
                if (!names.TryGetValue(f[7], out name))
                {
                    ulong rva = Convert.ToUInt64(f[7], 16), disp;
                    for (int i = 0; i < 88; i++) Marshal.WriteByte(buf, i, 0);
                    Marshal.WriteInt32(buf, 0, 88); Marshal.WriteInt32(buf, 80, 1000);
                    if (rva < 0x2000000 && SymFromAddr(hp, BASE + rva, out disp, buf))
                        name = Marshal.PtrToStringAnsi(new IntPtr(buf.ToInt64() + 84), Marshal.ReadInt32(buf, 76)) + "+0x" + disp.ToString("x");
                    else name = "(outside the DLL)";
                    names[f[7]] = name;
                }
            }
            sb.Append(line).Append('\t').Append(name).Append('\n');
            n++;
        }
        Marshal.FreeHGlobal(buf); SymCleanup(hp);
        File.WriteAllText(outp, sb.ToString(), Encoding.ASCII);
        return n + " lines, " + names.Count + " callers -> " + outp;
    }
}
'@
Add-Type -TypeDefinition $src -Language CSharp
$full = (Resolve-Path $Dll).Path
Write-Output ([HzTraceNames]::Run($full, (Split-Path $full), (Resolve-Path $Trace).Path, $Out))
