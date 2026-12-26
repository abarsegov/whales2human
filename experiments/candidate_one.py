"""Causal context based on cross-channel phase and local tempo imbalance."""


def context(history):
    if len(history) < 3:
        return (0, 0, 0)

    points = history[-64:]
    last = points[-1][0]
    times = [[], []]
    for time, channel in reversed(points):
        if len(times[channel]) < 4:
            times[channel].append(time)

    recent_gaps = [points[i][0] - points[i - 1][0]
                   for i in range(max(1, len(points) - 16), len(points))]
    positive = sorted(gap for gap in recent_gaps if gap > 0)
    scale = positive[len(positive) // 2] if positive else 1

    ages = [last - group[0] if group else 8 * scale for group in times]
    phase = 0 if ages[0] == ages[1] else (1 if ages[0] < ages[1] else 2)
    separation = abs(ages[0] - ages[1])
    distance = 0 if separation < scale else (1 if separation < 4 * scale else 2)

    def pulse_span(group):
        return group[0] - group[-1] if len(group) > 1 else 8 * scale

    spans = [pulse_span(group) for group in times]
    imbalance = 0 if spans[0] * 2 < spans[1] else (
        2 if spans[1] * 2 < spans[0] else 1)
    return (phase, distance, imbalance)
