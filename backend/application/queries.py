from dataclasses import asdict


def fields(entity):
    record = asdict(entity)
    del record["id"]
    return record


def snapshot(world):
    return {
        "players": {
            key: {
                "name": p.name,
                "energy": p.energy,
                "ore": p.ore,
                "gold": p.gold,
                "role": p.role.value,
                "inventory": list(p.inventory),
                "equipped": p.equipped.id if p.equipped else None,
                "abilities": {k: a.remaining for k, a in p.abilities.items()},
            }
            for key, p in world.players.items()
        },
        "items": {k: fields(i) for k, i in world.items.items()},
        "quests": {k: fields(q) for k, q in world.quests.items()},
        "progress": {
            key: {k: asdict(progress) for k, progress in p.progress.items()}
            for key, p in world.players.items()
        },
        "builds": {
            k: {
                "player": b.player,
                "energy": b.energy,
                "equipment": fields(b.equipment) if b.equipment else None,
            }
            for k, b in world.builds.items()
        },
        "parties": {
            k: {
                "members": [p.id for p in party.members],
                "quest": party.quest.id,
                "steps": party.steps,
                "closed": party.closed,
            }
            for k, party in world.parties.items()
        },
        "reports": {
            k: {
                "party": k,
                "steps": p.steps,
                "members": {m.id: fields(m) for m in p.report.members},
            }
            for k, p in world.parties.items()
            if p.report
        },
        "log": [row.copy() for row in world.log],
    }


def report(world, party):
    team = world.parties.get(party)
    if team is None or team.report is None:
        return None
    lines = [f"Отряд {party}", f"Этапов пройдено: {team.report.steps}"]
    lines.extend(f"{m.name} — энергия {m.energy}" for m in team.report.members)
    return "\n".join(lines).encode("utf-8")
