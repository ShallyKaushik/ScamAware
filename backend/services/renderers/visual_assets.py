"""Inline vector SVG illustrations and category themes for visual renderers."""

from typing import Literal

ThemeKey = Literal["job", "phishing", "payment", "general"]


def classify_scam_theme(scam_category: str = "", fallback_text: str = "") -> ThemeKey:
    """Map scam category or headline text to a visual illustration/layout theme."""
    combined = f"{scam_category} {fallback_text}".lower()
    if any(k in combined for k in ("job", "employment", "recruit", "work from home", "नौकरी")):
        return "job"
    if any(k in combined for k in ("phish", "kyc", "bank", "otp", "link", "केवाईसी", "बैंक")):
        return "phishing"
    if any(
        k in combined
        for k in ("upi", "payment", "fee", "lottery", "prize", "electric", "bill", "यूपीआई", "बिजली", "लॉटरी")
    ):
        return "payment"
    return "general"


def get_category_svg(theme: ThemeKey, size: int = 220) -> str:
    """Return a clean, high-contrast vector SVG focal illustration for a scam theme."""
    if theme == "job":
        # Briefcase + blocked rupee/fee symbol
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 220 220" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="110" cy="110" r="102" fill="#0F2942" stroke="#3B82F6" stroke-width="3"/>
  <rect x="48" y="76" width="124" height="86" rx="14" fill="#1E3A5F" stroke="#93C5FD" stroke-width="3.5"/>
  <path d="M84 76V62C84 55.3726 89.3726 50 96 50H124C130.627 50 136 55.3726 136 62V76" stroke="#93C5FD" stroke-width="3.5"/>
  <path d="M48 108H172" stroke="#60A5FA" stroke-width="3"/>
  <circle cx="154" cy="146" r="34" fill="#991B1B" stroke="#FCA5A5" stroke-width="3.5"/>
  <path d="M141 133L167 159M167 133L141 159" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>
  <text x="110" y="138" text-anchor="middle" fill="#F8FAFC" font-family="Segoe UI, sans-serif" font-size="28" font-weight="800">₹0 FEE</text>
</svg>"""

    if theme == "phishing":
        # Suspicious link bar + phishing hook + lock alert
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 220 220" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="110" cy="110" r="102" fill="#111827" stroke="#60A5FA" stroke-width="3"/>
  <rect x="40" y="64" width="140" height="92" rx="14" fill="#1F2937" stroke="#93C5FD" stroke-width="3.5"/>
  <rect x="54" y="78" width="112" height="22" rx="6" fill="#0F172A" stroke="#EF4444" stroke-width="2"/>
  <text x="110" y="93" text-anchor="middle" fill="#FCA5A5" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700">http://fake-kyc...</text>
  <path d="M110 108V128C110 136 102 142 94 142C86 142 82 135 84 128" stroke="#FBBF24" stroke-width="4.5" stroke-linecap="round"/>
  <circle cx="154" cy="142" r="28" fill="#B91C1C" stroke="#FECACA" stroke-width="3"/>
  <text x="154" y="151" text-anchor="middle" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="28" font-weight="800">!</text>
</svg>"""

    if theme == "payment":
        # Smartphone UPI / QR shield with stop badge
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 220 220" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="110" cy="110" r="102" fill="#0F172A" stroke="#10B981" stroke-width="3"/>
  <rect x="68" y="42" width="84" height="136" rx="14" fill="#1E293B" stroke="#94A3B8" stroke-width="3.5"/>
  <rect x="82" y="64" width="56" height="56" rx="8" fill="#FFFFFF"/>
  <rect x="89" y="71" width="16" height="16" fill="#0F172A"/>
  <rect x="115" y="71" width="16" height="16" fill="#0F172A"/>
  <rect x="89" y="97" width="16" height="16" fill="#0F172A"/>
  <rect x="115" y="97" width="16" height="16" fill="#2563EB"/>
  <circle cx="152" cy="146" r="30" fill="#B45309" stroke="#FDE68A" stroke-width="3.5"/>
  <path d="M138 146H166" stroke="#FFFFFF" stroke-width="5.5" stroke-linecap="round"/>
</svg>"""

    # General cyber-safety shield + alert
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 220 220" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="110" cy="110" r="102" fill="#0F2942" stroke="#60A5FA" stroke-width="3"/>
  <path d="M110 42L164 64V108C164 143 141 172 110 184C79 172 56 143 56 108V64L110 42Z" fill="#1E3A5F" stroke="#93C5FD" stroke-width="4"/>
  <path d="M110 78V118" stroke="#FBBF24" stroke-width="8" stroke-linecap="round"/>
  <circle cx="110" cy="138" r="6" fill="#FBBF24"/>
</svg>"""


def get_story_svg(
    role: Literal["hook", "trap", "redflag", "shield", "verify", "report"],
    size: int = 160,
) -> str:
    """Return a clean scene/slide storytelling SVG icon."""
    if role == "hook":
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 160 160" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="80" cy="80" r="72" fill="#7F1D1D" stroke="#FCA5A5" stroke-width="3.5"/>
  <path d="M80 34L126 114H34L80 34Z" fill="#FEF08A" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round"/>
  <path d="M80 62V88" stroke="#7F1D1D" stroke-width="7" stroke-linecap="round"/>
  <circle cx="80" cy="102" r="4.5" fill="#7F1D1D"/>
</svg>"""

    if role == "trap":
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 160 160" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="16" y="24" width="128" height="92" rx="18" fill="#1E293B" stroke="#60A5FA" stroke-width="3.5"/>
  <path d="M46 116L36 138L68 116" fill="#1E293B" stroke="#60A5FA" stroke-width="3.5" stroke-linejoin="round"/>
  <rect x="34" y="46" width="92" height="14" rx="7" fill="#EF4444"/>
  <rect x="34" y="72" width="70" height="12" rx="6" fill="#94A3B8"/>
  <rect x="34" y="92" width="52" height="10" rx="5" fill="#64748B"/>
</svg>"""

    if role == "redflag":
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 160 160" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="80" cy="80" r="72" fill="#451A03" stroke="#F59E0B" stroke-width="3.5"/>
  <path d="M48 34V126" stroke="#F8FAFC" stroke-width="6" stroke-linecap="round"/>
  <path d="M52 38H120L104 62L120 86H52V38Z" fill="#EF4444" stroke="#FECACA" stroke-width="2.5" stroke-linejoin="round"/>
</svg>"""

    if role == "shield":
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 160 160" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M80 18L134 40V78C134 112 112 136 80 146C48 136 26 112 26 78V40L80 18Z" fill="#064E3B" stroke="#34D399" stroke-width="4"/>
  <rect x="58" y="72" width="44" height="36" rx="8" fill="#ECFDF5"/>
  <path d="M66 72V60C66 52.268 72.268 46 80 46C87.732 46 94 52.268 94 60V72" stroke="#ECFDF5" stroke-width="5"/>
  <circle cx="80" cy="90" r="5" fill="#064E3B"/>
</svg>"""

    if role == "verify":
        return f"""<svg width="{size}" height="{size}" viewBox="0 0 160 160" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="72" cy="72" r="46" fill="#0F2942" stroke="#60A5FA" stroke-width="4"/>
  <path d="M52 72L66 86L94 56" stroke="#34D399" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M105 105L136 136" stroke="#93C5FD" stroke-width="10" stroke-linecap="round"/>
</svg>"""

    # report
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 160 160" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="80" cy="80" r="72" fill="#0F2942" stroke="#34D399" stroke-width="3.5"/>
  <path d="M80 34L122 50V78C122 104 104 122 80 130C56 122 38 104 38 78V50L80 34Z" fill="#1E3A5F" stroke="#93C5FD" stroke-width="3"/>
  <text x="80" y="90" text-anchor="middle" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="26" font-weight="800">1930</text>
</svg>"""
