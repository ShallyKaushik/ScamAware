"""Short-form reel script generator (15-45s, 5-6 scenes, hook, voiceover, captions)."""

from typing import Literal

from models.analyze import ScamAnalysisResult
from models.generate import ReelContent, ReelScene
from services.formats.common import (
    BRANDING_TEXT,
    VERIFIED_GUIDANCE,
    build_analysis_context,
)
from services.gemini_service import call_gemini_structured

REEL_SYSTEM_INSTRUCTION = (
    "You are a short-video scriptwriter for ScamAware by EnfoldAI. "
    "Generate a punchy 15 to 45 second Instagram Reel script in the requested language with 5 to 6 scenes. "
    "Structure the storytelling arc clearly across the scenes: "
    "Scene 1: strong visual hook within the first 2 seconds; "
    "Scene 2: show how the scam trap works; "
    "Scene 3: highlight key red flags/indicators; "
    "Scene 4: clear 'never do this' protection rule; "
    "Scene 5-6: memorable safety takeaway + official reporting (1930, cybercrime.gov.in, "
    "and Chakshu on Sanchar Saathi where relevant) plus EnfoldAI branding. "
    "Keep each 'caption' short and punchy (3-7 words) for kinetic on-screen display, "
    "and keep 'voiceover' conversational and natural. Never invent other numbers or URLs."
)


def _build_fallback_reel(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> ReelContent:
    """Create a 30-second, 5-scene reel script fallback in English or Hindi."""
    if language == "hi":
        hook = f"रुकिए! क्या आपको भी {analysis.scam_category} का ऐसा मैसेज आया है?"
        scenes = [
            ReelScene(
                scene_number=1,
                duration_seconds=5,
                visual_cue="फोन स्क्रीन पर संदिग्ध मैसेज पॉप-अप दिखाते हुए।",
                voiceover=hook,
                caption="रुकिए! क्या यह असली है या स्कैम?",
            ),
            ReelScene(
                scene_number=2,
                duration_seconds=6,
                visual_cue="स्क्रीन पर लाल चेतावनी आइकन के साथ हाइलाइट।",
                voiceover=f"यह {analysis.scam_category} का संकेत हो सकता है, जहां जल्दी करने का दबाव बनाया जाता है।",
                caption=f"{analysis.scam_category}: लाल संकेतों को पहचानें",
            ),
            ReelScene(
                scene_number=3,
                duration_seconds=6,
                visual_cue="OTP और UPI भुगतान स्क्रीन पर क्रॉस चिह्न।",
                voiceover="कभी भी अनजान लिंक न खोलें और न ही फीस, OTP या UPI पिन साझा करें।",
                caption="लिंक, फीस और OTP से दूर रहें",
            ),
            ReelScene(
                scene_number=4,
                duration_seconds=6,
                visual_cue="आधिकारिक वेबसाइट या ऐप खोलते हुए व्यक्ति।",
                voiceover="किसी भी दावे की पुष्टि केवल कंपनी की आधिकारिक वेबसाइट या ऐप से ही करें।",
                caption="हमेशा आधिकारिक स्रोत से जांच करें",
            ),
            ReelScene(
                scene_number=5,
                duration_seconds=7,
                visual_cue="1930, cybercrime.gov.in, Chakshu और EnfoldAI का बैज दिखाते हुए।",
                voiceover="धोखाधड़ी होने पर 1930 पर कॉल करें या cybercrime.gov.in और संचार साथी के चक्षु पोर्टल पर रिपोर्ट करें। EnfoldAI द्वारा ScamAware।",
                caption="रिपोर्ट: 1930 | cybercrime.gov.in | Chakshu | EnfoldAI",
            ),
        ]
        return ReelContent(
            scam_category=analysis.scam_category,
            duration_seconds=30,
            opening_hook=hook,
            scenes=scenes,
            official_guidance=VERIFIED_GUIDANCE["hi"],
            branding=BRANDING_TEXT["hi"],
        )

    hook = f"Stop! Did you just receive a suspicious {analysis.scam_category} message?"
    scenes = [
        ReelScene(
            scene_number=1,
            duration_seconds=5,
            visual_cue="Close-up of a phone screen showing an urgent message alert.",
            voiceover=hook,
            caption="STOP: Is this message a scam?",
        ),
        ReelScene(
            scene_number=2,
            duration_seconds=6,
            visual_cue="Highlight red flags on screen with warning icons.",
            voiceover=f"Scammers use {analysis.scam_category.lower()} tactics and urgency to push quick mistakes.",
            caption=f"Spot {analysis.scam_category} red flags",
        ),
        ReelScene(
            scene_number=3,
            duration_seconds=6,
            visual_cue="Animated red X over payment buttons and OTP fields.",
            voiceover="Never pay upfront fees, click unverified links, or share OTPs or PINs.",
            caption="Never pay fees or share OTPs",
        ),
        ReelScene(
            scene_number=4,
            duration_seconds=6,
            visual_cue="Person opening an official app directly instead of tapping a link.",
            voiceover="Always verify claims independently through an official app or website.",
            caption="Verify on official channels only",
        ),
        ReelScene(
            scene_number=5,
            duration_seconds=7,
            visual_cue="End card with 1930, cybercrime.gov.in, Chakshu, and ScamAware by EnfoldAI.",
            voiceover="Report cyber fraud on 1930 or cybercrime.gov.in, and report scam calls or texts on Chakshu via Sanchar Saathi. ScamAware by EnfoldAI.",
            caption="1930 | cybercrime.gov.in | Chakshu | EnfoldAI",
        ),
    ]
    return ReelContent(
        scam_category=analysis.scam_category,
        duration_seconds=30,
        opening_hook=hook,
        scenes=scenes,
        official_guidance=VERIFIED_GUIDANCE["en"],
        branding=BRANDING_TEXT["en"],
    )


async def generate_reel(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> tuple[ReelContent, Literal["gemini", "rule_based_fallback"], str | None]:
    """Generate a 15-45s reel script using Gemini with fallback."""
    prompt = (
        "Create a 15 to 45 second awareness reel script with 5 to 6 scenes from this scam analysis.\n\n"
        f"{build_analysis_context(analysis, language)}"
    )

    result, reason = await call_gemini_structured(
        prompt=prompt,
        system_instruction=REEL_SYSTEM_INSTRUCTION,
        response_schema=ReelContent,
        temperature=0.35,
    )
    if result is not None:
        result.scam_category = analysis.scam_category
        return result, "gemini", None

    return _build_fallback_reel(analysis, language), "rule_based_fallback", reason
