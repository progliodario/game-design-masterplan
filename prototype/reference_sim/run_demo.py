"""Run the deterministic sample district for a short in-game morning."""
from lifesim.scenarios import build_demo_world
world=build_demo_world()
world.advance(120)
world.complete_work_shift("resident-ada",4)
print(f"World time: {world.clock.isoformat()}")
print(f"People: {len(world.people)} | Buildings: {len(world.buildings)} | Jobs: {len(world.jobs)}")
print(f"Events: {len(world.events)} | Transactions: {len(world.transactions)}")
for pid,p in sorted(world.people.items()):
    if pid.startswith("resident-"):
        print(f"{p.name}: balance={p.money_cents} cents, needs={p.needs}")
