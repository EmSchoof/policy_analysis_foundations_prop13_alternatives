"""Dollar amounts as text, in three styles. Each style is used in one place; the wording is deliberately
different (chart labels, plain-words panels, and tables), so do not merge them.

  dollars_chart  '$1.3M', '$85K', '−$0.2M'         matplotlib labels (the $ is escaped)
  dollars_words  '$913 million', '$1.10 billion'   overview panels, in plain words
  dollars_table  '$44.5B', '$100M', '$850K'        CSV exhibit tables
"""

from __future__ import annotations


def dollars_chart(v: float) -> str:
    """'$1.3M', '$85K', '−$0.2M'. The $ is escaped: matplotlib reads text between two
    unescaped $ signs as a math formula (it rendered '−0.2*M*(' on the pathway page)."""
    sign = "−" if v < 0 else ""
    a = abs(v)
    if a == 0:
        return "\\$0"
    for scale, suffix, digits in ((1e12, "T", 1), (1e9, "B", 1), (1e6, "M", 1), (0, "K", 0)):
        if a >= scale:
            body = f"{a / max(scale, 1e3):,.{digits}f}{suffix}"
            break
    return f"{sign}\\${body}"


def dollars_words(v: float) -> str:
    """'$913 million', '$1.10 billion', '$37 million' in plain words (billions: two decimals; $ escaped)."""
    a = abs(v)
    sign = "−" if v < 0 else ""
    if a >= 1e9:
        body = f"{a / 1e9:,.2f} billion"
    elif a >= 1e6:
        body = f"{a / 1e6:,.0f} million" if a >= 1e7 else f"{a / 1e6:,.1f} million"
    elif a >= 1e3:
        body = f"{a / 1e3:,.0f} thousand"
    else:
        body = f"{a:,.0f}"
    return f"{sign}\\${body}"


def dollars_table(v: float) -> str:
    """'$44.5B', '$100M', '$850K' as plain text (charts escape the $ themselves)."""
    a = abs(v)
    if a >= 1e12:
        return f"${v / 1e12:,.1f}T"
    if a >= 1e9:
        return f"${v / 1e9:,.1f}B"
    if a >= 1e6:
        return f"${v / 1e6:,.0f}M"
    return f"${v / 1e3:,.0f}K"
