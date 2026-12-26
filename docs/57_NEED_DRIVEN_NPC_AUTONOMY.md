# Need-Driven Autonomous NPC Activities / Attività autonome guidate dai bisogni

## Scope
Idle NPCs can now select a small set of personal activities based on their current need levels and available context. The first planner is deterministic and priority-based.

## Supported actions
- Eat: when hunger is high and the person owns a product with hunger relief.
- Drink: when thirst is high and the person owns a product with thirst relief.
- Shower: when hygiene is high and the person is at home.
- Sleep: when energy deficit is high and the person is at home.
- Rest: when energy deficit is elevated and the person is at home.
- Socialize: when social deficit is high and a household member is co-located.

Activities take simulated minutes. Consumables are removed and their need effects applied at completion; non-consumable activities apply their authored need relief on completion. The planner does not interrupt an active journey or active work task.

## Home location
Route nodes can reference a Building. The planner uses that link to determine whether an NPC is physically at their assigned home. The demo district residence nodes are linked to their residential buildings.

## Persistence
The current activity, remaining duration, product target and social target are stored on Person. Schema v18 adds this activity state and route-node building references; schema v17 snapshots migrate to v18.

## Limits
This is not a full autonomous AI. It has no long-horizon planning, competing goals, personality-based preferences, utility scoring, meal preparation, cooking, shopping decisions, toilet use, childcare, work seeking, spontaneous travel, group activities beyond co-located household socializing, interruption/replanning policies or schedule conflict resolution. Thresholds and activity durations are prototype tuning values.

## Acceptance criteria
- High hunger/thirst starts eating/drinking only when a suitable item is owned.
- Need relief and inventory consumption occur on activity completion.
- Shower/sleep/rest require the person to be at home.
- Household socializing requires a distinct member of the same household at the same non-null location. The public activity-start operation enforces this rule even when called outside the autonomous planner; missing, self, non-household and remote targets are rejected.
- Active work and travel are not interrupted.
- Current activities survive save/load and resume remaining duration.
- The demo district demonstrates an NPC starting sleep at home.
