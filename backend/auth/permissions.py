from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.team_member import TeamMember

def require_team_role(
    db: Session,
    user_id: str,
    team_id: str,
    allowed_roles: list[str],
):
    membership = (
        db.query(TeamMember)
        .filter_by(user_id=user_id, team_id=team_id)
        .first()
    )

    if not membership or membership.role not in allowed_roles:
        raise HTTPException(status_code=403, detail="Forbidden")
