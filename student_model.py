from dataclasses import dataclass, field


@dataclass
class StudentModel:

    events: list = field(default_factory=list)

    def record(self, task, text, reply, results):

        task_id = task.get("id") if task else None

        statuses = []
        evidence = []

        for result in results:

            if result.get("task_id") != task_id:
                continue

            d6 = result.get("codes", {}).get("D6", {})
            status = d6.get("status")

            if status in (
                "present", "absent", "uncertain"
            ):
                statuses.append(status)
                evidence.append(d6.get("evidence", ""))

        if not statuses:
            status = "not_coded"

        elif len(set(statuses)) > 1:
            status = "uncertain"

        else:
            status = statuses[0]

        event = {
            "turn": len(self.events) + 1,
            "task_id": task_id,
            "student": text,
            "feedback": reply,
            "D6": status,
            "evidence": evidence,
            "human_review_required": True
        }

        self.events.append(event)

        return event

    def summary(self):

        tasks = {}

        for event in self.events:

            task_id = event["task_id"]

            if not task_id:
                continue

            if task_id not in tasks:
                tasks[task_id] = {
                    "present": 0,
                    "absent": 0,
                    "uncertain": 0,
                    "not_coded": 0,
                    "latest_assessed": None,
                    "improvement_observed": False
                }

            record = tasks[task_id]
            status = event["D6"]

            record[status] += 1

            if status == "absent" and record["present"] > 0:
                record["improvement_observed"] = True

            if status != "not_coded":
                record["latest_assessed"] = status

        return {
            "tasks": tasks,
            "total_turns": len(self.events),
            "mastery_confirmed": False
        }
