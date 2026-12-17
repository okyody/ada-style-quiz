"""Ada's deterministic styling engine. Uses only the Python standard library.

Partial answer mappings are accepted, as in the original quiz. Unlike the
original frontend, malformed or unknown answers raise ValueError rather than
being silently ignored. Neutral answers and missing answers add zero points.
"""

import argparse
import json
from collections.abc import Mapping
from copy import deepcopy

TEMPERAMENT_ORDER = ("cool", "relaxed", "vivid", "neat")
DIMENSIONS = {
    "01": "Color preferences",
    "02": "Line and silhouette preferences",
    "03": "Fabric preferences",
    "04": "Occasion preferences",
    "05": "Expression style",
}


def _question(number, dimension, text, options):
    return {
        "id": f"q{number}",
        "dimension_index": dimension,
        "dimension_name": DIMENSIONS[dimension],
        "text": text,
        "options": [
            {
                "id": f"q{number}{letter}",
                "label": label,
                "type": temperament,
                "score": score,
            }
            for letter, (label, temperament, score) in zip("abc", options)
        ],
    }


QUIZ_QUESTIONS = [
    _question(1, "01", "When you open your wardrobe, which colors dominate?", [
        ("Black, white and gray, with an occasional cool-toned latte shade.", "cool", 2),
        ("Oatmeal, beige and apricot: a wardrobe full of earth tones.", "relaxed", 1),
        ("No fixed palette; I buy according to my mood.", None, 0),
    ]),
    _question(2, "01", "What is your first reaction to bright colors?", [
        ("It depends on the occasion; I try them occasionally.", None, 0),
        ("Wear them outright: the more noticeable, the better.", "vivid", 2),
        ("Use just a small accent in an accessory.", "neat", 1),
    ]),
    _question(3, "01", "Which color combination feels most pleasing to you?", [
        ("Oatmeal, coffee and cream layered together.", "relaxed", 2),
        ("Different shades of one color: quiet, with depth.", "cool", 1),
        ("No preference; whatever comes together easily.", None, 0),
    ]),
    _question(4, "02", "What do you look at first in a jacket?", [
        ("Whether the shoulder line is clearly defined and straight.", "neat", 2),
        ("Whether the silhouette is exaggerated and voluminous.", "vivid", 1),
        ("I have not thought much about it; I try it on first.", None, 0),
    ]),
    _question(5, "02", "How do you like your trousers to fall?", [
        ("Ankle length: showing the ankles feels sharpest.", "neat", 1),
        ("Just covering the tops of my shoes, falling straight down.", "cool", 2),
        ("If they are too long, I casually roll them up.", None, 0),
    ]),
    _question(6, "02", "Which silhouette would you rather try?", [
        ("Loose, dropped shoulders, with freedom to move.", "relaxed", 1),
        ("Big volume and a dramatic outline people remember.", "vivid", 2),
        ("Basic shapes are fine.", None, 0),
    ]),
    _question(7, "03", "On a limited budget, which fabrics would you spend on?", [
        ("Structured fabrics such as wool and worsted cloth.", "neat", 1),
        ("Soft fabrics such as cotton, linen, knitwear and suede.", "relaxed", 2),
        ("Whatever is discounted this season.", None, 0),
    ]),
    _question(8, "03", "When handling a new garment, what do you check first?", [
        ("How it drapes and whether it follows the body.", "cool", 2),
        ("Whether the color is true and the sheen is strong enough.", "vivid", 1),
        ("I do not pay much attention; I look at the design.", None, 0),
    ]),
    _question(9, "03", "What bothers you most about a fabric?", [
        ("Wrinkles and limpness that leave it shapeless.", "neat", 2),
        ("Stiffness that digs in when I move.", "relaxed", 1),
        ("Either is fine; it depends on the outfit.", None, 0),
    ]),
    _question(10, "04", "For a weekend gathering with friends, you would...", [
        ("Dress a little brighter than usual.", "vivid", 2),
        ("Stick to my usual quiet, dark colors.", "cool", 1),
        ("Dress much as I normally do.", None, 0),
    ]),
    _question(11, "04", "How much time do you allow for getting dressed?", [
        ("Ten minutes: clothes are there to be worn.", "relaxed", 2),
        ("I plan the outfit the night before and simply change into it.", "neat", 1),
        ("It depends on my mood.", None, 0),
    ]),
    _question(12, "04", "For an occasion where you need to be at your best, you...", [
        ("Choose something unobtrusive and let my substance speak.", "cool", 1),
        ("Wear a sharply tailored outfit, say my piece and go.", "neat", 2),
        ("Dress much as I normally do.", None, 0),
    ]),
    _question(13, "05", "What would you like people to remember about you?", [
        ("An atmosphere that is hard to describe but memorable.", "cool", 2),
        ("The color they notice at first glance.", "vivid", 1),
        ("I have not thought about being remembered.", None, 0),
    ]),
    _question(14, "05", "Which compliment about your outfit feels best?", [
        ('"You look so comfortable."', "relaxed", 2),
        ('"That piece is beautifully cut."', "neat", 1),
        ("Any compliment is welcome.", None, 0),
    ]),
    _question(15, "05", "In a group photo, you would like to...", [
        ("Look natural wherever I stand.", "relaxed", 1),
        ("Be in the spot that catches the eye most.", "vivid", 2),
        ("Preferably not be photographed.", None, 0),
    ]),
]
QUIZ_TOTAL = len(QUIZ_QUESTIONS)


def _formula(top, bottom, shoes, accessory):
    return dict(top=top, bottom=bottom, shoes=shoes, accessory=accessory)


TEMPERAMENT_RESULTS = {
    "cool": {
        "id": "cool",
        "label": "Cool",
        "summary": (
            "Muted colors, breathing room and straight lines. You are not the "
            "first burst of excitement; you are the person people look back at."
        ),
        "formulas": [
            _formula(
                "Cool-gray turtleneck knit", "Draped wide-leg tailored trousers",
                "Black pointed-toe ankle boots", "One fine silver chain",
            ),
            _formula(
                "Crisp white shirt", "Straight ankle-length cigarette trousers",
                "Black loafers", "Logo-free tote bag",
            ),
            _formula(
                "Long gray waistcoat", "Tonal straight skirt",
                "Nude slim-heeled shoes", "Small cool-silver stud earrings",
            ),
        ],
        "pitfalls": [
            "Large areas of warm orange or yellow may make the palette look muddy.",
            "Ruffles or lace in two or more places can crowd out the breathing room.",
            "Floor-length wide legs plus dropped shoulders can shorten the silhouette.",
        ],
    },
    "relaxed": {
        "id": "relaxed",
        "label": "Relaxed",
        "summary": (
            "Earth tones, soft fabrics and an unforced attitude. Comfort is "
            "not a compromise for you; it is a look you choose."
        ),
        "formulas": [
            _formula(
                "Oatmeal dropped-shoulder knit", "Wide-leg linen trousers",
                "Flat canvas shoes", "Long cotton-linen scarf",
            ),
            _formula(
                "Loose cream-white shirt", "Light-wash straight jeans",
                "White low-top sneakers", "Woven rattan handbag",
            ),
            _formula(
                "Heather-gray knitted cardigan", "Wide corduroy trousers",
                "Round-toe loafers", "Fine shell necklace",
            ),
        ],
        "pitfalls": [
            "A tight turtleneck gripping the neck can erase the relaxed feeling.",
            "Bright colors in more than three places can turn ease into clutter.",
            "Too many sequins or metal details can overpower the sense of comfort.",
        ],
    },
    "vivid": {
        "id": "vivid",
        "label": "Vivid",
        "summary": (
            "Saturated colors, bold silhouettes and presence. When you walk "
            "in, the room seems to turn its brightness up a notch."
        ),
        "formulas": [
            _formula(
                "Royal-blue pullover knit", "Pure-white wide-leg trousers",
                "Red pointed-toe shoes", "Large gold earrings",
            ),
            _formula(
                "True-red satin shirt", "Black straight skirt",
                "Nude heels", "Wide polished bangle",
            ),
            _formula(
                "Loose orange sweatshirt", "White cargo trousers",
                "Colorful sneakers", "Small printed square scarf",
            ),
        ],
        "pitfalls": [
            "An entirely muted outfit may make the overall impression look dull.",
            "Bright colors in more than three places leave the eye without a focus.",
            "Heavy dark fabrics on the upper body can overshadow your brightness.",
        ],
    },
    "neat": {
        "id": "neat",
        "label": "Neat",
        "summary": (
            "Straight lines, structure and no excess. Whatever reaches your "
            "hands seems to arrange itself neatly."
        ),
        "formulas": [
            _formula(
                "Navy blazer", "White ankle-length cigarette trousers",
                "Black loafers", "Watch with a slim steel bracelet",
            ),
            _formula(
                "White shirt, buttoned up to the second button",
                "Black straight tailored trousers",
                "Black pointed-toe slim heels", "Structured handbag",
            ),
            _formula(
                "Layered gray waistcoat", "Straight skirt",
                "Black Chelsea boots", "Thin metal-frame glasses",
            ),
        ],
        "pitfalls": [
            "An oversized jacket and trousers together can swallow your outline.",
            "Small floral prints and ruffles interrupt straight lines; choose just one.",
            "Trouser hems pooling over shoes undo the sharp finish.",
        ],
    },
}

SUB_TYPE_TIPS = {
    "cool": {
        "relaxed": "Keep the palette muted; let one soft piece loosen the straight lines.",
        "vivid": "Keep generous breathing room and add just one bright accessory.",
        "neat": "Start with cool colors, sharpen the tailoring and use at most three color blocks.",
    },
    "relaxed": {
        "cool": "Add one gray-toned piece to your earth tones to refine the easy mood.",
        "vivid": "Add a small saturated accent to soft fabrics, such as a pair of shoes.",
        "neat": "Keep the ease, but retain one crisp line at the trouser hem or cuff.",
    },
    "vivid": {
        "cool": "Frame bright color with cool tones: royal blue with black and white feels lively yet composed.",
        "relaxed": "Choose saturated color in soft fabrics for a more easygoing brightness.",
        "neat": "Give bright color to one hero piece and finish the rest with straight lines.",
    },
    "neat": {
        "cool": "Add a transitional layer of cool gray for a quieter presence.",
        "relaxed": "Include one soft piece alongside the structure; give yourself room to relax.",
        "vivid": "Add colorful shoes or a bright belt to your black-and-white straight lines.",
    },
}


def score_answers(answers):
    """Return scores, main and sub for a partial or complete answer mapping.

    Keys must be question IDs and values must be that question's option IDs.
    Raises ValueError for invalid containers, keys, values or mismatched options.
    All ties, including all-zero scores, use cool > relaxed > vivid > neat.
    """
    if not isinstance(answers, Mapping):
        raise ValueError("answers must be a mapping of question IDs to option IDs")

    questions = {question["id"]: question for question in QUIZ_QUESTIONS}
    scores = dict.fromkeys(TEMPERAMENT_ORDER, 0)

    for question_id, option_id in answers.items():
        if not isinstance(question_id, str) or question_id not in questions:
            raise ValueError(f"Unknown question ID: {question_id!r}")
        if not isinstance(option_id, str):
            raise ValueError(f"Option for {question_id} must be a string")
        option = next(
            (item for item in questions[question_id]["options"]
             if item["id"] == option_id),
            None,
        )
        if option is None:
            raise ValueError(f"Invalid option {option_id!r} for {question_id}")
        if option["type"] is not None:
            scores[option["type"]] += option["score"]

    ranked = sorted(TEMPERAMENT_ORDER, key=lambda item: -scores[item])
    return {"scores": scores, "main": ranked[0], "sub": ranked[1]}


def build_report(answers):
    """Return an independent JSON-serializable styling report."""
    result = score_answers(answers)
    return {
        **result,
        "answered": len(answers),
        "total": QUIZ_TOTAL,
        "main_profile": deepcopy(TEMPERAMENT_RESULTS[result["main"]]),
        "sub_label": TEMPERAMENT_RESULTS[result["sub"]]["label"],
        "sub_tip": SUB_TYPE_TIPS[result["main"]][result["sub"]],
    }


def format_report(answers):
    report = build_report(answers)
    profile = report["main_profile"]
    lines = [
        "Ada | Your style report",
        f"Primary: {profile['label']} | Secondary: {report['sub_label']}",
        "Scores: " + ", ".join(
            f"{item}={report['scores'][item]}" for item in TEMPERAMENT_ORDER
        ),
        f"Answers: {report['answered']}/{report['total']}",
        "",
        profile["summary"],
        "",
        "Three outfit formulas:",
    ]
    for index, formula in enumerate(profile["formulas"], 1):
        lines.append(
            f"{index}. " + " + ".join(
                formula[key] for key in ("top", "bottom", "shoes", "accessory")
            )
        )
    lines.extend(["", "Style pitfalls:"])
    lines.extend(f"- {item}" for item in profile["pitfalls"])
    lines.extend([
        "",
        f"Borrow from your secondary style: {report['sub_tip']}",
        "",
        "A preference-based styling exercise, not a scientific assessment.",
        "If scores tie, the fixed order is Cool, Relaxed, Vivid, Neat.",
        "Send restart to take the quiz again.",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--answers",
        help='JSON mapping, for example \'{"q1": "q1a"}\'; partial input is allowed',
    )
    parser.add_argument(
        "--self-test", action="store_true", help="Run standard-library smoke checks"
    )
    args = parser.parse_args()

    if args.self_test:
        for temperament in TEMPERAMENT_ORDER:
            answers = {}
            for question in QUIZ_QUESTIONS:
                option = next(
                    (item for item in question["options"]
                     if item["type"] == temperament),
                    next(item for item in question["options"] if item["type"] is None),
                )
                answers[question["id"]] = option["id"]
            if score_answers(answers)["main"] != temperament:
                raise RuntimeError(f"Self-test failed for {temperament}")
        if score_answers({}) != {
            "scores": dict.fromkeys(TEMPERAMENT_ORDER, 0),
            "main": "cool", "sub": "relaxed",
        }:
            raise RuntimeError("All-zero tie self-test failed")
        print("All engine self-tests passed.")
        return

    if args.answers is not None:
        try:
            answers = json.loads(args.answers)
            print(json.dumps(build_report(answers), indent=2))
        except (ValueError, TypeError) as exc:
            parser.error(str(exc))
        return

    answers = {}
    for index, question in enumerate(QUIZ_QUESTIONS, 1):
        print(f"\n{index}/{QUIZ_TOTAL} | {question['dimension_name']}")
        print(question["text"])
        for letter, option in zip("abc", question["options"]):
            print(f"{letter.upper()}. {option['label']}")
        while True:
            try:
                choice = input("Choose A, B or C: ").strip().lower()
            except EOFError:
                parser.exit(1, "\nInput ended before the quiz was complete.\n")
            if choice in ("a", "b", "c"):
                answers[question["id"]] = question["id"] + choice
                break
            print("Please enter A, B or C.")
    print("\n" + format_report(answers))


if __name__ == "__main__":
    main()
