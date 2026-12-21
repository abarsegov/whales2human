// All timings enter through standard input as integer picoseconds.
// The two children are exchangeable. Requiring the first own mark to be
// on the left counts each partition once, independently of Python's anchor.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using System.Threading.Tasks;

internal sealed class Range
{
    public long low = long.MaxValue, high = long.MinValue;
    public uint loMask, hiMask;

    public void Add(long d, uint bits)
    {
        if (d < low || (d == low && bits < loMask)) { low = d; loMask = bits; }
        if (d > high || (d == high && bits < hiMask)) { high = d; hiMask = bits; }
    }

    public override string ToString() => $"{low} {loMask} {high} {hiMask}";
}

internal sealed class Summary
{
    public int count;
    public Range outside = new(), cue = new(), censor = new();

    public void Add((long outside, long cue, long censor) d, uint bits)
    {
        count++;
        outside.Add(d.outside,bits);
        cue.Add(d.cue,bits);
        censor.Add(d.censor,bits);
    }

    public void Merge(Summary part)
    {
        if (part.count == 0) return;
        count += part.count;
        MergeOne(outside,part.outside);
        MergeOne(cue,part.cue);
        MergeOne(censor,part.censor);
    }

    private static void MergeOne(Range all, Range part)
    {
        all.Add(part.low,part.loMask);
        all.Add(part.high,part.hiMask);
    }

    public override string ToString() => $"{count} {outside} {cue} {censor}";
}

internal static class ClockBounds
{
    private static long[] Read() => Console.ReadLine().Split(' ',StringSplitOptions.RemoveEmptyEntries)
        .Select(long.Parse).ToArray();

    private static void Main(string[] args)
    {
        bool verifyOnly = args.Length==1 && args[0]=="--check";
        int number = (int)Read()[0];
        var jobs = new List<Action>();
        int checks = 0;
        for(int z=0;z<number;z++)
        {
            long[] head = Read();
            int id = (int)head[0], n = (int)head[1], best4 = (int)head[2], best8 = (int)head[3];
            long scale = head[4];
            if (n<2 || n>28 || scale>long.MaxValue/n) throw new Exception("row limit");
            for (int i=1;i<=n;i++) if (scale%i!=0) throw new Exception("scale");
            var start = Read();
            var end = Read();
            var cueStart = Read();
            var cueEnd = Read();
            var unknown = Read();
            if (start.Length!=n || end.Length!=n || cueStart.Length!=cueEnd.Length)
                throw new Exception("bad input dimensions");
            var kernel = new ClockKernel(start,end,cueStart,cueEnd,unknown,scale);
            int m = (int)Read()[0];
            for (int i=0;i<m;i++)
            {
                var r = Read();
                uint a = (uint)r[0], b = ((1u<<n)-1)^a;
                var v = kernel.Evaluate(a);
                if (v!=(r[1],r[2],r[3]) || kernel.Evaluate(b)!=v)
                    throw new Exception($"Mismatch at group {id} mask {a}: {v} expected {r[1]}, {r[2]}, {r[3]}");
            }
            checks+=m;
            if(best4>=0 || best8>=0)
                jobs.Add(()=>Exhaust(id,start,end,best4,best8,kernel));
        }
        Console.WriteLine($"checked {number} {checks}");
        if (!verifyOnly) foreach(var job in jobs) job();
    }

    private static void Exhaust(int id, long[] start, long[] end, int best4, int best8, ClockKernel kernel)
    {
        int n = start.Length;
        var pairs = new List<uint>();
        for(int i=0;i<n;i++) for(int j=0;j<i;j++)
            if(Math.Max(start[i],start[j])<Math.Min(end[i],end[j]))
                pairs.Add((1u<<i)|(1u<<j));
        uint[] edges = pairs.ToArray();
        int limit = 1<<(n-1);
        const int step = 16384;
        var all4 = new Summary();
        var all8 = new Summary();
        var config = new ParallelOptions { MaxDegreeOfParallelism = Math.Min(6,Environment.ProcessorCount) };
        Parallel.For(0,(limit+step-1)/step,config,block=>
        {
            var a = new Summary();
            var b = new Summary();
            for (int j=block*step;j<Math.Min(limit,(block+1)*step);j++)
            {
                uint bits = ((uint)j<<1)|1u;
                int m = BitOperations.PopCount(bits);
                int smaller = Math.Min(m,n-m);
                if (smaller<4) continue;
                int residual = 0;
                foreach(uint edge in edges)
                {
                    uint hit = bits&edge;
                    if (hit==0 || hit==edge) residual++;
                }
                bool use4 = residual==best4;
                bool use8 = smaller>=8 && residual==best8;
                if (!use4 && !use8) continue;
                var v = kernel.Evaluate(bits);
                if (use4) a.Add(v,bits);
                if (use8) b.Add(v,bits);
            }
            lock(all4) { all4.Merge(a); all8.Merge(b); }
        });
        if (best4>=0) Console.WriteLine($"bounds {id} 4 {all4}");
        if (best8>=0) Console.WriteLine($"bounds {id} 8 {all8}");
    }
}
