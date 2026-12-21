using System;
using System.Numerics;

internal sealed class ClockKernel
{
    const long Join = 30_000_000_000_000L, Horizon = 60_000_000_000_000L, Cue = 2_000_000_000_000L;
    readonly long[] start, end, extStart, extEnd, firstUnknown, allStops, weights;
    readonly uint[] externalHits, siblingHits;
    readonly int n;
    readonly uint full;
    readonly long scale;

    public ClockKernel(long[] start, long[] end, long[] cueStart, long[] cueEnd, long[] unknown, long scale)
    {
        n = start.Length;
        if (n > 28 || end.Length != n || cueStart.Length != cueEnd.Length || scale <= 0)
            throw new ArgumentException("Invalid kernel dimensions or scale.");
        this.start = (long[])start.Clone(); this.end = (long[])end.Clone(); this.scale = scale;
        full = (1u << n) - 1;
        weights = new long[n + 1];
        for (int k = 1; k <= n; k++) {
            if (scale % k != 0) throw new ArgumentException("Scale must be divisible by every risk size.");
            weights[k] = scale / k;
        }
        // Merging external clusters preserves their reach and all bridges by own rows.
        var es = new System.Collections.Generic.List<long>();
        var ee = new System.Collections.Generic.List<long>();
        for (int k = 0; k < cueStart.Length; k++) {
            int z = es.Count - 1;
            if (z >= 0 && cueStart[k] <= ee[z] + Join) ee[z] = Math.Max(ee[z], cueEnd[k]);
            else { es.Add(cueStart[k]); ee.Add(cueEnd[k]); }
        }
        extStart = es.ToArray(); extEnd = ee.ToArray();
        firstUnknown = new long[n];
        for (int i = 0; i < n; i++) {
            int lo = 0, hi = unknown.Length;
            while (lo < hi) { int m = (lo + hi) / 2; if (unknown[m] <= end[i]) lo = m + 1; else hi = m; }
            firstUnknown[i] = lo < unknown.Length ? unknown[lo] : long.MaxValue;
        }
        allStops = new long[n]; Clusters(full, allStops);
        externalHits = new uint[n * n]; siblingHits = new uint[n * n * n];
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) {
            long elapsed = start[j] - end[i];
            if (elapsed <= 0 || elapsed > Horizon) continue;
            int pair = i * n + j;
            for (int h = 0; h < n; h++) {
                long t = end[h] + elapsed;
                for (int k = 0; k < cueEnd.Length; k++)
                    if (t - Cue < cueEnd[k] && cueEnd[k] <= t) { externalHits[pair] |= 1u << h; break; }
                uint hits = 0;
                for (int k = 0; k < n; k++) if (t - Cue < end[k] && end[k] <= t) hits |= 1u << k;
                siblingHits[pair * n + h] = hits;
            }
        }
    }

    void Clusters(uint members, Span<long> stops)
    {
        uint remaining = members, pending = 0;
        int e = 0;
        long reach = long.MinValue;
        bool active = false;
        while (remaining != 0 || e < extStart.Length) {
            int i = remaining != 0 ? BitOperations.TrailingZeroCount(remaining) : n;
            bool own = i < n && (e == extStart.Length || start[i] <= extStart[e]);
            long s = own ? start[i] : extStart[e], r = own ? end[i] : extEnd[e];
            if (active && s > reach + Join) {
                for (uint p = pending; p != 0; p &= p - 1) stops[BitOperations.TrailingZeroCount(p)] = reach;
                pending = 0; active = false;
            }
            reach = active ? Math.Max(reach, r) : r; active = true;
            if (own) { pending |= 1u << i; remaining &= remaining - 1; } else e++;
        }
        for (uint p = pending; p != 0; p &= p - 1) stops[BitOperations.TrailingZeroCount(p)] = reach;
    }

    public (long outside, long cue, long censor) Evaluate(uint left)
    {
        left &= full;
        var a = Child(left); var b = Child(full ^ left);
        return (a.outside + b.outside, a.cue + b.cue, a.censor + b.censor);
    }

    (long outside, long cue, long censor) Child(uint members)
    {
        if (members == 0) return (0, 0, 0);
        uint sibling = full ^ members;
        Span<long> stops = stackalloc long[n]; Clusters(members, stops);
        Span<long> lengths = stackalloc long[n * 3]; lengths.Clear();
        Span<int> targets = stackalloc int[n * 3]; targets.Fill(-1);
        for (uint p = members; p != 0; p &= p - 1) {
            int i = BitOperations.TrailingZeroCount(p);
            uint next = p & (p - 1);
            int j = next == 0 ? n : BitOperations.TrailingZeroCount(next);
            // Only the next same-child row determines overlap exclusion.
            if (j < n && start[j] <= end[i]) continue;
            long censorAt = firstUnknown[i];
            for (uint q = sibling; q != 0; q &= q - 1) {
                long s = start[BitOperations.TrailingZeroCount(q)];
                if (s > end[i]) { censorAt = Math.Min(censorAt, s); break; }
            }
            for (int mode = 0; mode < 3; mode++) {
                long stop = Math.Min(end[i] + Horizon, mode == 1 ? allStops[i] : stops[i]);
                bool ev = j < n && start[j] <= stop;
                if (ev) stop = start[j];
                long u = mode == 2 ? censorAt : firstUnknown[i];
                if (u < stop) { stop = u; ev = false; }
                if (stop <= end[i]) continue;
                lengths[mode * n + i] = stop - end[i];
                if (ev) targets[mode * n + i] = j;
            }
        }
        Span<long> result = stackalloc long[3]; result.Clear();
        for (int mode = 0; mode < 3; mode++) for (uint p = members; p != 0; p &= p - 1) {
            int i = BitOperations.TrailingZeroCount(p), j = targets[mode * n + i];
            if (j < 0) continue;
            int pair = i * n + j, risk = 0, exposed = 0;
            bool observed = false;
            long elapsed = lengths[mode * n + i];
            for (uint q = members; q != 0; q &= q - 1) {
                int h = BitOperations.TrailingZeroCount(q);
                if (lengths[mode * n + h] < elapsed) continue;
                risk++;
                bool hit = (externalHits[pair] & (1u << h)) != 0 ||
                    (mode == 1 && (siblingHits[pair * n + h] & sibling) != 0);
                if (hit) exposed++;
                if (h == i) observed = hit;
            }
            result[mode] += weights[risk] * exposed - (observed ? scale : 0);
        }
        return (result[0], result[1], result[2]);
    }
}
