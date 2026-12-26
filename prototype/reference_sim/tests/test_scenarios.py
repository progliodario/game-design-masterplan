import unittest
from datetime import datetime, timezone
from lifesim.scenarios import build_demo_world
from lifesim import World

class DistrictScenarioTests(unittest.TestCase):
    def test_demo_district_has_coherent_population(self):
        world=build_demo_world()
        self.assertEqual(len(world.people),3)
        self.assertEqual(len(world.buildings),4)
        self.assertEqual(len(world.jobs),2)
        self.assertEqual(len(world.businesses),4)
        self.assertEqual(len(world.products),4)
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

    def test_demo_market_sale_changes_money_and_inventory(self):
        world=build_demo_world()
        before=world.people["resident-marta"].money_cents
        tx=world.sell_product("business-market","resident-marta","product-groceries",3)
        self.assertEqual(tx.amount_cents,900)
        self.assertEqual(world.people["resident-marta"].money_cents,before-900)
        self.assertEqual(world.businesses["business-market"].inventory["product-groceries"],77)
        self.assertEqual(world.people["resident-marta"].inventory["product-groceries"],3)
        hunger_before=world.people["resident-marta"].needs["hunger"]
        world.consume_product("resident-marta","product-groceries",2)
        self.assertEqual(world.people["resident-marta"].inventory["product-groceries"],1)
        self.assertEqual(world.people["resident-marta"].needs["hunger"],max(0,hunger_before-40))
        water_sale=world.sell_product("business-market","resident-marta","product-water",2)
        self.assertEqual(water_sale.amount_cents,300)
        thirst_before=world.people["resident-marta"].needs["thirst"]
        world.consume_product("resident-marta","product-water")
        self.assertEqual(world.people["resident-marta"].inventory["product-water"],1)
        self.assertEqual(world.people["resident-marta"].needs["thirst"],max(0,thirst_before-30))
        apple_sale=world.sell_product("business-market","resident-marta","product-apple",2)
        self.assertEqual(apple_sale.amount_cents,360)
        self.assertEqual(world.businesses["business-market"].inventory["product-apple"],43)
        self.assertEqual(world.people["resident-marta"].inventory["product-apple"],2)
        hunger_before_apple=world.people["resident-marta"].needs["hunger"]
        world.consume_product("resident-marta","product-apple")
        self.assertEqual(world.people["resident-marta"].inventory["product-apple"],1)
        self.assertEqual(world.people["resident-marta"].needs["hunger"],max(0,hunger_before_apple-12))

    def test_demo_businesses_pay_operating_costs_at_midnight(self):
        world=build_demo_world()
        market_before=world.businesses["business-market"].cash_cents
        world.advance(17*60)
        self.assertEqual(world.businesses["business-market"].cash_cents,market_before-2500)

    def test_demo_refrigerator_increases_metered_electricity_usage(self):
        world=build_demo_world()
        before=world.utility_accounts["meter-marta-electricity"].usage_milliunits
        world.advance(60)
        self.assertEqual(world.utility_accounts["meter-marta-electricity"].usage_milliunits,before+1200)

    def test_demo_marta_pays_monthly_electricity_bill(self):
        world=build_demo_world()
        provider_before=world.businesses["business-utilities"].cash_cents
        world.clock=datetime(2026,5,31,23,59,tzinfo=timezone.utc)
        world.advance(1)
        self.assertEqual(world.businesses["business-utilities"].cash_cents,provider_before+240)
        self.assertEqual(world.utility_accounts["meter-marta-electricity"].arrears_cents,0)
        self.assertEqual(world.households["household-marta"].shared_money_cents,49760)

    def test_demo_ada_can_drive_to_market_and_use_fuel(self):
        world=build_demo_world()
        result=world.drive_vehicle("resident-ada","vehicle-ada","node-market")
        self.assertEqual(world.people["resident-ada"].location_id,"node-market")
        self.assertEqual(world.vehicles["vehicle-ada"].location_id,"node-market")
        self.assertEqual(result["fuel_used_ml"],32)

    def test_demo_residents_can_build_familiarity_through_conversation(self):
        world=build_demo_world()
        result=world.social_interaction("resident-ada","resident-luca","small_talk")
        self.assertTrue(result["accepted"])
        self.assertGreater(world.relationship_value("resident-ada","resident-luca","familiarity"),0)
        self.assertGreater(world.relationship_value("resident-luca","resident-ada","familiarity"),0)

    def test_demo_npc_autonomy_starts_sleep_at_home(self):
        world=build_demo_world()
        world.people["resident-ada"].needs["energy"]=80
        world.advance(15)
        self.assertEqual(world.people["resident-ada"].current_activity["activity_id"],"sleep")

    def test_demo_households_support_single_and_shared_living_arrangements(self):
        world=build_demo_world()
        self.assertEqual(world.households["household-ada-luca"].member_ids,["resident-ada","resident-luca"])
        self.assertEqual(world.households["household-marta"].member_ids,["resident-marta"])
        self.assertEqual(world.people["resident-marta"].household_id,"household-marta")

    def test_demo_marta_has_a_monthly_rental_lease(self):
        world=build_demo_world()
        leases=list(world.leases.values())
        self.assertEqual(len(leases),1)
        self.assertEqual(leases[0].tenant_id,"resident-marta")
        self.assertEqual(leases[0].monthly_rent_cents,30000)
        self.assertEqual(leases[0].deposit_cents,50000)
        self.assertEqual(world.people["resident-marta"].home_id,"building-residence-b")

    def test_demo_resident_can_store_and_retrieve_groceries_at_home(self):
        world=build_demo_world()
        world.sell_product("business-market","resident-marta","product-groceries",2)
        world.store_product("resident-marta","container-marta-pantry","product-groceries")
        self.assertEqual(world.people["resident-marta"].inventory["product-groceries"],1)
        self.assertEqual(world.containers["container-marta-pantry"].inventory["product-groceries"],1)
        world.take_product("resident-marta","container-marta-pantry","product-groceries")
        self.assertEqual(world.people["resident-marta"].inventory["product-groceries"],2)

    def test_demo_residents_can_share_purchased_goods(self):
        world=build_demo_world()
        world.sell_product("business-market","resident-marta","product-groceries",2)
        world.transfer_product("resident-marta","resident-luca","product-groceries")
        self.assertEqual(world.people["resident-marta"].inventory["product-groceries"],1)
        self.assertEqual(world.people["resident-luca"].inventory["product-groceries"],1)
        self.assertEqual(world.inventory_weight_grams("resident-luca"),500)

    def test_demo_workshop_service_booking_and_delivery(self):
        world=build_demo_world()
        world.advance(60)
        customer_before=world.people["resident-marta"].money_cents
        order=world.book_service("business-workshop","resident-marta","service-bike-repair")
        world.assign_service_order(order.order_id,"resident-luca")
        world.advance_service_order(order.order_id,60)
        self.assertEqual(order.status,"completed")
        self.assertEqual(world.people["resident-marta"].money_cents,customer_before-4500)
        self.assertEqual(world.businesses["business-workshop"].inventory["product-repair-kit"],19)
        self.assertEqual(world.businesses["business-workshop"].cash_cents,754500)

    def test_demo_weather_forecast_changes_region_during_the_day(self):
        world=build_demo_world()
        self.assertEqual(world.weather["default"].condition,"clear")
        world.advance(6*60)
        self.assertEqual(world.clock.strftime("%H:%M"),"13:00")
        self.assertEqual(world.weather["default"].condition,"rain")
        self.assertEqual(world.weather_forecasts,[])

    def test_demo_vehicle_route_has_rush_hour_traffic(self):
        world=build_demo_world()
        world.clock=world.clock.replace(hour=8)
        route=world.find_route("node-residence-a","node-market","car")
        self.assertEqual(route["minutes"],9)
    def test_demo_traffic_profile_does_not_slow_walking(self):
        world=build_demo_world()
        world.clock=world.clock.replace(hour=8)
        route=world.find_route("node-residence-a","node-market","walk")
        self.assertEqual(route["minutes"],6)

    def test_demo_public_bus_carries_marta_to_market_and_collects_fare(self):
        world=build_demo_world()
        world.clock=world.clock.replace(hour=7,minute=2)
        before=world.people["resident-marta"].money_cents
        transit_before=world.businesses["business-transit"].cash_cents
        result=world.travel_public_transport("resident-marta","node-market")
        self.assertEqual(result["wait_minutes"],13)
        self.assertEqual(result["ride_minutes"],5)
        self.assertEqual(world.people["resident-marta"].location_id,"node-market")
        self.assertEqual(world.people["resident-marta"].money_cents,before-150)
        self.assertEqual(world.businesses["business-transit"].cash_cents,transit_before+150)
    def test_demo_public_bus_connects_market_to_workshop(self):
        world=build_demo_world()
        world.people["resident-marta"].location_id="node-market"
        result=world.travel_public_transport("resident-marta","node-workshop")
        self.assertEqual(result["ride_minutes"],7)
        self.assertEqual(world.people["resident-marta"].location_id,"node-workshop")

if __name__=="__main__": unittest.main()
