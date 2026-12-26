# Sampling profiler for the running game (32-bit Civ4BeyondSword.exe), using the mod's own CvGameCoreDLL.pdb.
#
#   powershell -ExecutionPolicy Bypass -File sampler.ps1 -Seconds 60 -Out profile.txt [-IntervalMs 2]
#
# Every few milliseconds the busiest thread of the game is paused for an instant, its instruction pointer and the top
# of its stack are read, and it is resumed.  Afterwards the addresses are turned into function names with dbghelp.
#
# The DLL is built without frame pointers, so call stacks are rebuilt by scanning the stack for return addresses and
# keeping only those that are consistent: an address counts as a caller if the instruction before it is a call, and,
# for a direct call, if that call's target is the function we are currently in.  Indirect (virtual) calls cannot be
# checked that way; one is kept only if the next direct call above it agrees.  The result is a good approximation.
#   self  = the function itself was executing
#   incl  = the function was executing or was a caller on the reconstructed stack
param([int]$Seconds = 30, [int]$IntervalMs = 2, [string]$Out = "profile.txt", [int]$Top = 70, [int]$StackWords = 2048, [double]$TreeMin = 1.0)

$src = @'
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

public static class HzSampler2
{
    [DllImport("kernel32.dll", SetLastError = true)] static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
    [DllImport("kernel32.dll", SetLastError = true)] static extern IntPtr OpenThread(uint access, bool inherit, uint tid);
    [DllImport("kernel32.dll", SetLastError = true)] static extern int Wow64SuspendThread(IntPtr h);
    [DllImport("kernel32.dll", SetLastError = true)] static extern int ResumeThread(IntPtr h);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool Wow64GetThreadContext(IntPtr h, byte[] ctx);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool ReadProcessMemory(IntPtr hp, IntPtr addr, byte[] buf, int size, out IntPtr read);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool CloseHandle(IntPtr h);
    [DllImport("psapi.dll", SetLastError = true)] static extern bool EnumProcessModulesEx(IntPtr hp, [Out] IntPtr[] mods, int cb, out int needed, uint filter);
    [DllImport("psapi.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern uint GetModuleFileNameEx(IntPtr hp, IntPtr mod, StringBuilder name, int size);
    [StructLayout(LayoutKind.Sequential)] struct MODULEINFO { public IntPtr lpBaseOfDll; public uint SizeOfImage; public IntPtr EntryPoint; }
    [DllImport("psapi.dll", SetLastError = true)] static extern bool GetModuleInformation(IntPtr hp, IntPtr mod, out MODULEINFO mi, int cb);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern bool SymInitialize(IntPtr hp, string path, bool invade);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern uint SymSetOptions(uint opt);
    [DllImport("dbghelp.dll", SetLastError = true, CharSet = CharSet.Ansi)] static extern ulong SymLoadModuleEx(IntPtr hp, IntPtr file, string image, string module, ulong baseAddr, uint size, IntPtr data, uint flags);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymFromAddr(IntPtr hp, ulong addr, out ulong disp, IntPtr sym);
    [DllImport("dbghelp.dll", SetLastError = true)] static extern bool SymCleanup(IntPtr hp);
    [DllImport("winmm.dll")] static extern uint timeBeginPeriod(uint ms);
    [DllImport("winmm.dll")] static extern uint timeEndPeriod(uint ms);

    class Mod { public uint Base; public uint Size; public string Name; public string Path; }
    struct Cand { public uint Addr; public bool Direct; public uint Target; }
    class Fn { public string Name; public uint Start; public uint Size; }
    class Node { public string Name; public int Count; public Dictionary<string, Node> Kids = new Dictionary<string, Node>(); }

    public static string Run(int pid, int seconds, int intervalMs, string dllPdbDir, int top, int stackWords, double treeMin)
    {
        var sb = new StringBuilder();
        IntPtr hp = OpenProcess(0x0410, false, pid);
        if (hp == IntPtr.Zero) return "OpenProcess failed " + Marshal.GetLastWin32Error();
        var mods = new List<Mod>();
        var arr = new IntPtr[2048]; int needed;
        if (!EnumProcessModulesEx(hp, arr, arr.Length * IntPtr.Size, out needed, 0x01)) return "EnumProcessModulesEx failed " + Marshal.GetLastWin32Error();
        for (int i = 0; i < needed / IntPtr.Size && i < arr.Length; i++)
        {
            MODULEINFO mi; var nm = new StringBuilder(520);
            if (!GetModuleInformation(hp, arr[i], out mi, Marshal.SizeOf(typeof(MODULEINFO)))) continue;
            GetModuleFileNameEx(hp, arr[i], nm, 520);
            mods.Add(new Mod { Base = (uint)mi.lpBaseOfDll.ToInt64(), Size = mi.SizeOfImage, Path = nm.ToString(), Name = Path.GetFileName(nm.ToString()) });
        }
        Mod core = mods.FirstOrDefault(m => m.Name.Equals("CvGameCoreDLL.dll", StringComparison.OrdinalIgnoreCase));
        if (core == null) return "CvGameCoreDLL.dll is not loaded in the process";
        var image = new byte[core.Size]; IntPtr rd;
        for (uint off = 0; off < core.Size; off += 0x10000)
        {
            var chunk = new byte[0x10000];
            if (ReadProcessMemory(hp, new IntPtr(core.Base + off), chunk, (int)Math.Min(0x10000, core.Size - off), out rd))
                Array.Copy(chunk, 0, image, off, Math.Min(0x10000, core.Size - off));
        }
        var proc = Process.GetProcessById(pid);
        var t0 = new Dictionary<int, double>();
        foreach (ProcessThread t in proc.Threads) { try { t0[t.Id] = t.TotalProcessorTime.TotalMilliseconds; } catch { } }
        Thread.Sleep(1500);
        proc.Refresh();
        int best = -1; double bestDelta = -1;
        foreach (ProcessThread t in proc.Threads)
        {
            try { double d = t.TotalProcessorTime.TotalMilliseconds - (t0.ContainsKey(t.Id) ? t0[t.Id] : 0); if (d > bestDelta) { bestDelta = d; best = t.Id; } } catch { }
        }
        sb.AppendLine(string.Format("process {0}: {1} threads, sampling thread {2} ({3:F0} ms cpu in 1.5 s); memory {4:F0} MB; CvGameCoreDLL at {5:X8}", pid, proc.Threads.Count, best, bestDelta, proc.WorkingSet64 / 1048576.0, core.Base));
        IntPtr ht = OpenThread(0x004A, false, (uint)best);
        if (ht == IntPtr.Zero) return sb + "OpenThread failed " + Marshal.GetLastWin32Error();

        var eips = new List<uint>();
        var cands = new List<Cand[]>();
        var ctx = new byte[716];
        var stack = new byte[stackWords * 4];
        int failed = 0;
        var cpu0 = new Dictionary<int, double>();
        proc.Refresh();
        foreach (ProcessThread t in proc.Threads) { try { cpu0[t.Id] = t.TotalProcessorTime.TotalMilliseconds; } catch { } }
        timeBeginPeriod(1);
        var sw = Stopwatch.StartNew();
        long nextTick = 0;
        while (sw.ElapsedMilliseconds < seconds * 1000L)
        {
            if (sw.ElapsedMilliseconds < nextTick) { Thread.Sleep(1); continue; }
            nextTick = sw.ElapsedMilliseconds + intervalMs;
            if (Wow64SuspendThread(ht) == -1) { failed++; continue; }
            Array.Clear(ctx, 0, 8);
            BitConverter.GetBytes((uint)0x00010003).CopyTo(ctx, 0);
            bool ok = Wow64GetThreadContext(ht, ctx);
            uint eip = 0, esp = 0; int got = 0;
            if (ok)
            {
                eip = BitConverter.ToUInt32(ctx, 184); esp = BitConverter.ToUInt32(ctx, 196);
                if (ReadProcessMemory(hp, new IntPtr(esp), stack, stack.Length, out rd)) got = (int)rd.ToInt64();
            }
            ResumeThread(ht);
            if (!ok) { failed++; continue; }
            var list = new List<Cand>();
            for (int i = 0; i + 4 <= got && list.Count < 96; i += 4)
            {
                uint v = BitConverter.ToUInt32(stack, i);
                if (v < core.Base + 0x1000 || v >= core.Base + core.Size) continue;
                uint r = v - core.Base;
                if (r < 8) continue;
                if (image[r - 5] == 0xE8)
                    list.Add(new Cand { Addr = v, Direct = true, Target = (uint)(v + BitConverter.ToInt32(image, (int)r - 4)) });
                else if ((image[r - 2] == 0xFF && (image[r - 1] & 0x38) == 0x10) || (image[r - 3] == 0xFF && (image[r - 2] & 0x38) == 0x10)
                      || (image[r - 6] == 0xFF && (image[r - 5] & 0x38) == 0x10) || (image[r - 7] == 0xFF && (image[r - 6] & 0x38) == 0x10))
                    list.Add(new Cand { Addr = v, Direct = false });
            }
            eips.Add(eip); cands.Add(list.ToArray());
        }
        timeEndPeriod(1);
        CloseHandle(ht);
        int samples = eips.Count;
        sb.AppendLine(string.Format("samples {0} (failed {1}) in {2:F1} s", samples, failed, sw.ElapsedMilliseconds / 1000.0));
        proc.Refresh();
        var deltas = new List<KeyValuePair<int, double>>();
        foreach (ProcessThread t in proc.Threads) { try { deltas.Add(new KeyValuePair<int, double>(t.Id, t.TotalProcessorTime.TotalMilliseconds - (cpu0.ContainsKey(t.Id) ? cpu0[t.Id] : 0))); } catch { } }
        sb.AppendLine("cpu by thread during sampling: " + string.Join(", ", deltas.OrderByDescending(d => d.Value).Take(5).Select(d => string.Format("{0}{1}: {2:F1} s", d.Key, d.Key == best ? "*" : "", d.Value / 1000.0)).ToArray()) + string.Format("; memory now {0:F0} MB", proc.WorkingSet64 / 1048576.0));

        // ---- symbols
        SymSetOptions(0x00000002 | 0x00000004);
        bool symOk = SymInitialize(hp, dllPdbDir, false);
        ulong mb = SymLoadModuleEx(hp, IntPtr.Zero, core.Path, null, core.Base, core.Size, IntPtr.Zero, 0);
        sb.AppendLine("symbols: init " + symOk + ", module " + (mb != 0 ? "loaded" : "FAILED " + Marshal.GetLastWin32Error()));
        IntPtr symBuf = Marshal.AllocHGlobal(88 + 1024);
        var fnCache = new Dictionary<uint, Fn>();
        Func<uint, Fn> fn = a =>
        {
            Fn f;
            if (fnCache.TryGetValue(a, out f)) return f;
            f = new Fn();
            Mod m = mods.FirstOrDefault(x => a >= x.Base && a < x.Base + x.Size);
            if (m == null) f.Name = "?";
            else if (m != core) f.Name = "[" + m.Name + "]";
            else
            {
                for (int i = 0; i < 88; i++) Marshal.WriteByte(symBuf, i, 0);
                Marshal.WriteInt32(symBuf, 0, 88); Marshal.WriteInt32(symBuf, 80, 1000);
                ulong disp;
                if (SymFromAddr(hp, a, out disp, symBuf))
                {
                    f.Name = Marshal.PtrToStringAnsi(new IntPtr(symBuf.ToInt64() + 84));
                    f.Start = (uint)Marshal.ReadInt64(symBuf, 56); f.Size = (uint)Marshal.ReadInt32(symBuf, 28);
                }
                else f.Name = "CvGameCoreDLL+" + (a - core.Base).ToString("X");
            }
            fnCache[a] = f; return f;
        };
        Func<uint, bool> inCore = a => a >= core.Base && a < core.Base + core.Size;
        // does a direct call to 'target' lead into the function that contains 'cur'?
        Func<uint, uint, bool> leadsTo = (target, cur) =>
        {
            if (!inCore(target)) return false;
            uint t = target;
            for (int hop = 0; hop < 2; hop++)
            {
                uint r = t - core.Base;
                if (image[r] == 0xE9) { t = (uint)(t + 5 + BitConverter.ToInt32(image, (int)r + 1)); if (!inCore(t)) return !inCore(cur); continue; }   // jmp thunk
                if (image[r] == 0xFF && image[r + 1] == 0x25) return !inCore(cur);                                                                      // import thunk
                break;
            }
            if (!inCore(cur)) return false;
            Fn fc = fn(cur);
            if (fc.Start == 0) return false;
            if (t == fc.Start) return true;
            return fc.Size > 0 && t >= fc.Start && t < fc.Start + fc.Size;
        };

        var selfFn = new Dictionary<string, int>();
        var modTot = new Dictionary<string, int>();
        var inclFn = new Dictionary<string, int>();
        var root = new Node { Name = "(all)" };
        int chained = 0; long depthSum = 0;
        for (int s = 0; s < samples; s++)
        {
            uint eip = eips[s];
            string leaf = fn(eip).Name; int c;
            selfFn.TryGetValue(leaf, out c); selfFn[leaf] = c + 1;
            Mod m = mods.FirstOrDefault(x => eip >= x.Base && eip < x.Base + x.Size);
            string mn = m == null ? "?" : m.Name;
            modTot.TryGetValue(mn, out c); modTot[mn] = c + 1;

            var cs = cands[s];
            var chain = new List<uint>();
            uint cur = eip;
            int i = 0, lastAccept = -1, firstMismatch = -1;
            while (i < cs.Length)
            {
                bool accept = false;
                if (cs[i].Direct) accept = leadsTo(cs[i].Target, cur);
                else
                {
                    // indirect call: look at the next direct candidate to decide
                    int j = i + 1; while (j < cs.Length && !cs[j].Direct) j++;
                    if (j >= cs.Length) accept = true;
                    else if (leadsTo(cs[j].Target, cur)) accept = false;        // the direct one continues from where we are: this one is stale
                    else if (leadsTo(cs[j].Target, cs[i].Addr)) accept = true;  // the direct one continues from this frame: it is real
                    else accept = !inCore(cur);                                  // undecided: keep it only when coming from outside the DLL
                }
                if (accept) { chain.Add(cs[i].Addr); cur = cs[i].Addr; lastAccept = i; firstMismatch = -1; i++; continue; }
                if (firstMismatch < 0 && cs[i].Direct) firstMismatch = i;
                if (firstMismatch >= 0 && i - Math.Max(lastAccept, 0) > 40)
                {
                    // nothing consistent for a long stretch: assume a tail call and resume from the first mismatch
                    i = firstMismatch; chain.Add(cs[i].Addr); cur = cs[i].Addr; lastAccept = i; firstMismatch = -1; i++; continue;
                }
                i++;
            }
            if (chain.Count > 0) { chained++; depthSum += chain.Count; }
            var seen = new HashSet<string>();
            var names = new List<string>();
            names.Add(leaf);
            foreach (uint a in chain) names.Add(fn(a).Name);
            foreach (string nme in names) if (seen.Add(nme)) { inclFn.TryGetValue(nme, out c); inclFn[nme] = c + 1; }
            // call tree, root first, game DLL frames only (plus the leaf module)
            Node node = root; node.Count++;
            for (int k = names.Count - 1; k >= 0 && names.Count - 1 - k < 26; k--)
            {
                Node kid;
                if (!node.Kids.TryGetValue(names[k], out kid)) { kid = new Node { Name = names[k] }; node.Kids[names[k]] = kid; }
                kid.Count++; node = kid;
            }
        }
        SymCleanup(hp); Marshal.FreeHGlobal(symBuf); CloseHandle(hp);

        double n = Math.Max(1, samples);
        sb.AppendLine(string.Format("stacks rebuilt for {0:F0}% of samples, mean depth {1:F1}", 100.0 * chained / n, chained > 0 ? (double)depthSum / chained : 0));
        sb.AppendLine(); sb.AppendLine("== time by module (self)");
        foreach (var kv in modTot.OrderByDescending(k => k.Value).Take(12)) sb.AppendLine(string.Format("{0,6:F1}%  {1}", 100.0 * kv.Value / n, kv.Key));
        sb.AppendLine(); sb.AppendLine("== functions by self time");
        foreach (var kv in selfFn.OrderByDescending(k => k.Value).Take(top)) sb.AppendLine(string.Format("{0,6:F2}%  {1}", 100.0 * kv.Value / n, Short(kv.Key)));
        sb.AppendLine(); sb.AppendLine("== functions by inclusive time");
        foreach (var kv in inclFn.OrderByDescending(k => k.Value).Take(top + 40)) sb.AppendLine(string.Format("{0,6:F1}%  {1}", 100.0 * kv.Value / n, Short(kv.Key)));
        sb.AppendLine(); sb.AppendLine(string.Format("== call tree (branches of at least {0}% of all samples)", treeMin));
        Print(sb, root, 0, n, treeMin);
        return sb.ToString();
    }

    static string Short(string s) { return s.Length > 150 ? s.Substring(0, 150) + "..." : s; }

    static void Print(StringBuilder sb, Node node, int depth, double n, double min)
    {
        foreach (var kid in node.Kids.Values.OrderByDescending(k => k.Count))
        {
            double pct = 100.0 * kid.Count / n;
            if (pct < min) continue;
            string nm = kid.Name.Length > 110 ? kid.Name.Substring(0, 110) + "..." : kid.Name;
            sb.AppendLine(string.Format("{0,5:F1}% {1}{2}", pct, new string(' ', Math.Min(depth, 40) * 2), nm));
            Print(sb, kid, depth + 1, n, min);
        }
    }
}
'@
Add-Type -TypeDefinition $src -Language CSharp
$p = Get-Process Civ4BeyondSword -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { "game is not running"; exit 1 }
$assets = Join-Path (Split-Path (Split-Path $PSScriptRoot)) 'Assets'
$r = [HzSampler2]::Run($p.Id, $Seconds, $IntervalMs, $assets, $Top, $StackWords, $TreeMin)
Set-Content -Path $Out -Value $r -Encoding utf8
$r.Split("`n") | Select-Object -First 14
