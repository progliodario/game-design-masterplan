import unittest
from lifesim.scenarios import build_demo_world
from lifesim import World

class DistrictScenarioTests(unittest.TestCase):
    def test_demo_district_has_coherent_population(self):
        world=build_demo_world()
        self.assertEqual(len(world.people),3)
        self.assertEqual(len(world.buildings),4)
        self.assertEqual(len(world.jobs),2)
        world._validate_references()
    def test_demo_day_updates_schedules_and_work_income(self):
        world=build_demo_world()
        before=world.people["resident-ada"].money_cents
        world.advance(60)
        self.assertTrue(any(e.kind=="npc.schedule_action" for e in world.events))
        world.complete_work_shift("resident-ada",6)
        self.assertEqual(world.people["resident-ada"].money_cents,before+7500)
    def test_resident_can_travel_through_district_network(self):
        world=build_demo_world()
        route=world.travel("resident-ada","node-market","walk")
        self.assertEqual(route["minutes"],6)
        self.assertEqual(world.people["resident-ada"].location_id,"node-market")
    def test_relationships_are_asymmetric(self):
        world=build_demo_world()
        self.assertEqual(world.relationships[("resident-ada","resident-luca","trust")],62)
        self.assertEqual(world.relationships[("resident-luca","resident-ada","trust")],48)
    def test_scenario_survives_snapshot_restore(self):
        world=build_demo_world()
        world.advance(95)
        world.complete_work_shift("resident-luca",3)
        restored=World.from_json(world.to_json())
        self.assertEqual(restored.snapshot(),world.snapshot())

    def test_demo_weather_forecast_changes_region_during_the_day(self):
        world=build_demo_world()
        self.assertEqual(world.weather["default"].condition,"clear")
        world.advance(6*60)
        self.assertEqual(world.clock.strftime("%H:%M"),"13:00")
        self.assertEqual(world.weather["default"].condition,"rain")
        self.assertEqual(world.weather_forecasts,[])

if __name__=="__main__": unittest.main()
