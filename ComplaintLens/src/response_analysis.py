"""Response analysis for ComplaintLens."""


def timely(d):
    """Unknown response flags are outside the denominator."""
    flags = d["Timely response?"].dropna().str.strip().str.lower()
    known = flags[flags.isin(["yes", "no"])]
    return (100 * known.eq("yes").mean() if len(known) else float("nan"), len(known))
