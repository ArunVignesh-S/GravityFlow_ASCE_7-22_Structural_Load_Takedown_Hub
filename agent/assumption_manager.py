"""
Assumption Manager Module
=========================
Tracks and documents assumptions made during calculations.

Functions:
    - add_assumption: Record an assumption
    - get_assumptions: Retrieve all assumptions
    - generate_assumption_report: Create summary report
"""

from dataclasses import dataclass, field
from typing import List, Dict
from datetime import datetime


@dataclass
class Assumption:
    """
    A single assumption made during calculation.
    
    Attributes:
        category: Type of assumption (geometry, loads, code, etc.)
        description: What was assumed
        reason: Why this assumption was made
        impact: Potential impact on results
        timestamp: When assumption was logged
    """
    category: str
    description: str
    reason: str
    impact: str = "Low"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class AssumptionManager:
    """
    Manages assumptions throughout the calculation process.
    """
    
    def __init__(self):
        self.assumptions: List[Assumption] = []
        self._default_assumptions()
    
    def _default_assumptions(self):
        """Add standard assumptions for gravity takedown."""
        self.add_assumption(
            category="Code",
            description="ASCE 7-2022 used for live load reduction",
            reason="User specification",
            impact="Low"
        )
        self.add_assumption(
            category="Load Path",
            description="Flat slab system assumed (direct to columns)",
            reason="Default floor system",
            impact="Medium - affects tributary areas"
        )
        self.add_assumption(
            category="Geometry",
            description="Columns assumed at all grid intersections",
            reason="Standard rectangular grid",
            impact="Low"
        )
    
    def add_assumption(
        self,
        category: str,
        description: str,
        reason: str,
        impact: str = "Low"
    ) -> None:
        """
        Record a new assumption.
        
        Args:
            category: Type of assumption
            description: What was assumed
            reason: Why
            impact: Potential impact on results
        """
        self.assumptions.append(Assumption(
            category=category,
            description=description,
            reason=reason,
            impact=impact
        ))
    
    def get_assumptions(self, category: str = None) -> List[Assumption]:
        """
        Get assumptions, optionally filtered by category.
        
        Args:
            category: Optional category filter
            
        Returns:
            List of matching assumptions
        """
        if category:
            return [a for a in self.assumptions if a.category == category]
        return self.assumptions
    
    def generate_report(self) -> str:
        """
        Generate formatted assumption report.
        
        Returns:
            Markdown-formatted report
        """
        lines = ["# Assumptions Report", ""]
        
        # Group by category
        categories: Dict[str, List[Assumption]] = {}
        for a in self.assumptions:
            if a.category not in categories:
                categories[a.category] = []
            categories[a.category].append(a)
        
        for category, assumptions in categories.items():
            lines.append(f"## {category}")
            for a in assumptions:
                lines.append(f"- **{a.description}**")
                lines.append(f"  - Reason: {a.reason}")
                lines.append(f"  - Impact: {a.impact}")
            lines.append("")
        
        return "\n".join(lines)


# Global instance for convenience
assumption_manager = AssumptionManager()
