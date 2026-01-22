#!/usr/bin/env python3
"""
Keyboard Smash Detector
Detects if text looks like a keyboard smash (e.g., 'asdkjhasd') or normal typing.

Run:
  python keyboard_smash_detector.py
"""

import re

ROW_PATTERNS = [
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "1234567890",
]

def _longest_run(s: str) -> int:
    """Longest streak of the same character (e.g., 'aaaa' -> 4)."""
    best = cur = 1
    for i in range(1, len(s)):
        cur = cur + 1 if s[i] == s[i - 1] else 1
        best = max(best, cur)
    return best

def _row_walk_score(s: str) -> float:
    """
    Measures how much the string follows a keyboard row forwards/backwards.
    Higher => more smash-like (e.g., 'asdfgh' or 'lkj').
    """
    if len(s) < 4:
        return 0.0

    s = re.sub(r"[^a-z0-9]", "", s.lower())
    if len(s) < 4:
        return 0.0

    hits = 0
    total = 0
    for i in range(len(s) - 2):
        tri = s[i:i+3]
        total += 1
        for row in ROW_PATTERNS:
            if tri in row or tri in row[::-1]:
                hits += 1
                break
    return hits / max(total, 1)

def smash_score(text: str) -> float:
    """
    Returns a score in [0, 1]. Higher => more likely a keyboard smash.
    """
    raw = text.strip()
    if len(raw) < 4:
        return 0.0

    s = raw.lower()

    # Features
    letters_digits = re.findall(r"[a-z0-9]", s)
    if not letters_digits:
        return 0.0

    unique_ratio = len(set(letters_digits)) / len(letters_digits)
    vowel_ratio = sum(c in "aeiou" for c in letters_digits) / len(letters_digits)
    repeat_run = _longest_run(letters_digits) if len(letters_digits) >= 2 else 1
    row_score = _row_walk_score(s)

    # Heuristic scoring (tiny + simple)
    score = 0.0

    # Smash usually has low vowels, high uniqueness, and/or keyboard-row walks
    if vowel_ratio < 0.25:
        score += 0.25
    if unique_ratio > 0.55:
        score += 0.25
    if row_score > 0.35:
        score += 0.35
    if repeat_run >= 4:
        score += 0.15

    # Clamp
    return max(0.0, min(1.0, score))

def label(score: float) -> str:
    if score >= 0.70:
        return "✅ KEYBOARD SMASH"
    if score >= 0.45:
        return "🤔 PROBABLY SMASH"
    return "❌ NOT SMASH"

def main():
    print("🎹 Keyboard Smash Detector (type 'q' to quit)")
    while True:
        text = input("\nEnter text: ").strip()
        if text.lower() in {"q", "quit", "exit"}:
            print("bye 👋")
            break

        sc = smash_score(text)
        print(f"{label(sc)}  | score={sc:.2f}")

if __name__ == "__main__":
    main()
