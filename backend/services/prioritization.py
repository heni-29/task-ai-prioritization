from datetime import datetime
from sqlalchemy.orm import Session, aliased
from sqlalchemy import func

from models.task import Task, TaskDependency


def calculate_priority_scores(team_id, db: Session):
    now = datetime.utcnow()

    DepTask = aliased(Task)

    # Find blocked tasks
    blocked_task_ids = {
        row[0]
        for row in (
            db.query(TaskDependency.task_id)
            .join(DepTask, TaskDependency.depends_on == DepTask.id)
            .filter(DepTask.status != "done")
            .all()
        )
    }

    # Workload per user
    workload = {
        user_id: count
        for user_id, count in (
            db.query(Task.assigned_to, func.count(Task.id))
            .filter(Task.status != "done")
            .group_by(Task.assigned_to)
            .all()
        )
        if user_id is not None
    }

    tasks = (
        db.query(Task)
        .filter(Task.team_id == team_id)
        .filter(Task.status != "done")
        .all()
    )

    scores = []

    for task in tasks:
        score = 0
        reasoning = {}

        # Deadline urgency
        if task.deadline:
            hours_left = (task.deadline - now).total_seconds() / 3600
            if hours_left < 24:
                score += 50
                reasoning["deadline"] = "due < 24h"
            elif hours_left < 72:
                score += 30
                reasoning["deadline"] = "due < 3 days"
            elif hours_left < 168:
                score += 10
                reasoning["deadline"] = "due < 7 days"

        # Blocked?
        if task.id not in blocked_task_ids:
            score += 20
            reasoning["blocked"] = "no"
        else:
            reasoning["blocked"] = "yes"

        # Workload penalty
        penalty = workload.get(task.assigned_to, 0) * 5
        score -= penalty
        reasoning["workload_penalty"] = penalty

        scores.append((task, score, reasoning))

    # Sort & rank
    scores.sort(key=lambda x: x[1], reverse=True)

    return scores
