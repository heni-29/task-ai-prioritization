from models.ai import AIPrioritization, AITaskScore
from services.prioritization import calculate_priority_scores


def run_prioritization(team_id, db):
    prioritization = AIPrioritization(
        team_id=team_id,
        model_version="v1.0"
    )
    db.add(prioritization)
    db.flush()

    scores = calculate_priority_scores(team_id, db)

    for rank, (task, score, reasoning) in enumerate(scores, start=1):
        db.add(
            AITaskScore(
                prioritization_id=prioritization.id,
                task_id=task.id,
                score=score,
                rank=rank,
            )
        )

        task.priority_score = score

    db.commit()

    return prioritization.id
