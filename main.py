from fastapi import FastAPI, HTTPException
from typing import Dict, List, Optional
from pydantic import BaseModel

app = FastAPI(
    title="Discipline Report API",
    description="API to analyze bowling discipline, track illegal deliveries (wides & no-balls), and compute discipline metrics.",
    version="1.0.0"
)

# Response model defining expected fields
class DisciplineReportResponse(BaseModel):
    match_id: str
    team: str
    wides: int
    no_balls: int
    illegal_deliveries: int
    discipline_score: float
    worst_offender: Optional[str] = None
    notes: str

# Mock delivery-level data for demonstration
MOCK_MATCH_DATA = {
    "match_201": {
        "India": [
            {"bowler": "Jasprit Bumrah", "extra_type": "wide"},
            {"bowler": "Mohammed Siraj", "extra_type": "no_ball"},
            {"bowler": "Mohammed Siraj", "extra_type": "wide"},
            {"bowler": "Mohammed Siraj", "extra_type": "wide"},
            {"bowler": "Shardul Thakur", "extra_type": "wide"}
        ],
        # Example of a clean/disciplined innings
        "Australia": []
    }
}

def calculate_discipline_score(wides: int, no_balls: int) -> float:
    """
    Discipline Score Rule:
    Starts at a baseline of 100.0 points.
    Deducts 2.0 points for every wide delivery.
    Deducts 3.0 points for every no-ball delivery.
    Score is capped at a minimum of 0.0.
    """
    deductions = (wides * 2.0) + (no_balls * 3.0)
    score = max(0.0, 100.0 - deductions)
    return round(score, 2)

@app.get("/")
def root():
    return {"message": "Welcome to the Discipline Report API. Go to /docs for API documentation."}

@app.get("/api/v1/discipline/{match_id}/{team}", response_model=DisciplineReportResponse)
def get_discipline_report(match_id: str, team: str):
    """
    Analyzes bowling discipline for a given match and team.
    Calculates total illegal deliveries, identifies the worst offender,
    and returns a normalized discipline score.
    """
    if match_id not in MOCK_MATCH_DATA:
        raise HTTPException(status_code=404, detail="Match ID not found.")
    
    match_teams = MOCK_MATCH_DATA[match_id]
    
    if team not in match_teams:
        raise HTTPException(status_code=404, detail="Team not found for this match.")
    
    extras = match_teams[team]
    
    wides = sum(1 for e in extras if e["extra_type"] == "wide")
    no_balls = sum(1 for e in extras if e["extra_type"] == "no_ball")
    illegal_deliveries = wides + no_balls
    
    # Identify worst offender
    bowler_counts: Dict[str, int] = {}
    for entry in extras:
        bowler = entry["bowler"]
        bowler_counts[bowler] = bowler_counts.get(bowler, 0) + 1
        
    worst_offender = max(bowler_counts, key=bowler_counts.get) if bowler_counts else None
    
    # Calculate score based on documented rules
    discipline_score = calculate_discipline_score(wides, no_balls)
    
    notes = "Innings analyzed successfully."
    if illegal_deliveries == 0:
        notes = "Perfect bowling discipline! Zero illegal deliveries recorded."

    return {
        "match_id": match_id,
        "team": team,
        "wides": wides,
        "no_balls": no_balls,
        "illegal_deliveries": illegal_deliveries,
        "discipline_score": discipline_score,
        "worst_offender": worst_offender,
        "notes": notes
    }