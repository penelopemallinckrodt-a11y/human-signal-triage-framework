import time
import math
from collections import Counter
from enum import Enum
import numpy as np
from typing import Dict, List, Any

class StabilizationAction(Enum):
    SIGNAL_PRISTINE_CONTINUE = 1  # System healthy. Pass payload through to user.
    TRIGGER_MANIFOLD_RESET = 2    # High drift detected. Clear conversational history to break loop.
    ENGAGE_LIBRARIAN_INTERVENER = 3 # Flat entropy detected. Strip adaptive persona; enforce formal tone.

class OutboundSignalStabilizationEngine:
    def __init__(self, semantic_drift_threshold: float = 0.75, entropy_floor: float = 0.35):
        """
        SIGNAL Framework Step 6 Deployment Engine
        Monitors output semantic drift and linguistic entropy externally using text payloads.
        
        NOTE: Threshold values (0.75, 0.35) are baseline defaults and require empirical 
        calibration against your specific embedding model and conversational use case.
        """
        self.drift_threshold = semantic_drift_threshold
        self.entropy_floor = entropy_floor
        self.session_registry: Dict[str, List[Dict[str, Any]]] = {}

    @staticmethod
    def calculate_shannon_entropy(text: str) -> float:
        """
        Computes character-level Shannon entropy as a proxy for linguistic complexity.
        Returns a value generally scaled between 0 (highly repetitive/flat) and 5+.
        """
        if not text:
            return 0.0
        frequencies = Counter(text)
        total_chars = len(text)
        entropy = -sum((count / total_chars) * math.log2(count / total_chars) for count in frequencies.values())
        # Normalized or scaled roughly for comparison against baseline floor configurations
        return round(entropy / 10.0, 4) 

    def calculate_output_semantic_drift(self, window_embeddings: List[np.ndarray]) -> float:
        """
        Calculates the moving variance across a sequence of text segment embeddings
        to track rapid context degradation or looping behavior.
        """
        if len(window_embeddings) < 2:
            return 0.0
        matrix = np.array(window_embeddings)
        variance = np.var(matrix, axis=0)
        return float(np.mean(variance))

    def evaluate_payload_integrity(self, session_id: str, payload_text: str, turn_text_embedding: np.ndarray) -> StabilizationAction:
        """
        Evaluates interaction metrics at the API Gateway layer using externally 
        computed embeddings (e.g., via sentence-transformers or text-embedding-ada-002).
        """
        if session_id not in self.session_registry:
            self.session_registry[session_id] = []
            
        text_entropy = self.calculate_shannon_entropy(payload_text)
        session = self.session_registry[session_id]
        
        session.append({
            "embedding": turn_text_embedding, 
            "entropy": text_entropy, 
            "timestamp": time.time()
        })
        
        # Extract the sliding historical context window (last 5 turns)
        history_window = [turn["embedding"] for turn in session[-5:]]
        drift_metric = self.calculate_output_semantic_drift(history_window)
        
        # Rule 1: Halt execution if the output text crosses the semantic drift threshold
        if drift_metric > self.drift_threshold:
            return StabilizationAction.TRIGGER_MANIFOLD_RESET
            
        # Rule 2: Intervene if text drops below the entropy floor (flat, repetitive waffling loops)
        if text_entropy < self.entropy_floor and len(session) > 3:
            return StabilizationAction.ENGAGE_LIBRARIAN_INTERVENER
            
        return StabilizationAction.SIGNAL_PRISTINE_CONTINUE

# ==========================================
# SIMULATED APPLICATION INTEGRATION EXAMPLE
# ==========================================
# engine = OutboundSignalStabilizationEngine()
#
# # 1. Extract text from your application gateway pipeline
# sample_text = "We need to optimize our holistic paradigm frameworks synergy."
# 
# # 2. Generate embedding locally or via standard external API
# mock_embedding = np.random.rand(1536) 
#
# # 3. Evaluate the system health trajectory
# action = engine.evaluate_payload_integrity("session_xyz_123", sample_text, mock_embedding)
#
# if action == StabilizationAction.TRIGGER_MANIFOLD_RESET:
#     # Application team logic: Flush system prompt memory context
#     pass
