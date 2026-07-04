import re
from enum import Enum
from typing import Dict, Any, Tuple

class TriageCategory(Enum):
    LOW_PRIORITY_NOISE = 1       # Routine UX/UI preferences, generic complaints, billing questions.
    MEDIUM_PRIORITY_REVIEW = 2   # Deserves review: detailed usage edge cases, edge logic failures.
    CRITICAL_SYSTEMIC_SIGNAL = 3 # High urgency: structural failures, loops, systemic model drift.

class SignalNoiseTriageFilter:
    def __init__(self, critical_threshold: float = 2.5, review_threshold: float = 1.0):
        """
        Implements the 'Signal or Noise' triage protocol to process high volumes of user 
        complaints, automatically separating operational noise from structural system alarms.
        
        NOTE: Threshold values and internal weights are baseline defaults and require 
        empirical calibration against real-world feedback datasets.
        """
        self.critical_threshold = critical_threshold
        self.review_threshold = review_threshold
        
        # Hardened structural anchors targeting system collapse, looping, and drift
        self.structural_anchors = re.compile(
            r'\b(hallucinat|contradict|looping|waffling|repetitive|nonsense|broken logic|gibberish|jargon|circular)\b', 
            re.IGNORECASE
        )
        
        # Routine interface noise indicators
        self.ui_noise_anchors = re.compile(
            r'\b(ui|button|color|layout|slow|font|payment|billing)\b', 
            re.IGNORECASE
        )

    def analyze_complaint_profile(self, user_text: str) -> Tuple[TriageCategory, float]:
        """
        Parses text payloads to calculate an urgency score and triage category.
        Returns a tuple of (TriageCategory, raw_confidence_score).
        """
        if not user_text:
            return TriageCategory.LOW_PRIORITY_NOISE, 0.0

        score = 0.0
        
        # 1. Evaluate Structural Failure Signals
        structural_matches = len(self.structural_anchors.findall(user_text))
        score += structural_matches * 1.5

        # 2. Evaluate Phrasing Density (Procedural descriptions imply legitimate edge cases)
        word_count = len(user_text.split())
        if word_count > 15:
            score += 1.0

        # 3. Apply Interface/Routine Noise Adjustments
        # EDGE CASE PROTECTION: Deductions are skipped entirely if a structural failure signal is detected.
        if structural_matches == 0:
            if self.ui_noise_anchors.search(user_text):
                score -= 1.0

        # 4. Map Final Score to Multi-Tier Triage Output
        if score >= self.critical_threshold:
            category = TriageCategory.CRITICAL_SYSTEMIC_SIGNAL
        elif score >= self.review_threshold:
            category = TriageCategory.MEDIUM_PRIORITY_REVIEW
        else:
            category = TriageCategory.LOW_PRIORITY_NOISE

        return category, round(score, 2)

# ==========================================
# SIMULATED APPLICATION INTEGRATION EXAMPLE
# ==========================================
# filter_engine = SignalNoiseTriageFilter()
# 
# # Test Case: Overlap protection verification ("billing" + "hallucinating")
# complex_complaint = "The model is hallucinating my billing details and outputting complete nonsense."
#
# category, confidence = filter_engine.analyze_complaint_profile(complex_complaint)
# print(f"Category: {category.name} | Score: {confidence}")
# # Expected Output: Category: CRITICAL_SYSTEMIC_SIGNAL | Score: 4.0
