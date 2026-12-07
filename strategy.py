def moving_average(closes, n):
    """Average of the last n closes at each bar; None until there are n of them."""
    out = []
    for i in range(len(closes)):
        out.append(None if i + 1 < n else sum(closes[i + 1 - n:i + 1]) / n)
    return out


def get_signals(closes, fast=10, slow=30):
    """'buy' when the fast average crosses above the slow one, 'sell' when it crosses below."""
    f = moving_average(closes, fast)
    s = moving_average(closes, slow)
    signals = ["hold"] * len(closes)
    for i in range(1, len(closes)):
        if None in (f[i], s[i], f[i - 1], s[i - 1]):
            continue
        if f[i - 1] <= s[i - 1] and f[i] > s[i]:
            signals[i] = "buy"
        elif f[i - 1] >= s[i - 1] and f[i] < s[i]:
            signals[i] = "sell"
    return signals
