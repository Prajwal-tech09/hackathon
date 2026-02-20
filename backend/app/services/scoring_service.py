"""
Scoring Service for calculating final scores
Implements scoring rules for CI/CD healing pipeline
"""
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class ScoringService:
    """
    Service for calculating final scores based on execution metrics.
    
    Scoring Rules:
    - Base score: 100
    - +10 if execution < 5 minutes
    - -2 per commit above 20
    """
    
    BASE_SCORE = 100
    SPEED_BONUS = 10
    SPEED_THRESHOLD_SECONDS = 300  # 5 minutes
    COMMIT_THRESHOLD = 20
    COMMIT_PENALTY_PER_COMMIT = 2
    
    @staticmethod
    def calculate_score(
        ci_status: str,
        iterations: int,
        execution_time_seconds: float,
        total_commits: int
    ) -> Dict[str, int]:
        """
        Calculate final score based on performance metrics.
        
        Args:
            ci_status: CI/CD status ("success" or "failed")
            iterations: Number of iterations executed
            execution_time_seconds: Total execution time in seconds
            total_commits: Total number of commits made
            
        Returns:
            Dictionary with:
                - base: Base score (100)
                - speed_bonus: Bonus for fast execution (0 or 10)
                - efficiency_penalty: Penalty for excessive commits (0 or positive)
                - final_score: Final calculated score (integer)
        
        Scoring Rules:
            1. Base score = 100
            2. +10 if execution < 5 minutes (300 seconds)
            3. -2 per commit above 20
        
        Examples:
            >>> calculate_score("success", 1, 240, 15)
            {'base': 100, 'speed_bonus': 10, 'efficiency_penalty': 0, 'final_score': 110}
            
            >>> calculate_score("success", 3, 400, 25)
            {'base': 100, 'speed_bonus': 0, 'efficiency_penalty': 10, 'final_score': 90}
        """
        # Base score
        base = ScoringService.BASE_SCORE
        
        # Speed bonus: +10 if execution < 5 minutes
        speed_bonus = 0
        if execution_time_seconds < ScoringService.SPEED_THRESHOLD_SECONDS:
            speed_bonus = ScoringService.SPEED_BONUS
        
        # Efficiency penalty: -2 per commit above 20
        efficiency_penalty = 0
        if total_commits > ScoringService.COMMIT_THRESHOLD:
            commits_over_threshold = total_commits - ScoringService.COMMIT_THRESHOLD
            efficiency_penalty = commits_over_threshold * ScoringService.COMMIT_PENALTY_PER_COMMIT
        
        # Calculate final score
        final_score = base + speed_bonus - efficiency_penalty
        
        # Ensure score is non-negative
        final_score = max(0, final_score)
        
        logger.info(
            f"Score calculated: {final_score} "
            f"(base={base}, speed_bonus={speed_bonus}, "
            f"efficiency_penalty={efficiency_penalty}, "
            f"execution_time={execution_time_seconds:.1f}s, "
            f"commits={total_commits})"
        )
        
        return {
            'base': base,
            'speed_bonus': speed_bonus,
            'efficiency_penalty': efficiency_penalty,
            'final_score': final_score
        }
