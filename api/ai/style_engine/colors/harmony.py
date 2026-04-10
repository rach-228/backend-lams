def detect_harmony(hue_angles):
    hue_angles.sort()

    diffs = []
    for i in range(len(hue_angles)):
        for j in range(i+1, len(hue_angles)):
            diffs.append(abs(hue_angles[i] - hue_angles[j]))

    if any(d <= 15 for d in diffs):
        return "monochrome"
    if any(d <= 30 for d in diffs):
        return "analogous"
    if any(160 <= d <= 200 for d in diffs):
        return "complementary"
    if any(100 <= d <= 140 for d in diffs):
        return "triadic"

    return "chaotic"
