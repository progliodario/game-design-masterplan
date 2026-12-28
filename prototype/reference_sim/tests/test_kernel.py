import importlib.util
import socket
import tempfile
import threading
from pathlib import Path
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from lifesim import World, Person, Building, Job, Interactable, RouteNode, RouteEdge, WeatherState, WeatherForecast, Product, Business, Service, ServiceOrder, RestockOrder, StorageContainer, Lease, UtilityAccount, Appliance, Household, FamilyLink, ConsentRequest, UtilityAccount, Interactable, StorageContainer, LegalIncident, Vehicle, TransitLine, TransitPass, SimulationBridge, WorkplaceAttendancePolarity, WorkplaceAttendanceEvidenceRelation, WorkplaceAttendanceEvidenceLink, WorkplaceAttendanceClaim, WorkplaceAttendanceAssertion, create_workplace_attendance_claim, create_workplace_attendance_assertion, EvidenceAcquisitionMode, ProvenanceStatus, InformationPathStatus, EvidenceAcquisitionMetadata, read_evidence_acquisition_metadata, EvidenceDependencyRelation, EvidenceDependencyAssessment, classify_claim_evidence_dependency

class KernelTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.world.add_person(Person("npc-1","Ada",money_cents=2500,schedule=[{"time":"08:30","activity":"commute"}]))
        self.world.add_person(Person("npc-2","Luca",money_cents=1000))
    def test_person_schedule_requires_a_list_of_objects(self):
        with self.assertRaisesRegex(ValueError,"schedule must be a list"):
            Person("bad-schedule-list","Invalid",schedule="08:00")
        with self.assertRaisesRegex(ValueError,"entry 0 must be an object"):
            Person("bad-schedule-item","Invalid",schedule=["08:00"])

    def test_person_schedule_requires_strict_zero_padded_hhmm(self):
        for invalid in ("25:00","8:00","08:60",None):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    Person("bad-clock","Invalid",schedule=[{"time":invalid}])

    def test_person_schedule_requires_time_or_arrival_time(self):
        with self.assertRaisesRegex(ValueError,"requires time or arrival_time"):
            Person("missing-schedule-clock","Invalid",schedule=[{"activity":"work"}])

    def test_person_arrival_schedule_requires_destination(self):
        with self.assertRaisesRegex(ValueError,"requires a destination_id"):
            Person("missing-arrival-destination","Invalid",schedule=[{"arrival_time":"09:00","activity":"work"}])

    def test_person_transit_schedule_requires_destination(self):
        with self.assertRaisesRegex(ValueError,"transit travel requires a destination_id"):
            Person("missing-transit-destination","Invalid",schedule=[{"time":"08:00","travel_mode":"transit"}])

    def test_person_work_task_schedule_requires_an_arrival_time(self):
        with self.assertRaisesRegex(ValueError,"work_task_id requires arrival_time"):
            Person("task-without-arrival","Invalid",schedule=[{"time":"08:00","work_task_id":"task-1"}])

    def test_person_schedule_rejects_unsupported_or_malformed_travel_modes(self):
        for mode in ("teleport",[]):
            with self.subTest(mode=mode):
                with self.assertRaisesRegex(ValueError,"unsupported travel_mode"):
                    Person("bad-travel-mode","Invalid",schedule=[{"time":"08:00","travel_mode":mode}])

    def test_add_person_revalidates_schedule_mutated_after_construction(self):
        person=Person("mutated-schedule","Invalid")
        person.schedule=[None]
        with self.assertRaisesRegex(ValueError,"entry 0 must be an object"):
            self.world.add_person(person)

    def test_snapshot_restore_rejects_malformed_person_schedule(self):
        data=self.world.snapshot()
        data["people"]["npc-1"]["schedule"]=[{"time":"24:00","activity":"work"}]
        with self.assertRaisesRegex(ValueError,"must use HH:MM"):
            World.from_json(json.dumps(data))

    def test_duplicate_identity_rejected(self):
        with self.assertRaises(ValueError): self.world.add_person(Person("npc-1","Duplicate"))
    def test_clock_advances_and_cannot_reverse(self):
        self.world.advance(30)
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:30")
        self.assertEqual(len([e for e in self.world.events if e.kind=="npc.schedule_action"]),1)
        with self.assertRaises(ValueError): self.world.advance(-1)
    def test_schedule_runs_once_per_day(self):
        self.world.advance(30); self.world.advance(24*60)
        self.assertEqual(len([e for e in self.world.events if e.kind=="npc.schedule_action"]),2)

    def _scheduled_walk_commute_fixture(self):
        self.world.clock=self.world.clock.replace(hour=8,minute=14)
        self.world.add_building(Building("home","Home","residential",capacity=1))
        self.world.assign_home("npc-1","home")
        self.world.add_route_node(RouteNode("walk-home","Home","residential",building_id="home"))
        self.world.add_route_node(RouteNode("walk-work","Work","workplace"))
        self.world.add_route_edge(RouteEdge("walk-commute","walk-home","walk-work",1500,15,["walk"]))
        person=self.world.people["npc-1"]
        person.location_id="walk-home"
        person.schedule=[{"arrival_time":"08:30","destination_id":"walk-work","activity":"work","travel_mode":"walk"}]
        return person

    def test_scheduled_walk_commute_does_not_overlap_autonomous_activity(self):
        person=self._scheduled_walk_commute_fixture()
        person.needs["energy"]=90

        # At 08:15 the need planner starts sleep, exactly when the 15-minute
        # walking commute would otherwise have to depart for its 08:30 arrival.
        self.world.advance(1)

        self.assertIsNotNone(person.current_activity)
        self.assertEqual(person.current_activity["activity_id"],"sleep")
        self.assertIsNone(person.active_journey)
        missed=[event for event in self.world.events if event.kind=="npc.schedule_missed"]
        self.assertEqual(missed[-1].payload["reason"],"person_already_occupied")
        self.assertIn(f"{self.world.clock.date().isoformat()}:0",person.completed_schedule_keys)

    def test_scheduled_walk_commute_does_not_start_while_in_vehicle(self):
        person=self._scheduled_walk_commute_fixture()
        person.active_vehicle_id="car-1"

        self.world.advance(1)

        self.assertEqual(person.active_vehicle_id,"car-1")
        self.assertIsNone(person.active_journey)
        missed=[event for event in self.world.events if event.kind=="npc.schedule_missed"]
        self.assertEqual(missed[-1].payload["reason"],"person_already_occupied")

    def test_hourly_needs_increase(self):
        before=self.world.people["npc-1"].needs["hunger"]
        self.world.advance(60)
        self.assertEqual(self.world.people["npc-1"].needs["hunger"],before+2)
    def test_need_satisfaction_is_bounded(self):
        self.world.satisfy_need("npc-1","hunger",100)
        self.assertEqual(self.world.people["npc-1"].needs["hunger"],0)
        for invalid in ({"hunger":True},{"hunger":1.5},{"hunger":"10"},{"unknown_need":10},None):
            with self.subTest(needs=invalid):
                with self.assertRaises(ValueError):
                    Person("invalid-needs","Invalid",needs=invalid)
        for invalid_energy in (True,1.5,-1,101):
            with self.subTest(energy=invalid_energy):
                with self.assertRaises(ValueError):
                    Person("invalid-energy","Invalid",energy=invalid_energy)
        for invalid_value in (True,1.5,"10",-1,101,None):
            with self.subTest(need_value=invalid_value):
                with self.assertRaises(ValueError):
                    self.world.set_need("npc-1","hunger",invalid_value)
        for invalid_amount in (True,1.5,"10",-1,None):
            with self.subTest(need_amount=invalid_amount):
                with self.assertRaises(ValueError):
                    self.world.satisfy_need("npc-1","hunger",invalid_amount)
    def test_adjust_needs_is_atomic_bounded_and_projects_energy(self):
        person=self.world.people["npc-1"]
        initial_hunger=person.needs["hunger"]
        initial_energy_need=person.needs["energy"]
        self.world.adjust_needs("npc-1",{"hunger":4,"energy":-10})
        self.assertEqual(person.needs["hunger"],min(100,initial_hunger+4))
        self.assertEqual(person.needs["energy"],max(0,initial_energy_need-10))
        self.assertEqual(person.energy,100-person.needs["energy"])
        unchanged_needs=dict(person.needs)
        unchanged_energy=person.energy
        event_count=len(self.world.events)
        for invalid in ({},None,{"hunger":True},{"hunger":1.5},{"hunger":1,"unknown_need":-1}):
            with self.subTest(changes=invalid):
                with self.assertRaises(ValueError):
                    self.world.adjust_needs("npc-1",invalid)
                self.assertEqual(person.needs,unchanged_needs)
                self.assertEqual(person.energy,unchanged_energy)
                self.assertEqual(len(self.world.events),event_count)

    def test_directed_relationship(self):
        self.world.set_relationship("npc-1","npc-2","trust",70)
        self.assertEqual(self.world.relationships[("npc-1","npc-2","trust")],70)
        self.assertNotIn(("npc-2","npc-1","trust"),self.world.relationships)
        event_count=len(self.world.events)
        for invalid_dimension in ("",None,1):
            with self.subTest(dimension=invalid_dimension):
                with self.assertRaises(ValueError):
                    self.world.set_relationship("npc-1","npc-2",invalid_dimension,50)
        for invalid_value in (True,1.5,"70",-1,101,None):
            with self.subTest(value=invalid_value):
                with self.assertRaises(ValueError):
                    self.world.set_relationship("npc-1","npc-2","trust",invalid_value)
        self.assertEqual(len(self.world.events),event_count)
        self.assertEqual(self.world.relationships[("npc-1","npc-2","trust")],70)
    def test_transfer_atomic_on_insufficient_funds(self):
        with self.assertRaises(ValueError): self.world.transfer("npc-2","npc-1",1001,"test")
        self.assertEqual(self.world.people["npc-2"].money_cents,1000)
        self.assertEqual(len(self.world.transactions),0)
        for invalid_balance in (True,1.5,"100",-1,None):
            with self.subTest(balance=invalid_balance):
                with self.assertRaises(ValueError):
                    Person("invalid-balance","Invalid",money_cents=invalid_balance)
        for invalid_id in (None,1):
            with self.subTest(person_id=invalid_id):
                with self.assertRaises(ValueError):
                    Person(invalid_id,"Invalid")
    def test_transfer_updates_balances_once(self):
        tx=self.world.transfer("npc-1","npc-2",500,"wage")
        self.assertEqual(tx.transaction_id,"txn-000001")
        self.assertEqual(self.world.people["npc-1"].money_cents,2000)
        self.assertEqual(self.world.people["npc-2"].money_cents,1500)
    def test_building_capacity_and_home_assignment(self):
        self.world.add_building(Building("home-1","Flat","residential",capacity=1))
        self.world.assign_home("npc-1","home-1")
        with self.assertRaises(ValueError): self.world.assign_home("npc-2","home-1")
        self.assertEqual(self.world.people["npc-1"].home_id,"home-1")
        for invalid_capacity in (True,1.5,0,-1,None):
            with self.subTest(capacity=invalid_capacity):
                with self.assertRaises(ValueError):
                    Building("bad-capacity","Invalid","residential",capacity=invalid_capacity)
        for invalid_condition in (True,1.5,-1,101,None):
            with self.subTest(condition=invalid_condition):
                with self.assertRaises(ValueError):
                    Building("bad-condition","Invalid","residential",condition=invalid_condition)
        for invalid_identity in ((None,"Flat","residential"),("home","","residential"),("home","Flat",1)):
            with self.subTest(identity=invalid_identity):
                with self.assertRaises(ValueError):
                    Building(invalid_identity[0],invalid_identity[1],invalid_identity[2])
        for occupants in (None,[None],["npc-1","npc-1"],["npc-1","npc-2"]):
            with self.subTest(occupants=occupants):
                with self.assertRaises(ValueError): Building("invalid","Invalid","residential",capacity=1,occupants=occupants)
        building=Building("tampered-building","Tampered","residential")
        building.occupants=None
        with self.assertRaises(ValueError): self.world.add_building(building)
    def test_reassign_home_removes_old_occupancy(self):
        self.world.add_building(Building("home-1","Flat 1","residential"))
        self.world.add_building(Building("home-2","Flat 2","residential"))
        self.world.assign_home("npc-1","home-1"); self.world.assign_home("npc-1","home-2")
        self.assertEqual(self.world.buildings["home-1"].occupants,[])
        self.assertEqual(self.world.buildings["home-2"].occupants,["npc-1"])
    def test_hiring_checks_qualification(self):
        self.world.add_job(Job("job-1","Mechanic","Garage",1800,"repair",20))
        with self.assertRaises(ValueError): self.world.hire("npc-1","job-1")
        self.world.people["npc-1"].skills["repair"]=25
        self.world.hire("npc-1","job-1")
        self.assertEqual(self.world.people["npc-1"].job_id,"job-1")
        for invalid_wage in (True,1.5,-1,None,"1800"):
            with self.subTest(wage=invalid_wage):
                with self.assertRaises(ValueError):
                    Job("bad-wage","Mechanic","Garage",invalid_wage)
        for invalid_skill in (True,1.5,-1,101,None):
            with self.subTest(minimum_skill=invalid_skill):
                with self.assertRaises(ValueError):
                    Job("bad-skill","Mechanic","Garage",1800,"repair",invalid_skill)
        for invalid_fields in ((None,"Mechanic","Garage"),("job","","Garage"),("job","Mechanic",None)):
            with self.subTest(fields=invalid_fields):
                with self.assertRaises(ValueError):
                    Job(invalid_fields[0],invalid_fields[1],invalid_fields[2],1800)
        for invalid_optional in ("",1):
            with self.subTest(optional=invalid_optional):
                with self.assertRaises(ValueError):
                    Job("bad-required","Mechanic","Garage",1800,required_skill=invalid_optional)
                with self.assertRaises(ValueError):
                    Job("bad-business","Mechanic","Garage",1800,business_id=invalid_optional)
        for workers in (None,[None],["npc-1","npc-1"]):
            with self.subTest(workers=workers):
                with self.assertRaises(ValueError): Job("bad-workers","Mechanic","Garage",1800,active_workers=workers)
        job=self.world.jobs["job-1"]
        job.active_workers=None
        with self.assertRaises(ValueError): self.world.hire("npc-2","job-1")
        self.assertIsNone(self.world.people["npc-2"].job_id)
        for workers in (None,[None],["npc-1","npc-1"]):
            with self.subTest(workers=workers):
                with self.assertRaises(ValueError): Job("bad-workers","Mechanic","Garage",1800,active_workers=workers)
        job=self.world.jobs["job-1"]
        job.active_workers=None
        with self.assertRaises(ValueError): self.world.hire("npc-2","job-1")
        self.assertIsNone(self.world.people["npc-2"].job_id)
    def test_work_shift_pays_and_records_experience(self):
        self.world.add_job(Job("job-1","Clerk","Market",1500))
        self.world.hire("npc-1","job-1")
        old=self.world.people["npc-1"].money_cents
        self.world.complete_work_shift("npc-1",4)
        self.assertEqual(self.world.people["npc-1"].money_cents,old+6000)
        self.assertEqual(self.world.people["npc-1"].skills["work_experience"],4)
    def test_snapshot_round_trip(self):
        self.world.add_building(Building("home-1","Home","residential"))
        self.world.assign_home("npc-1","home-1")
        self.world.set_relationship("npc-1","npc-2","trust",63)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_snapshot_rejects_unknown_schema(self):
        data=self.world.snapshot(); data["schema_version"]=999
        with self.assertRaises(ValueError): World.from_json(json.dumps(data))
    def test_snapshot_rejects_dangling_reference(self):
        data=self.world.snapshot(); data["people"]["npc-1"]["home_id"]="missing"
        with self.assertRaises(ValueError): World.from_json(json.dumps(data))
    def test_event_requires_known_participants(self):
        with self.assertRaises(ValueError): self.world.emit("bad.event","test",("missing",))


    def test_private_interaction_denied_until_permission(self):
        target=Interactable("door-1","Apartment door","door","private",owner_id="npc-1")
        self.world.add_interactable(target)
        self.assertFalse(self.world.interact("npc-2","door-1","open"))
        self.assertNotIn("open",target.state)
        self.world.grant_access("npc-2","door-1")
        self.assertTrue(self.world.interact("npc-2","door-1","open"))
        self.assertTrue(target.state["open"])
    def test_public_interaction_and_invalid_verb(self):
        target=Interactable("bench-1","Bench","furniture")
        self.world.add_interactable(target)
        self.assertTrue(self.world.interact("npc-1","bench-1","use"))
        with self.assertRaises(ValueError): self.world.interact("npc-1","bench-1","hack")
    def test_interactable_state_survives_snapshot(self):
        target=Interactable("lamp-1","Lamp","fixture")
        self.world.add_interactable(target)
        self.world.interact("npc-1","lamp-1","activate")
        target.state=None
        event_count=len(self.world.events)
        with self.assertRaises(ValueError): self.world.interact("npc-1","lamp-1","inspect")
        self.assertEqual(len(self.world.events),event_count)
        target.state={"active":True}
        restored=World.from_json(self.world.to_json())
        self.assertTrue(restored.interactables["lamp-1"].state["active"])


    def test_route_finds_fastest_path_for_mode(self):
        for node in ("a","b","c","d"): self.world.add_route_node(RouteNode(node,node))
        self.world.add_route_edge(RouteEdge("ab","a","b",100,5,["walk"]))
        self.world.add_route_edge(RouteEdge("bd","b","d",100,5,["walk"]))
        self.world.add_route_edge(RouteEdge("ac","a","c",250,2,["walk"]))
        self.world.add_route_edge(RouteEdge("cd","c","d",250,2,["walk"]))
        route=self.world.find_route("a","d","walk")
        self.assertEqual(route["nodes"],["a","c","d"])
        self.assertEqual(route["minutes"],4)
        for invalid in (True,1.5,-1,None):
            with self.subTest(distance=invalid):
                with self.assertRaises(ValueError): RouteEdge("bad","a","b",invalid,1,["walk"])
        for modes in (None,[],["walk","walk"],[1]):
            with self.subTest(modes=modes):
                with self.assertRaises(ValueError): RouteEdge("bad","a","b",1,1,modes)
        edge=self.world.route_edges["ab"]
        edge.traffic_by_hour_permille=None
        with self.assertRaises(ValueError): self.world.add_route_edge(edge)
        edge.traffic_by_hour_permille={}
        edge.distance_m=True
        with self.assertRaises(ValueError): self.world.find_route("a","d","walk")
    def test_travel_updates_location_and_world_time(self):
        self.world.add_route_node(RouteNode("home","Home"))
        self.world.add_route_node(RouteNode("shop","Shop"))
        self.world.add_route_edge(RouteEdge("road","home","shop",500,7,["walk"]))
        self.world.people["npc-1"].location_id="home"
        route=self.world.travel("npc-1","shop")
        self.assertEqual(route["minutes"],7)
        self.assertEqual(self.world.people["npc-1"].location_id,"shop")
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:07")
    def test_route_respects_transport_mode(self):
        self.world.add_route_node(RouteNode("a","A"))
        self.world.add_route_node(RouteNode("b","B"))
        self.world.add_route_edge(RouteEdge("car-only","a","b",1000,2,["car"]))
        with self.assertRaises(ValueError): self.world.find_route("a","b","walk")
    def test_route_graph_survives_snapshot(self):
        self.world.add_route_node(RouteNode("a","A"))
        self.world.add_route_node(RouteNode("b","B"))
        self.world.add_route_edge(RouteEdge("ab","a","b",100,3,["walk"]))
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.find_route("a","b")["minutes"],3)


    def _hired_task(self,minutes=120):
        self.world.add_job(Job("job-task","Technician","Garage",1800,"repair",10))
        self.world.people["npc-1"].skills["repair"]=20
        self.world.hire("npc-1","job-task")
        return self.world.create_work_task("npc-1","job-task",minutes)
    def test_work_task_full_lifecycle_and_exactly_once_payment(self):
        task=self._hired_task(120)
        self.assertEqual(task.status,"offered")
        self.world.accept_work_task(task.task_id); self.world.prepare_work_task(task.task_id)
        self.world.start_work_task(task.task_id); self.world.advance_work_task(task.task_id,60)
        self.world.pause_work_task(task.task_id); self.world.resume_work_task(task.task_id)
        self.world.advance_work_task(task.task_id,60); self.world.submit_work_task(task.task_id)
        before=self.world.people["npc-1"].money_cents
        tx=self.world.complete_work_task(task.task_id)
        self.assertEqual(tx.amount_cents,3600)
        self.assertEqual(self.world.people["npc-1"].money_cents,before+3600)
        self.assertEqual(self.world.complete_work_task(task.task_id).transaction_id,tx.transaction_id)
        self.assertEqual(len([x for x in self.world.transactions if x.reason==f"work-task:{task.task_id}"]),1)
        self.assertEqual(task.status,"completed")
        self.assertEqual(self.world.people["npc-1"].skills["repair"],22)
    def test_work_task_rejects_unpaid_job(self):
        self.world.add_job(Job("job-volunteer","Volunteer","Community",0))
        self.world.hire("npc-1","job-volunteer")
        with self.assertRaises(ValueError): self.world.create_work_task("npc-1","job-volunteer",60)
    def test_work_task_cannot_be_submitted_before_full_progress(self):
        task=self._hired_task(30); self.world.accept_work_task(task.task_id); self.world.start_work_task(task.task_id)
        self.world.advance_work_task(task.task_id,10)
        with self.assertRaises(ValueError): self.world.submit_work_task(task.task_id)
    def test_work_task_rejects_progress_overrun_and_wrong_state(self):
        task=self._hired_task(30)
        with self.assertRaises(ValueError): self.world.advance_work_task(task.task_id,1)
        self.world.accept_work_task(task.task_id); self.world.start_work_task(task.task_id)
        with self.assertRaises(ValueError): self.world.advance_work_task(task.task_id,31)
        task.planned_minutes=True
        event_count=len(self.world.events)
        with self.assertRaises(ValueError):
            self.world.advance_work_task(task.task_id,1)
        self.assertEqual(task.elapsed_minutes,0)
        self.assertEqual(len(self.world.events),event_count)
    def test_work_task_cancel_and_fail_are_terminal(self):
        task=self._hired_task(30); self.world.cancel_work_task(task.task_id)
        with self.assertRaises(ValueError): self.world.accept_work_task(task.task_id)
        task2=self.world.create_work_task("npc-1","job-task",30)
        self.world.fail_work_task(task2.task_id,"quality issue")
        with self.assertRaises(ValueError): self.world.cancel_work_task(task2.task_id)
    def test_work_task_snapshot_round_trip_and_v2_migration(self):
        task=self._hired_task(60); self.world.accept_work_task(task.task_id)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.work_tasks[task.task_id].status,"accepted")
        old=self.world.snapshot(); old["schema_version"]=2; old.pop("work_tasks",None); old["counters"].pop("work_task",None)
        migrated=World.from_json(json.dumps(old))
        self.assertEqual(migrated.work_tasks,{})

    def _add_commute_route(self,minutes=2):
        self.world.add_route_node(RouteNode("schedule-home","Home"))
        self.world.add_route_node(RouteNode("schedule-work","Work"))
        self.world.add_route_edge(RouteEdge("schedule-road","schedule-home","schedule-work",400,minutes,["walk"]))
        self.world.people["npc-1"].location_id="schedule-home"
    def test_arrival_schedule_starts_and_finishes_commute_at_correct_time(self):
        self._add_commute_route(2)
        self.world.people["npc-1"].schedule=[{"arrival_time":"08:05","destination_id":"schedule-work","activity":"work"}]
        self.world.advance(3)
        self.assertIsNotNone(self.world.people["npc-1"].active_journey)
        self.assertEqual(self.world.people["npc-1"].location_id,"schedule-home")
        self.world.advance(2)
        self.assertEqual(self.world.people["npc-1"].location_id,"schedule-work")
        self.assertIsNone(self.world.people["npc-1"].active_journey)
        self.assertTrue(any(e.kind=="npc.schedule_action" and e.payload.get("arrived") for e in self.world.events))
    def test_scheduled_arrival_starts_accepted_work_task(self):
        self._add_commute_route(2)
        self.world.add_job(Job("job-commute","Technician","Garage",1800))
        self.world.hire("npc-1","job-commute")
        task=self.world.create_work_task("npc-1","job-commute",60)
        self.world.accept_work_task(task.task_id)
        self.world.people["npc-1"].schedule=[{"arrival_time":"08:04","destination_id":"schedule-work","activity":"work","work_task_id":task.task_id}]
        self.world.advance(4)
        self.assertEqual(self.world.people["npc-1"].location_id,"schedule-work")
        self.assertEqual(task.status,"in_progress")
    def test_scheduled_arrival_without_route_is_recorded_as_missed(self):
        self.world.add_route_node(RouteNode("schedule-origin","Origin"))
        self.world.add_route_node(RouteNode("schedule-destination","Destination"))
        self.world.people["npc-1"].location_id="schedule-origin"
        self.world.people["npc-1"].schedule=[{"arrival_time":"08:02","destination_id":"schedule-destination","activity":"visit"}]
        self.world.advance(2)
        missed=[e for e in self.world.events if e.kind=="npc.schedule_missed"]
        self.assertEqual(len(missed),1)
        self.assertEqual(missed[0].payload["reason"],"no_route_for_mode")
    def test_scheduled_arrival_misses_departure_window(self):
        self._add_commute_route(5)
        self.world.people["npc-1"].schedule=[{"arrival_time":"08:05","destination_id":"schedule-work","activity":"work"}]
        self.world.advance(5)
        missed=[e for e in self.world.events if e.kind=="npc.schedule_missed"]
        self.assertEqual(len(missed),1)
        self.assertEqual(missed[0].payload["reason"],"departure_window_missed")
    def test_active_journey_survives_snapshot_round_trip(self):
        self._add_commute_route(5)
        self.world.people["npc-1"].schedule=[{"arrival_time":"08:10","destination_id":"schedule-work","activity":"work"}]
        self.world.advance(5)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.people["npc-1"].active_journey["remaining_minutes"],5)
        restored.advance(5)
        self.assertEqual(restored.people["npc-1"].location_id,"schedule-work")
    def test_scheduled_arrival_does_not_double_advance_world_clock(self):
        self._add_commute_route(2)
        self.world.people["npc-1"].schedule=[{"arrival_time":"08:05","destination_id":"schedule-work","activity":"work"}]
        self.world.advance(5)
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:05")

    def test_rain_increases_route_time_and_affects_modes_differently(self):
        self.world.add_route_node(RouteNode("weather-a","A",region_id="wet"))
        self.world.add_route_node(RouteNode("weather-b","B",region_id="wet"))
        self.world.add_route_edge(RouteEdge("weather-road","weather-a","weather-b",1000,10,["walk","bike","car"]))
        clear=self.world.find_route("weather-a","weather-b","walk")["minutes"]
        self.world.set_weather(WeatherState("wet","rain",12,20,45,1200))
        wet_walk=self.world.find_route("weather-a","weather-b","walk")["minutes"]
        wet_bike=self.world.find_route("weather-a","weather-b","bike")["minutes"]
        wet_car=self.world.find_route("weather-a","weather-b","car")["minutes"]
        self.assertEqual(clear,10)
        self.assertGreater(wet_walk,clear)
        self.assertGreater(wet_bike,clear)
        self.assertGreater(wet_car,clear)
        self.assertGreaterEqual(wet_bike,wet_walk)
    def test_snow_and_low_visibility_penalize_routes(self):
        self.world.add_route_node(RouteNode("weather-a","A",region_id="alpine"))
        self.world.add_route_node(RouteNode("weather-b","B",region_id="alpine"))
        self.world.add_route_edge(RouteEdge("weather-trail","weather-a","weather-b",1000,10,["walk","bike","car"]))
        baseline=self.world.find_route("weather-a","weather-b","car")["minutes"]
        self.world.set_weather(WeatherState("alpine","snow",-8,5,50,300))
        self.assertGreater(self.world.find_route("weather-a","weather-b","car")["minutes"],baseline)
        self.assertGreater(self.world.find_route("weather-a","weather-b","bike")["minutes"],baseline)
    def test_weather_survives_snapshot_round_trip(self):
        self.world.set_weather(WeatherState("default","fog",4,0,20,400))
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.weather["default"].condition,"fog")
        self.assertEqual(restored.weather["default"].visibility_m,400)
    def test_invalid_weather_values_are_rejected(self):
        with self.assertRaises(ValueError): WeatherState("bad","volcanic",20,0,0,1000)
        with self.assertRaises(ValueError): WeatherState("bad","rain",20,500,0,1000)
        for invalid in (True,float("nan"),float("inf"),-81,61):
            with self.subTest(temperature=invalid):
                with self.assertRaises(ValueError): WeatherState("bad","clear",invalid,0,0,1000)
        with self.assertRaises(ValueError): WeatherState("bad","clear",18,0,0,True)
        state=WeatherState("default","clear")
        state.visibility_m=True
        with self.assertRaises(ValueError): self.world.set_weather(state)
        self.world.add_route_node(RouteNode("weather-check-a","A"))
        self.world.add_route_node(RouteNode("weather-check-b","B"))
        self.world.add_route_edge(RouteEdge("weather-check-road","weather-check-a","weather-check-b",100,2,["walk"]))
        current=WeatherState("default","clear")
        self.world.set_weather(current)
        current.wind_kph=True
        with self.assertRaises(ValueError): self.world.find_route("weather-check-a","weather-check-b")

    def test_weather_forecast_applies_at_exact_simulated_time(self):
        self.world.add_route_node(RouteNode("forecast-a","A",region_id="forecast"))
        self.world.add_route_node(RouteNode("forecast-b","B",region_id="forecast"))
        self.world.add_route_edge(RouteEdge("forecast-road","forecast-a","forecast-b",500,10,["walk"]))
        self.world.schedule_weather_change("forecast",self.world.clock+__import__("datetime").timedelta(minutes=2),WeatherState("forecast","rain",10,20,25,4000))
        self.assertEqual(self.world.find_route("forecast-a","forecast-b")["minutes"],10)
        self.world.advance(1)
        self.assertNotIn("forecast",self.world.weather)
        self.world.advance(1)
        self.assertEqual(self.world.weather["forecast"].condition,"rain")
        self.assertGreater(self.world.find_route("forecast-a","forecast-b")["minutes"],10)
    def test_weather_forecast_survives_snapshot_round_trip(self):
        from datetime import timedelta
        self.world.schedule_weather_change("default",self.world.clock+timedelta(minutes=5),WeatherState("default","fog",5,0,15,300))
        restored=World.from_json(self.world.to_json())
        self.assertEqual(len(restored.weather_forecasts),1)
        restored.advance(5)
        self.assertEqual(restored.weather["default"].condition,"fog")
        self.assertEqual(restored.weather_forecasts,[])
    def test_weather_forecast_rejects_past_naive_and_duplicate_times(self):
        from datetime import timedelta
        with self.assertRaises(ValueError):
            self.world.schedule_weather_change("default",self.world.clock,WeatherState("default","rain"))
        with self.assertRaises(ValueError):
            self.world.schedule_weather_change("default",self.world.clock.replace(tzinfo=None)+timedelta(hours=1),WeatherState("default","rain"))
        at=self.world.clock+timedelta(minutes=10)
        self.world.schedule_weather_change("default",at,WeatherState("default","rain"))
        with self.assertRaises(ValueError):
            self.world.schedule_weather_change("default",at,WeatherState("default","snow"))

    def _market_business(self,cash=10000,stock=5,price=250,daily_cost=0):
        self.world.add_product(Product("product-bread","Bread","food","loaf",200))
        business=Business("market-1","Corner Market","retail",owner_id="npc-1",cash_cents=cash,
                          inventory={"product-bread":stock},prices={"product-bread":price},
                          daily_operating_cost_cents=daily_cost)
        self.world.add_business(business)
        return business
    def test_customer_sale_updates_customer_business_and_stock(self):
        business=self._market_business(); before=self.world.people["npc-2"].money_cents
        tx=self.world.sell_product("market-1","npc-2","product-bread",2)
        self.assertEqual(tx.amount_cents,500); self.assertEqual(self.world.people["npc-2"].money_cents,before-500)
        self.assertEqual(business.cash_cents,10500); self.assertEqual(business.inventory["product-bread"],3)
    def test_sale_rejects_insufficient_stock_without_charging_customer(self):
        business=self._market_business(stock=1); before=self.world.people["npc-2"].money_cents
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread",2)
        self.assertEqual(self.world.people["npc-2"].money_cents,before); self.assertEqual(business.inventory["product-bread"],1)
        self.assertEqual(len(self.world.transactions),0)
    def test_sale_rejects_insufficient_customer_funds_atomically(self):
        business=self._market_business(price=5000)
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread")
        self.assertEqual(business.inventory["product-bread"],5); self.assertEqual(business.cash_cents,10000)
    def test_restock_pays_supplier_and_adds_stock(self):
        business=self._market_business(cash=3000,stock=1)
        tx=self.world.restock_business("market-1","product-bread",4,300)
        self.assertEqual(tx.amount_cents,1200); self.assertEqual(business.cash_cents,1800)
        self.assertEqual(business.inventory["product-bread"],5); self.assertEqual(self.world.treasury_cents,1200)
    def test_restock_insufficient_funds_does_not_add_stock(self):
        business=self._market_business(cash=100,stock=1)
        with self.assertRaises(ValueError): self.world.restock_business("market-1","product-bread",2,100)
        self.assertEqual(business.inventory["product-bread"],1); self.assertEqual(business.cash_cents,100)
    def test_business_daily_cost_settles_once_per_day(self):
        business=self._market_business(cash=5000,daily_cost=1200)
        self.world.advance(16*60)
        self.assertEqual(business.cash_cents,3800); self.assertEqual(self.world.treasury_cents,1200)
        self.world.settle_business_day(); self.assertEqual(business.cash_cents,3800)
    def test_business_becomes_insolvent_when_daily_cost_cannot_be_paid(self):
        business=self._market_business(cash=1000,daily_cost=1200)
        self.world.advance(16*60)
        self.assertEqual(business.status,"insolvent"); self.assertEqual(business.cash_cents,1000)
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread")
    def test_business_status_controls_sales(self):
        self._market_business()
        self.world.set_business_status("market-1","suspended","temporary_closure")
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread")
        self.world.set_business_status("market-1","active","reopened")
        self.world.sell_product("market-1","npc-2","product-bread")
        business=self.world.businesses["market-1"]
        business.inventory=None
        balance=self.world.people["npc-2"].money_cents
        events=len(self.world.events)
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread")
        self.assertEqual(self.world.people["npc-2"].money_cents,balance)
        self.assertEqual(len(self.world.events),events)
    def test_business_linked_job_pays_wages_from_business_account(self):
        business=self._market_business(cash=10000)
        self.world.add_job(Job("market-job","Clerk","Market",1000,business_id="market-1"))
        self.world.hire("npc-2","market-job"); task=self.world.create_work_task("npc-2","market-job",60)
        self.world.accept_work_task(task.task_id); self.world.start_work_task(task.task_id)
        self.world.advance_work_task(task.task_id,60); self.world.submit_work_task(task.task_id)
        tx=self.world.complete_work_task(task.task_id)
        self.assertEqual(tx.payer_id,"business:market-1"); self.assertEqual(business.cash_cents,9000)
        self.assertEqual(self.world.people["npc-2"].money_cents,2000)
    def test_business_catalog_inventory_and_ledger_survive_snapshot(self):
        business=self._market_business()
        self.world.sell_product("market-1","npc-2","product-bread",2); self.world.restock_business("market-1","product-bread",1,100)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.products["product-bread"].name,"Bread")
        self.assertEqual(restored.businesses["market-1"].inventory["product-bread"],4)
        self.assertEqual(restored.businesses["market-1"].cash_cents,business.cash_cents)
        self.assertEqual(restored.treasury_cents,self.world.treasury_cents)
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_business_rejects_invalid_price_and_quantity(self):
        for inventory,prices,hours,policies in ((None,{}, {},{}),({},None,{},{}),({}, {},None,{}),({}, {}, {},None),({"bread":True},{},{},{}),({}, {}, {"7":[["09:00","17:00"]]},{}),({}, {}, {},{"bread":None})):
            with self.subTest(inventory=inventory,prices=prices,hours=hours,policies=policies):
                with self.assertRaises(ValueError): Business("invalid","Invalid","retail",inventory=inventory,prices=prices,opening_hours=hours,reorder_policies=policies)
        self._market_business()
        with self.assertRaises(ValueError): self.world.set_business_price("market-1","product-bread",0)
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread",0)
        with self.assertRaises(ValueError): self.world.restock_business("market-1","product-bread",-1,100)
        for invalid_money in (True,1.5,-1,None,"100"):
            with self.subTest(cash=invalid_money):
                with self.assertRaises(ValueError):
                    Business("bad-cash","Bad","retail",cash_cents=invalid_money)
        for invalid_cost in (True,1.5,-1,None,"100"):
            with self.subTest(cost=invalid_cost):
                with self.assertRaises(ValueError):
                    Business("bad-cost","Bad","retail",daily_operating_cost_cents=invalid_cost)
        for invalid_reputation in (True,1.5,-1,101,None):
            with self.subTest(reputation=invalid_reputation):
                with self.assertRaises(ValueError):
                    Business("bad-reputation","Bad","retail",reputation=invalid_reputation)
        for invalid_capacity in (True,1.5,0,-1,None):
            with self.subTest(capacity=invalid_capacity):
                with self.assertRaises(ValueError):
                    Business("bad-capacity","Bad","retail",service_capacity=invalid_capacity)
        with self.assertRaises(ValueError):
            Business("bad-queue","Bad","retail",service_queue_capacity=1.5)
    def test_business_schema_v6_migration(self):
        data=self.world.snapshot(); data["schema_version"]=6
        data.pop("products",None); data.pop("businesses",None); data.pop("treasury_cents",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.products,{}); self.assertEqual(restored.businesses,{})
        self.assertEqual(restored.treasury_cents,0)

    def test_business_opening_hours_gate_customer_sales(self):
        self._market_business(); self.world.set_business_hours("market-1",3,[("09:00","17:00")])
        with self.assertRaises(ValueError): self.world.sell_product("market-1","npc-2","product-bread")
        self.world.advance(60); self.assertTrue(self.world.is_business_open("market-1"))
        self.world.sell_product("market-1","npc-2","product-bread")
        self.world.advance(8*60); self.assertFalse(self.world.is_business_open("market-1"))
    def test_business_overnight_opening_hours_cross_midnight(self):
        self._market_business(); self.world.set_business_hours("market-1",3,[("22:00","02:00")])
        self.world.advance(14*60); self.assertTrue(self.world.is_business_open("market-1"))
        self.world.advance(4*60); self.assertEqual(self.world.clock.strftime("%H:%M"),"02:00")
        self.assertFalse(self.world.is_business_open("market-1"))
    def test_business_rejects_invalid_opening_hours(self):
        self._market_business()
        with self.assertRaises(ValueError): self.world.set_business_hours("market-1",7,[("09:00","17:00")])
        with self.assertRaises(ValueError): self.world.set_business_hours("market-1",2,[("9am","17:00")])
    def test_owner_can_invest_and_withdraw_business_capital(self):
        business=self._market_business(cash=1000); before=self.world.people["npc-1"].money_cents
        self.world.invest_in_business("npc-1","market-1",500); self.assertEqual(business.cash_cents,1500)
        self.world.withdraw_business_funds("npc-1","market-1",200)
        self.assertEqual(business.cash_cents,1300); self.assertEqual(self.world.people["npc-1"].money_cents,before-300)
        with self.assertRaises(ValueError): self.world.invest_in_business("npc-2","market-1",100)
    def test_business_to_business_supplier_restock(self):
        buyer=self._market_business(cash=3000,stock=0)
        supplier=Business("supplier-1","Wholesale Foods","wholesale",cash_cents=500); self.world.add_business(supplier)
        tx=self.world.restock_business("market-1","product-bread",4,300,"business:supplier-1")
        self.assertEqual(tx.payee_id,"business:supplier-1"); self.assertEqual(buyer.cash_cents,1800)
        self.assertEqual(supplier.cash_cents,1700); self.assertEqual(buyer.inventory["product-bread"],4)
    def test_business_opening_hours_survive_snapshot_round_trip(self):
        self._market_business(); self.world.set_business_hours("market-1",3,[("07:00","09:00")])
        restored=World.from_json(self.world.to_json())
        self.assertTrue(restored.is_business_open("market-1"))
        self.assertEqual(restored.businesses["market-1"].opening_hours["3"],[["07:00","09:00"]])
    def test_business_constructor_rejects_invalid_persisted_hours(self):
        with self.assertRaises(ValueError): Business("bad","Bad Shop","retail",opening_hours={"9":[["09:00","17:00"]]})
        with self.assertRaises(ValueError): Business("bad","Bad Shop","retail",opening_hours={"1":[["09:00","09:00"]]})
    def test_insolvent_business_can_be_recapitalized_and_reopened(self):
        business=self._market_business(cash=500,daily_cost=1000); self.world.advance(16*60)
        self.assertEqual(business.status,"insolvent")
        self.world.invest_in_business("npc-1","market-1",1000)
        self.world.set_business_status("market-1","active","capital_recovery")
        self.assertEqual(business.status,"active"); self.world.sell_product("market-1","npc-2","product-bread")
    def test_closed_business_cannot_be_reopened_in_place(self):
        self._market_business(); self.world.set_business_status("market-1","closed","permanent_closure")
        with self.assertRaises(ValueError): self.world.set_business_status("market-1","active")
    def test_business_job_requires_existing_business(self):
        with self.assertRaises(ValueError): self.world.add_job(Job("bad-job","Clerk","Missing",100,business_id="missing-business"))
    def test_suspended_business_cannot_hire_new_staff(self):
        self._market_business(); self.world.add_job(Job("market-job","Clerk","Market",100,business_id="market-1"))
        self.world.set_business_status("market-1","suspended")
        with self.assertRaises(ValueError): self.world.hire("npc-2","market-job")

    def _bookable_service(self,stock=3,price=4000):
        self.world.people["npc-2"].money_cents=10000
        self.world.add_product(Product("material-filter","Filter","parts","unit",500))
        business=Business("service-shop","Repair Shop","repair",cash_cents=5000,
                          inventory={"material-filter":stock})
        self.world.add_business(business)
        self.world.add_service(Service("service-repair","Equipment repair","repair",60,"repair",20,{"material-filter":1}))
        self.world.offer_service("service-shop","service-repair",price)
        self.world.add_job(Job("service-worker-job","Technician","Repair Shop",1200,business_id="service-shop"))
        self.world.people["npc-1"].skills["repair"]=45
        self.world.hire("npc-1","service-worker-job")
        return business
    def test_service_booking_charges_customer_and_creates_queue_order(self):
        business=self._bookable_service(); before=self.world.people["npc-2"].money_cents
        order=self.world.book_service("service-shop","npc-2","service-repair")
        self.assertEqual(order.status,"queued"); self.assertEqual(order.price_cents,4000)
        self.assertEqual(self.world.people["npc-2"].money_cents,before-4000)
        self.assertEqual(business.cash_cents,9000)
    def test_service_assignment_checks_worker_and_consumes_materials(self):
        business=self._bookable_service()
        order=self.world.book_service("service-shop","npc-2","service-repair")
        self.world.assign_service_order(order.order_id,"npc-1")
        self.assertEqual(order.status,"in_progress")
        self.assertEqual(order.assigned_worker_id,"npc-1")
        self.assertEqual(business.inventory["material-filter"],2)
    def test_service_requires_worker_employed_by_provider(self):
        self._bookable_service()
        self.world.add_job(Job("other-job","Other","Elsewhere",100))
        self.world.hire("npc-2","other-job")
        order=self.world.book_service("service-shop","npc-2","service-repair")
        with self.assertRaises(ValueError): self.world.assign_service_order(order.order_id,"npc-2")
        self.assertEqual(order.status,"queued")
    def test_service_missing_materials_prevents_assignment_atomically(self):
        business=self._bookable_service(stock=0)
        order=self.world.book_service("service-shop","npc-2","service-repair")
        with self.assertRaises(ValueError): self.world.assign_service_order(order.order_id,"npc-1")
        self.assertEqual(order.status,"queued")
        self.assertEqual(business.inventory.get("material-filter",0),0)
    def test_service_progress_completes_at_duration(self):
        self._bookable_service()
        order=self.world.book_service("service-shop","npc-2","service-repair")
        self.world.assign_service_order(order.order_id,"npc-1")
        self.world.advance_service_order(order.order_id,30)
        self.assertEqual(order.status,"in_progress")
        self.world.advance_service_order(order.order_id,30)
        self.assertEqual(order.status,"completed")
        self.assertEqual(order.elapsed_minutes,60)
        self.assertTrue(any(e.kind=="business.service_completed" for e in self.world.events))
    def test_service_progress_rejects_overrun_and_wrong_state(self):
        self._bookable_service()
        order=self.world.book_service("service-shop","npc-2","service-repair")
        with self.assertRaises(ValueError): self.world.advance_service_order(order.order_id,1)
        self.world.assign_service_order(order.order_id,"npc-1")
        with self.assertRaises(ValueError): self.world.advance_service_order(order.order_id,61)
        self.assertEqual(order.elapsed_minutes,0)
        for invalid_duration in (True,1.5,0,-1,None,"60"):
            with self.subTest(duration=invalid_duration):
                with self.assertRaises(ValueError):
                    Service("bad-duration","Repair","repair",invalid_duration)
        for invalid_skill in (True,1.5,-1,101,None):
            with self.subTest(minimum_skill=invalid_skill):
                with self.assertRaises(ValueError):
                    Service("bad-skill","Repair","repair",60,minimum_skill=invalid_skill)
        for invalid_materials in (None,[],{"":1},{"filter":True},{"filter":1.5},{"filter":0}):
            with self.subTest(materials=invalid_materials):
                with self.assertRaises(ValueError):
                    Service("bad-materials","Repair","repair",60,materials=invalid_materials)
        for invalid_required_skill in ("",1,[]):
            with self.subTest(required_skill=invalid_required_skill):
                with self.assertRaises(ValueError):
                    Service("bad-required-skill","Repair","repair",60,required_skill=invalid_required_skill)
        for invalid_amount in (True,1.5,0,-1,None,"4000"):
            with self.subTest(price=invalid_amount):
                with self.assertRaises(ValueError):
                    ServiceOrder("bad-price","service","business","customer",invalid_amount)
        for invalid_elapsed in (True,1.5,-1,None,"0"):
            with self.subTest(elapsed=invalid_elapsed):
                with self.assertRaises(ValueError):
                    ServiceOrder("bad-elapsed","service","business","customer",100,elapsed_minutes=invalid_elapsed)
        for invalid_id in (None,1,""):
            with self.subTest(order_id=invalid_id):
                with self.assertRaises(ValueError):
                    ServiceOrder(invalid_id,"service","business","customer",100)
        for invalid_optional_id in ("",1,[]):
            with self.subTest(optional_id=invalid_optional_id):
                with self.assertRaises(ValueError):
                    ServiceOrder("bad-optional","service","business","customer",100,assigned_worker_id=invalid_optional_id)
        for timestamp in (None,"invalid","2026-01-01T08:00:00"):
            with self.subTest(timestamp=timestamp):
                with self.assertRaises(ValueError): ServiceOrder("bad-time","service","business","customer",100,created_at=timestamp)
        with self.assertRaises(ValueError): ServiceOrder("bad-state","service","business","customer",100,status="in_progress")
        mutated_service=Service("mutated-service","Repair","repair",60)
        mutated_service.materials={"":1}
        event_count=len(self.world.events)
        with self.assertRaises(ValueError):
            self.world.add_service(mutated_service)
        self.assertNotIn("mutated-service",self.world.services)
        self.assertEqual(len(self.world.events),event_count)
    def test_queued_service_cancellation_refunds_customer_once(self):
        business=self._bookable_service(); before=self.world.people["npc-2"].money_cents
        order=self.world.book_service("service-shop","npc-2","service-repair")
        tx=self.world.cancel_service_order(order.order_id)
        self.assertEqual(tx.amount_cents,4000)
        self.assertEqual(order.status,"cancelled")
        self.assertEqual(self.world.people["npc-2"].money_cents,before)
        self.assertEqual(business.cash_cents,5000)
        with self.assertRaises(ValueError): self.world.cancel_service_order(order.order_id)
    def test_service_order_survives_snapshot_mid_job(self):
        self._bookable_service()
        order=self.world.book_service("service-shop","npc-2","service-repair")
        self.world.assign_service_order(order.order_id,"npc-1")
        self.world.advance_service_order(order.order_id,20)
        restored=World.from_json(self.world.to_json())
        restored_order=restored.service_orders[order.order_id]
        self.assertEqual(restored_order.status,"in_progress")
        self.assertEqual(restored_order.elapsed_minutes,20)
        restored.advance_service_order(order.order_id,40)
        self.assertEqual(restored.service_orders[order.order_id].status,"completed")
    def test_service_booking_rejects_closed_business(self):
        self._bookable_service()
        self.world.set_business_status("service-shop","suspended")
        with self.assertRaises(ValueError): self.world.book_service("service-shop","npc-2","service-repair")
    def test_service_schema_v7_migration(self):
        data=self.world.snapshot(); data["schema_version"]=7
        data.pop("services",None); data.pop("service_orders",None); data["counters"].pop("service_order",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.services,{})
        self.assertEqual(restored.service_orders,{})
        self.assertEqual(restored._service_order_counter,0)

    def test_service_capacity_limits_concurrent_orders(self):
        business=self._bookable_service(); business.service_capacity=1
        self.world.add_person(Person("npc-3","Marta",money_cents=10000,skills={"repair":30}))
        self.world.hire("npc-3","service-worker-job")
        first=self.world.book_service("service-shop","npc-2","service-repair")
        second=self.world.book_service("service-shop","npc-3","service-repair")
        self.world.assign_service_order(first.order_id,"npc-1")
        with self.assertRaises(ValueError): self.world.assign_service_order(second.order_id,"npc-3")
        self.assertEqual(second.status,"queued")
    def test_worker_cannot_be_assigned_to_two_active_services(self):
        business=self._bookable_service(); business.service_capacity=2
        first=self.world.book_service("service-shop","npc-2","service-repair")
        second=self.world.book_service("service-shop","npc-2","service-repair")
        self.world.assign_service_order(first.order_id,"npc-1")
        with self.assertRaises(ValueError): self.world.assign_service_order(second.order_id,"npc-1")
    def test_service_queue_capacity_prevents_overbooking(self):
        business=self._bookable_service(); business.service_queue_capacity=1
        before=self.world.people["npc-2"].money_cents
        self.world.book_service("service-shop","npc-2","service-repair")
        charged=self.world.people["npc-2"].money_cents
        with self.assertRaises(ValueError): self.world.book_service("service-shop","npc-2","service-repair")
        self.assertEqual(charged,before-4000); self.assertEqual(self.world.people["npc-2"].money_cents,charged)
        self.assertEqual(len(self.world.service_orders),1)
    def test_business_dispatches_service_queue_fifo_to_available_staff(self):
        self._bookable_service(); self.world.people["npc-1"].money_cents=10000
        self.world.people["npc-2"].skills["repair"]=40; self.world.hire("npc-2","service-worker-job")
        first=self.world.book_service("service-shop","npc-1","service-repair")
        second=self.world.book_service("service-shop","npc-1","service-repair")
        self.assertEqual([x.order_id for x in self.world.service_queue("service-shop")],[first.order_id,second.order_id])
        assigned=self.world.assign_next_service_order("service-shop")
        self.assertEqual(assigned.order_id,first.order_id); self.assertEqual(assigned.assigned_worker_id,"npc-1")
        self.world.advance_service_order(first.order_id,60)
        next_order=self.world.assign_next_service_order("service-shop")
        self.assertEqual(next_order.order_id,second.order_id)

    def test_auto_restock_places_paid_order_when_stock_reaches_threshold(self):
        business=self._market_business(stock=5,cash=10000)
        self.world.set_reorder_policy("market-1","product-bread",3,8,100,30)
        self.world.sell_product("market-1","npc-2","product-bread",2)
        self.assertEqual(business.inventory["product-bread"],3)
        self.assertEqual(business.cash_cents,10000)
        self.assertEqual(self.world.treasury_cents,500)
        self.assertEqual(len(self.world.restock_orders),1)
        order=next(iter(self.world.restock_orders.values()))
        self.assertEqual(order.status,"in_transit")
        self.assertEqual(order.quantity,5)
        for invalid_quantity in (True,1.5,0,-1,None,"5"):
            with self.subTest(quantity=invalid_quantity):
                with self.assertRaises(ValueError):
                    RestockOrder("bad-order","market-1","product-bread",invalid_quantity,100,"treasury",
                                 "2026-01-01T00:00:00+00:00","2026-01-01T00:30:00+00:00")
        for invalid_cost in (True,1.5,0,-1,None):
            with self.subTest(unit_cost=invalid_cost):
                with self.assertRaises(ValueError):
                    RestockOrder("bad-cost","market-1","product-bread",1,invalid_cost,"treasury",
                                 "2026-01-01T00:00:00+00:00","2026-01-01T00:30:00+00:00")
        for invalid_timestamp in ("not-a-date",None,"2026-01-01T00:00:00"):
            with self.subTest(timestamp=invalid_timestamp):
                with self.assertRaises(ValueError):
                    RestockOrder("bad-time","market-1","product-bread",1,100,"treasury",
                                 invalid_timestamp,"2026-01-01T00:30:00+00:00")
    def test_auto_restock_delivery_occurs_at_exact_simulated_time(self):
        business=self._market_business(stock=5,cash=10000)
        self.world.set_reorder_policy("market-1","product-bread",3,8,100,30)
        self.world.sell_product("market-1","npc-2","product-bread",2)
        self.world.advance(29); self.assertEqual(business.inventory["product-bread"],3)
        order=next(iter(self.world.restock_orders.values()))
        order.quantity=True
        with self.assertRaises(ValueError):
            self.world._process_restock_deliveries()
        self.assertEqual(business.inventory["product-bread"],3)
        order.quantity=5
        self.world.advance(1); self.assertEqual(business.inventory["product-bread"],8)
        self.assertEqual(next(iter(self.world.restock_orders.values())).status,"delivered")
    def test_auto_restock_does_not_duplicate_in_transit_orders(self):
        self._market_business(stock=5,cash=10000)
        self.world.set_reorder_policy("market-1","product-bread",3,8,100,30)
        self.world.sell_product("market-1","npc-2","product-bread",2)
        self.world.sell_product("market-1","npc-2","product-bread",1)
        self.assertEqual(len(self.world.restock_orders),1)
    def test_auto_restock_insufficient_funds_does_not_create_order(self):
        business=self._market_business(stock=5,cash=100)
        self.world.set_reorder_policy("market-1","product-bread",3,8,200,30)
        self.world.sell_product("market-1","npc-2","product-bread",2)
        self.assertEqual(business.inventory["product-bread"],3)
        self.assertEqual(len(self.world.restock_orders),0)
        self.assertTrue(any(e.kind=="business.auto_restock_failed" for e in self.world.events))
    def test_auto_restock_uses_business_supplier_account(self):
        buyer=self._market_business(stock=5,cash=10000)
        supplier=Business("supplier-2","Bread Wholesale","wholesale",cash_cents=1000)
        self.world.add_business(supplier)
        self.world.set_reorder_policy("market-1","product-bread",3,8,100,30,"business:supplier-2")
        self.world.sell_product("market-1","npc-2","product-bread",2)
        self.assertEqual(buyer.cash_cents,10000); self.assertEqual(supplier.cash_cents,1500)
    def test_in_transit_restock_survives_snapshot_and_delivers(self):
        business=self._market_business(stock=5,cash=10000)
        self.world.set_reorder_policy("market-1","product-bread",3,8,100,30)
        self.world.sell_product("market-1","npc-2","product-bread",2)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(len(restored.restock_orders),1)
        restored.advance(30)
        self.assertEqual(restored.businesses["market-1"].inventory["product-bread"],8)
        self.assertEqual(next(iter(restored.restock_orders.values())).status,"delivered")
    def test_reorder_policy_rejects_invalid_values_and_unknown_supplier(self):
        self._market_business()
        with self.assertRaises(ValueError): self.world.set_reorder_policy("market-1","product-bread",5,3,100,10)
        with self.assertRaises(ValueError): self.world.set_reorder_policy("market-1","product-bread",1,5,0,10)
        with self.assertRaises(ValueError): self.world.set_reorder_policy("market-1","product-bread",1,5,100,10,"business:missing")
    def test_restock_schema_v9_migration(self):
        data=self.world.snapshot(); data["schema_version"]=9
        data.pop("restock_orders",None); data["counters"].pop("restock_order",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.restock_orders,{})
        self.assertEqual(restored._restock_order_counter,0)

    def test_retail_purchase_adds_items_to_customer_inventory(self):
        self._market_business()
        self.world.sell_product("market-1","npc-2","product-bread",2)
        self.assertEqual(self.world.people["npc-2"].inventory["product-bread"],2)
    def test_consuming_food_reduces_hunger_and_inventory(self):
        self.world.add_product(Product("food-meal","Meal","food","portion",500,{"hunger":25}))
        person=self.world.people["npc-1"]; person.inventory["food-meal"]=2
        before=person.needs["hunger"]
        remaining=self.world.consume_product("npc-1","food-meal")
        self.assertEqual(remaining,1)
        self.assertEqual(person.needs["hunger"],max(0,before-25))
    def test_consuming_multiple_items_scales_need_relief(self):
        self.world.add_product(Product("water-bottle","Water","drink","bottle",100,{"thirst":15}))
        person=self.world.people["npc-1"]; person.inventory["water-bottle"]=3
        before=person.needs["thirst"]
        self.world.consume_product("npc-1","water-bottle",2)
        self.assertEqual(person.needs["thirst"],max(0,before-30))
        self.assertEqual(person.inventory["water-bottle"],1)
    def test_consumption_rejects_missing_inventory_without_changing_needs(self):
        self.world.add_product(Product("food-meal","Meal","food","portion",500,{"hunger":25}))
        before=self.world.people["npc-1"].needs["hunger"]
        with self.assertRaises(ValueError): self.world.consume_product("npc-1","food-meal")
        self.assertEqual(self.world.people["npc-1"].needs["hunger"],before)
    def test_person_inventory_survives_snapshot_round_trip(self):
        self._market_business()
        self.world.sell_product("market-1","npc-2","product-bread",2)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.people["npc-2"].inventory["product-bread"],2)
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_product_rejects_invalid_need_relief(self):
        with self.assertRaises(ValueError): Product("bad","Bad","food","unit",100,{"unknown_need":20})
        with self.assertRaises(ValueError): Product("bad","Bad","food","unit",100,{"hunger":-1})
        for invalid_price in (True,1.5,-1,"100",None):
            with self.subTest(price=invalid_price):
                with self.assertRaises(ValueError):
                    Product("bad-price","Bad","food","unit",invalid_price)
        for invalid_fields in ((None,"Bad","food","unit"),("bad","","food","unit"),("bad","Bad",None,"unit"),("bad","Bad","food",1)):
            with self.subTest(fields=invalid_fields):
                with self.assertRaises(ValueError):
                    Product(invalid_fields[0],invalid_fields[1],invalid_fields[2],invalid_fields[3])
        with self.assertRaises(ValueError):
            Product("bad-relief","Bad","food","unit",100,None)
    def test_consuming_non_food_product_does_not_change_needs(self):
        self.world.add_product(Product("tool-kit","Tool kit","tools","kit",1000))
        person=self.world.people["npc-1"]; person.inventory["tool-kit"]=1
        before=dict(person.needs)
        self.world.consume_product("npc-1","tool-kit")
        self.assertEqual(person.needs,before)
    def test_inventory_schema_v10_migration(self):
        data=self.world.snapshot(); data["schema_version"]=10
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.people["npc-1"].inventory,{})

    def test_purchase_rejects_inventory_weight_over_capacity_atomically(self):
        self.world.add_product(Product("heavy-food","Heavy food","food","box",500,{"hunger":10},600))
        self.world.add_business(Business("heavy-market","Heavy Market","retail",cash_cents=1000,inventory={"heavy-food":5},prices={"heavy-food":100}))
        person=self.world.people["npc-2"]; person.carry_capacity_grams=1000
        before=person.money_cents
        with self.assertRaises(ValueError): self.world.sell_product("heavy-market","npc-2","heavy-food",2)
        self.assertEqual(person.money_cents,before); self.assertEqual(person.inventory,{})
        self.assertEqual(self.world.businesses["heavy-market"].inventory["heavy-food"],5)
    def test_person_can_transfer_owned_products_to_another_person(self):
        self.world.add_product(Product("gift-book","Book","media","copy",500,{},400))
        self.world.people["npc-1"].inventory["gift-book"]=2
        self.world.transfer_product("npc-1","npc-2","gift-book")
        self.assertEqual(self.world.people["npc-1"].inventory["gift-book"],1)
        self.assertEqual(self.world.people["npc-2"].inventory["gift-book"],1)
        self.assertEqual(self.world.inventory_weight_grams("npc-2"),400)
    def test_product_transfer_rejects_recipient_capacity_atomically(self):
        self.world.add_product(Product("heavy-book","Heavy book","media","copy",500,{},900))
        self.world.people["npc-1"].inventory["heavy-book"]=1
        self.world.people["npc-2"].carry_capacity_grams=500
        with self.assertRaises(ValueError): self.world.transfer_product("npc-1","npc-2","heavy-book")
        self.assertEqual(self.world.people["npc-1"].inventory["heavy-book"],1)
        self.assertEqual(self.world.people["npc-2"].inventory,{})
    def test_product_transfer_rejects_missing_sender_inventory(self):
        self.world.add_product(Product("book","Book","media","copy",500,{},400))
        with self.assertRaises(ValueError): self.world.transfer_product("npc-1","npc-2","book")
    def test_inventory_weight_and_capacity_survive_snapshot(self):
        self.world.add_product(Product("book","Book","media","copy",500,{},400))
        self.world.people["npc-1"].inventory["book"]=2
        self.world.people["npc-1"].carry_capacity_grams=2000
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.inventory_weight_grams("npc-1"),800)
        self.assertEqual(restored.people["npc-1"].carry_capacity_grams,2000)
    def test_product_rejects_negative_weight(self):
        with self.assertRaises(ValueError): Product("bad","Bad","other","unit",100,{},-1)
    def test_person_rejects_nonpositive_carry_capacity(self):
        with self.assertRaises(ValueError): Person("heavy","Heavy",carry_capacity_grams=0)
    def test_inventory_schema_v11_migration(self):
        data=self.world.snapshot(); data["schema_version"]=11
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.people["npc-1"].carry_capacity_grams,20000)

    def _storage_fixture(self,access="private",capacity=2000,initial=None):
        self.world.add_building(Building("storage-home","Storage Flat","residential",capacity=2))
        self.world.add_route_node(RouteNode("storage-home-node","Storage Home","residential",building_id="storage-home"))
        self.world.people["npc-1"].location_id="storage-home-node"
        self.world.people["npc-2"].location_id="storage-home-node"
        self.world.add_product(Product("storage-book","Book","media","copy",500,{},400))
        self.world.people["npc-1"].inventory["storage-book"]=2
        container=StorageContainer("closet-1","Hall closet","storage-home","npc-1",capacity,
                                  inventory=initial or {},access_level=access)
        self.world.add_storage_container(container)
        return container
    def test_owner_can_store_and_retrieve_personal_items(self):
        container=self._storage_fixture()
        self.world.store_product("npc-1","closet-1","storage-book",2)
        self.assertEqual(self.world.people["npc-1"].inventory["storage-book"],0)
        self.assertEqual(container.inventory["storage-book"],2)
        self.world.take_product("npc-1","closet-1","storage-book")
        self.assertEqual(self.world.people["npc-1"].inventory["storage-book"],1)
        self.assertEqual(container.inventory["storage-book"],1)
    def test_storage_transfer_requires_current_container_building(self):
        container=self._storage_fixture()
        self.world.store_product("npc-1","closet-1","storage-book",1)
        self.world.add_building(Building("other-building","Other Building","residential"))
        self.world.add_route_node(RouteNode("other-building-node","Other Building","residential",building_id="other-building"))
        self.world.people["npc-1"].location_id="other-building-node"
        before_person=dict(self.world.people["npc-1"].inventory)
        before_container=dict(container.inventory)
        with self.assertRaisesRegex(ValueError,"person must be at the container building"):
            self.world.take_product("npc-1","closet-1","storage-book",1)
        with self.assertRaisesRegex(ValueError,"person must be at the container building"):
            self.world.store_product("npc-1","closet-1","storage-book",1)
        self.assertEqual(self.world.people["npc-1"].inventory,before_person)
        self.assertEqual(container.inventory,before_container)

    def test_private_container_denies_other_people(self):
        self._storage_fixture()
        with self.assertRaises(ValueError): self.world.take_product("npc-2","closet-1","storage-book")
    def test_restricted_container_grants_and_revokes_access(self):
        container=self._storage_fixture("restricted",2000,{"storage-book":1})
        with self.assertRaises(ValueError): self.world.take_product("npc-2","closet-1","storage-book")
        self.world.grant_container_access("npc-1","closet-1","npc-2")
        self.world.take_product("npc-2","closet-1","storage-book")
        self.world.people["npc-2"].inventory["storage-book"]=0
        container.inventory["storage-book"]=1
        self.world.revoke_container_access("npc-1","closet-1","npc-2")
        with self.assertRaises(ValueError): self.world.take_product("npc-2","closet-1","storage-book")
    def test_public_container_allows_other_people(self):
        self._storage_fixture("public",2000,{"storage-book":1})
        self.world.take_product("npc-2","closet-1","storage-book")
        self.assertEqual(self.world.people["npc-2"].inventory["storage-book"],1)
    def test_storage_capacity_rejects_overweight_items_atomically(self):
        container=self._storage_fixture(capacity=300)
        with self.assertRaises(ValueError): self.world.store_product("npc-1","closet-1","storage-book")
        self.assertEqual(self.world.people["npc-1"].inventory["storage-book"],2)
        self.assertEqual(container.inventory,{})
    def test_take_from_storage_respects_person_carry_capacity(self):
        self._storage_fixture(capacity=2000,initial={"storage-book":1})
        self.world.people["npc-1"].carry_capacity_grams=200
        with self.assertRaises(ValueError): self.world.take_product("npc-1","closet-1","storage-book")
        self.assertEqual(self.world.containers["closet-1"].inventory["storage-book"],1)
    def test_only_owner_can_manage_container_access(self):
        self._storage_fixture()
        with self.assertRaises(ValueError): self.world.grant_container_access("npc-2","closet-1","npc-2")
        with self.assertRaises(ValueError): self.world.set_container_access("npc-2","closet-1","public")
    def test_container_inventory_and_permissions_survive_snapshot(self):
        container=self._storage_fixture("restricted",2000)
        self.world.grant_container_access("npc-1","closet-1","npc-2")
        self.world.store_product("npc-1","closet-1","storage-book")
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.containers["closet-1"].inventory["storage-book"],1)
        self.assertEqual(restored.containers["closet-1"].granted_person_ids,["npc-2"])
        self.assertEqual(restored.container_weight_grams("closet-1"),400)
    def test_storage_container_requires_valid_location_owner_and_capacity(self):
        with self.assertRaises(ValueError): StorageContainer("bad","Bad","missing","npc-1",0)
        with self.assertRaises(ValueError): self.world.add_storage_container(StorageContainer("bad","Bad","missing","npc-1",1000))
        for inventory,grants in ((None,[]),({"bread":True},[]),({},[None]),({},["npc-1","npc-1"])):
            with self.subTest(inventory=inventory,grants=grants):
                with self.assertRaises(ValueError): StorageContainer("invalid","Invalid","home","npc-1",1000,inventory=inventory,granted_person_ids=grants)
        self.world.add_building(Building("storage-home","Storage Home","residential",capacity=1))
        container=StorageContainer("valid","Valid","storage-home","npc-1",1000)
        self.world.add_storage_container(container)
        container.inventory=None
        with self.assertRaises(ValueError): self.world.container_weight_grams("valid")
    def test_storage_schema_v12_migration(self):
        data=self.world.snapshot(); data["schema_version"]=12
        data.pop("containers",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.containers,{})

    def _lease_fixture(self,tenant_balance=50000,landlord="npc-1"):
        self.world.add_building(Building("lease-home","Rental Flat","residential",capacity=2))
        self.world.people["npc-2"].money_cents=tenant_balance
        return self.world.create_lease("lease-home","npc-2",landlord,10000,5000)
    def test_create_lease_collects_deposit_and_assigns_home(self):
        lease=self._lease_fixture()
        self.assertEqual(lease.deposit_cents,5000)
        self.assertEqual(self.world.people["npc-2"].home_id,"lease-home")
        self.assertEqual(self.world.people["npc-2"].money_cents,45000)
        self.assertEqual(self.world.people["npc-1"].money_cents,7500)
    def test_monthly_rent_is_paid_once_at_month_start(self):
        lease=self._lease_fixture()
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc)
        self.world.advance(1)
        self.assertEqual(self.world.people["npc-2"].money_cents,35000)
        self.assertEqual(self.world.people["npc-1"].money_cents,17500)
        self.assertEqual(lease.last_settled_month,"2026-02")
        self.world.settle_monthly_rent()
        self.assertEqual(self.world.people["npc-1"].money_cents,17500)
    def test_insufficient_rent_funds_create_arrears(self):
        lease=self._lease_fixture(tenant_balance=5000)
        self.world.people["npc-2"].money_cents=0
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc)
        self.world.advance(1)
        self.assertEqual(lease.status,"arrears")
        self.assertEqual(lease.arrears_cents,10000)
        self.assertEqual(lease.unpaid_periods,1)
    def test_tenant_can_pay_arrears_partially_and_clear_them(self):
        lease=self._lease_fixture(tenant_balance=5000)
        self.world.people["npc-2"].money_cents=0
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.world.people["npc-2"].money_cents=15000
        self.world.pay_lease_arrears(lease.lease_id,5000)
        self.assertEqual(lease.arrears_cents,5000); self.assertEqual(lease.status,"arrears")
        self.world.pay_lease_arrears(lease.lease_id,5000)
        self.assertEqual(lease.arrears_cents,0); self.assertEqual(lease.status,"active")
    def test_three_missed_months_mark_lease_defaulted(self):
        lease=self._lease_fixture(tenant_balance=5000); self.world.people["npc-2"].money_cents=0
        for month in (2,3,4):
            self.world.clock=datetime(2026,month,1,0,0,tzinfo=timezone.utc)
            self.world.settle_monthly_rent()
        self.assertEqual(lease.status,"defaulted")
        self.assertEqual(lease.unpaid_periods,3)
        self.assertEqual(lease.arrears_cents,30000)
    def test_business_landlord_receives_monthly_rent(self):
        self.world.add_building(Building("lease-home","Rental Flat","residential",capacity=2))
        self.world.add_business(Business("landlord-business","Property Company","property",cash_cents=1000))
        self.world.people["npc-2"].money_cents=50000
        lease=self.world.create_lease("lease-home","npc-2","business:landlord-business",10000,0)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.assertEqual(self.world.businesses["landlord-business"].cash_cents,11000)
    def test_tenant_cannot_create_duplicate_active_leases(self):
        self._lease_fixture()
        with self.assertRaises(ValueError): self.world.create_lease("lease-home","npc-2","npc-1",10000)
    def test_lease_requires_residential_building(self):
        self.world.add_building(Building("shop","Shop","retail",capacity=2))
        with self.assertRaises(ValueError): self.world.create_lease("shop","npc-2","npc-1",10000)
    def test_lease_survives_snapshot_round_trip(self):
        lease=self._lease_fixture()
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.leases[lease.lease_id],lease)
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_lease_schema_v13_migration(self):
        data=self.world.snapshot(); data["schema_version"]=13
        data.pop("leases",None); data["counters"].pop("lease",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.leases,{})
        self.assertEqual(restored._lease_counter,0)
    def test_lease_creation_fails_atomically_when_deposit_unaffordable(self):
        self.world.add_building(Building("lease-home","Rental Flat","residential",capacity=2))
        self.world.people["npc-2"].money_cents=100
        with self.assertRaises(ValueError): self.world.create_lease("lease-home","npc-2","npc-1",10000,500)
        self.assertIsNone(self.world.people["npc-2"].home_id)
        self.assertEqual(self.world.people["npc-1"].money_cents,2500)
        for invalid_value in (True,1.5,-1,None,"100"):
            with self.subTest(rent=invalid_value):
                with self.assertRaises(ValueError):
                    Lease("bad-lease","home","tenant","landlord",invalid_value,0,"2026-01-01","2026-01")
        for invalid_month in ("2026-13","2026-1","2026-00","nonsense"):
            with self.subTest(month=invalid_month):
                with self.assertRaises(ValueError):
                    Lease("bad-month","home","tenant","landlord",100,0,"2026-01-01",invalid_month)
        for invalid_date in ("2026-02-30","2026-1-01",None):
            with self.subTest(start_date=invalid_date):
                with self.assertRaises(ValueError):
                    Lease("bad-date","home","tenant","landlord",100,0,invalid_date,"2026-01")
        self.world.people["npc-2"].money_cents=50000
        lease=self.world.create_lease("lease-home","npc-2","npc-1",10000,5000)
        lease.monthly_rent_cents=True
        with self.assertRaises(ValueError):
            self.world.settle_monthly_rent()
        self.assertEqual(lease.last_settled_month,"2026-01")

    def test_rent_is_not_charged_again_in_lease_start_month(self):
        lease=self._lease_fixture()
        tenant_balance=self.world.people["npc-2"].money_cents
        self.world.clock=datetime(2026,1,15,12,0,tzinfo=timezone.utc)
        self.world.settle_monthly_rent()
        self.assertEqual(self.world.people["npc-2"].money_cents,tenant_balance)
        self.assertEqual(lease.last_settled_month,"2026-01")
    def test_current_rent_payment_does_not_erase_older_arrears(self):
        lease=self._lease_fixture(tenant_balance=5000)
        self.world.people["npc-2"].money_cents=0
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.world.people["npc-2"].money_cents=20000
        self.world.clock=datetime(2026,2,28,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.assertEqual(lease.arrears_cents,10000)
        self.assertEqual(lease.status,"arrears")

    def _utility_fixture(self,balance=50000,provider="npc-1",rate=25):
        self.world.add_building(Building("utility-home","Utility Flat","residential",capacity=2))
        self.world.people["npc-2"].money_cents=balance
        account=UtilityAccount("electricity-1","utility-home","electricity",provider,"npc-2",rate)
        self.world.add_utility_account(account)
        return account
    def test_monthly_utility_bill_uses_milliunit_rate(self):
        account=self._utility_fixture(rate=25)
        before=self.world.people["npc-1"].money_cents
        self.world.record_utility_usage("electricity-1",2000)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.assertEqual(self.world.people["npc-1"].money_cents,before+50)
        self.assertEqual(account.usage_milliunits,0)
        self.assertEqual(account.arrears_cents,0)
    def test_utility_bill_insufficient_funds_creates_arrears(self):
        account=self._utility_fixture(balance=100,rate=500)
        self.world.people["npc-2"].money_cents=0
        self.world.record_utility_usage("electricity-1",1000)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.assertEqual(account.arrears_cents,500); self.assertEqual(account.status,"arrears")
        account.last_billed_month="2026-13"
        with self.assertRaises(ValueError): self.world.settle_utility_bills()
        self.assertEqual(account.arrears_cents,500)
    def test_utility_arrears_can_be_paid_partially_and_cleared(self):
        account=self._utility_fixture(balance=100,rate=500)
        self.world.people["npc-2"].money_cents=0
        self.world.record_utility_usage("electricity-1",1000)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.world.people["npc-2"].money_cents=500
        self.world.pay_utility_arrears("electricity-1",200)
        self.assertEqual(account.arrears_cents,300)
        self.world.pay_utility_arrears("electricity-1",300)
        self.assertEqual(account.arrears_cents,0); self.assertEqual(account.status,"active")
    def test_utility_disconnects_after_three_unpaid_bills(self):
        account=self._utility_fixture(balance=100,rate=500)
        self.world.people["npc-2"].money_cents=0
        self.world.record_utility_usage("electricity-1",1000)
        for month in (2,3,4):
            self.world.clock=datetime(2026,month,1,0,0,tzinfo=timezone.utc)
            self.world.settle_utility_bills()
        self.assertEqual(account.status,"disconnected")
        self.assertEqual(account.unpaid_periods,3)
        self.assertEqual(account.arrears_cents,500)
    def test_disconnected_utility_rejects_new_usage(self):
        account=self._utility_fixture(balance=100,rate=500)
        self.world.people["npc-2"].money_cents=0
        self.world.record_utility_usage("electricity-1",1000)
        for month in (2,3,4):
            self.world.clock=datetime(2026,month,1,0,0,tzinfo=timezone.utc); self.world.settle_utility_bills()
        with self.assertRaises(ValueError): self.world.record_utility_usage("electricity-1",1000)
    def test_full_utility_arrears_payment_reconnects_service(self):
        account=self._utility_fixture(balance=100,rate=500)
        self.world.people["npc-2"].money_cents=0; self.world.record_utility_usage("electricity-1",1000)
        for month in (2,3,4):
            self.world.clock=datetime(2026,month,1,0,0,tzinfo=timezone.utc); self.world.settle_utility_bills()
        self.world.people["npc-2"].money_cents=500
        self.world.pay_utility_arrears("electricity-1",500)
        self.assertEqual(account.status,"active")
        self.world.record_utility_usage("electricity-1",1000)
    def test_business_utility_provider_receives_payment(self):
        self.world.add_building(Building("utility-home","Utility Flat","residential",capacity=2))
        self.world.add_business(Business("utility-co","Utility Company","utilities",cash_cents=1000))
        account=UtilityAccount("water-1","utility-home","water","business:utility-co","npc-2",250,last_billed_month="2026-01")
        self.world.add_utility_account(account); self.world.record_utility_usage("water-1",1000)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.assertEqual(self.world.businesses["utility-co"].cash_cents,1250)
    def test_utility_bill_settlement_is_idempotent_per_month(self):
        account=self._utility_fixture(rate=100)
        self.world.record_utility_usage("electricity-1",1000)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        before=self.world.people["npc-1"].money_cents
        self.world.settle_utility_bills()
        self.assertEqual(self.world.people["npc-1"].money_cents,before)
        self.assertEqual(account.last_billed_month,"2026-02")
    def test_utility_account_survives_snapshot_round_trip(self):
        account=self._utility_fixture(rate=25); self.world.record_utility_usage("electricity-1",3000)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.utility_accounts["electricity-1"].usage_milliunits,3000)
        self.assertEqual(restored.utility_accounts["electricity-1"].last_billed_month,account.last_billed_month)
    def test_utility_schema_v14_migration(self):
        data=self.world.snapshot(); data["schema_version"]=14
        data.pop("utility_accounts",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.utility_accounts,{})
    def test_utility_account_rejects_invalid_rate_and_unknown_provider(self):
        with self.assertRaises(ValueError): UtilityAccount("bad","home","power","npc-1","npc-2",0)
        self.world.add_building(Building("utility-home","Utility Flat","residential",capacity=2))
        with self.assertRaises(ValueError): self.world.add_utility_account(UtilityAccount("bad","utility-home","power","missing","npc-2",100))

    def _appliance_fixture(self,rate=1200,is_on=False):
        self.world.add_building(Building("appliance-home","Appliance Flat","residential",capacity=2))
        account=UtilityAccount("power-meter","appliance-home","electricity","npc-1","npc-2",30)
        self.world.add_utility_account(account)
        appliance=Appliance("fridge-1","Refrigerator","appliance-home","npc-2",{"electricity":rate},is_on)
        self.world.add_appliance(appliance)
        return account,appliance
    def test_running_appliance_adds_meter_usage_each_hour(self):
        account,appliance=self._appliance_fixture(1200,True)
        self.world.advance(60)
        self.assertEqual(account.usage_milliunits,1200)
    def test_switched_off_appliance_consumes_nothing(self):
        account,appliance=self._appliance_fixture(1200,False)
        self.world.advance(60)
        self.assertEqual(account.usage_milliunits,0)
    def test_appliance_consumption_remainders_are_deterministic(self):
        account,appliance=self._appliance_fixture(1000,True)
        self.world.advance(30)
        self.assertEqual(account.usage_milliunits,500)
        self.assertEqual(appliance.usage_remainders["electricity"],0)
    def test_appliance_requires_matching_utility_meter(self):
        self.world.add_building(Building("appliance-home","Appliance Flat","residential",capacity=2))
        with self.assertRaises(ValueError):
            self.world.add_appliance(Appliance("fridge-1","Refrigerator","appliance-home","npc-1",{"electricity":1000}))
    def test_disconnected_utility_prevents_appliance_activation(self):
        account,appliance=self._appliance_fixture(1200,False)
        account.status="disconnected"
        with self.assertRaises(ValueError): self.world.set_appliance_state("fridge-1",True)
    def test_running_appliance_stops_metering_when_utility_disconnects(self):
        account,appliance=self._appliance_fixture(1200,True)
        self.world.advance(30); before=account.usage_milliunits
        account.status="disconnected"; self.world.advance(30)
        self.assertEqual(account.usage_milliunits,before)
    def test_appliance_remainders_and_state_survive_snapshot(self):
        account,appliance=self._appliance_fixture(1000,True)
        self.world.advance(1)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.appliances["fridge-1"].usage_remainders["electricity"],40)
        restored.advance(2)
        self.assertEqual(restored.utility_accounts["power-meter"].usage_milliunits,50)
    def test_appliance_rejects_invalid_consumption_rates(self):
        with self.assertRaises(ValueError): Appliance("bad","Bad","home","npc-1",{"electricity":0})
        with self.assertRaises(ValueError): Appliance("bad","Bad","home","npc-1",{"electricity":-1})
        for rates,remainders in ((None,{}),({"electricity":True},{}),({"electricity":100},None),({"electricity":100},{"water":0})):
            with self.subTest(rates=rates,remainders=remainders):
                with self.assertRaises(ValueError): Appliance("bad","Bad","home","npc-1",rates,usage_remainders=remainders)
        account,appliance=self._appliance_fixture(1200,False)
        appliance.utility_usage_milliunits_per_hour=None
        with self.assertRaises(ValueError): self.world.set_appliance_state("fridge-1",True)
        self.assertFalse(appliance.is_on)
    def test_appliance_schema_v15_migration(self):
        data=self.world.snapshot(); data["schema_version"]=15
        data.pop("appliances",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.appliances,{})

    def _household_fixture(self):
        self.world.add_person(Person("npc-3","Casey",money_cents=1000))
        self.world.add_building(Building("shared-home","Shared Home","residential",capacity=3))
        return self.world.create_household("house-1","Shared household","shared-home",["npc-1","npc-2"],"npc-1")
    def test_create_household_assigns_members_to_residence(self):
        household=self._household_fixture()
        self.assertEqual(household.member_ids,["npc-1","npc-2"])
        self.assertEqual(self.world.people["npc-1"].household_id,"house-1")
        self.assertEqual(self.world.people["npc-2"].home_id,"shared-home")
    def test_members_can_contribute_and_household_can_pay_expenses(self):
        self._household_fixture()
        self.world.contribute_to_household("npc-1","house-1",500)
        self.world.contribute_to_household("npc-2","house-1",700)
        self.world.pay_household_expense("npc-2","house-1","npc-3",1000,"shared_bill")
        self.assertEqual(self.world.households["house-1"].shared_money_cents,200)
        self.assertEqual(self.world.people["npc-3"].money_cents,2000)
    def test_only_organizer_can_withdraw_shared_funds(self):
        self._household_fixture(); self.world.contribute_to_household("npc-2","house-1",500)
        with self.assertRaises(ValueError): self.world.withdraw_from_household("npc-2","house-1",100)
        self.world.withdraw_from_household("npc-1","house-1",100)
        self.assertEqual(self.world.households["house-1"].shared_money_cents,400)
    def test_household_can_be_responsible_for_utility_bill(self):
        self._household_fixture()
        self.world.add_utility_account(UtilityAccount("house-power","shared-home","electricity","npc-3","household:house-1",100))
        self.world.contribute_to_household("npc-2","house-1",1000)
        self.world.record_utility_usage("house-power",1000)
        self.world.clock=datetime(2026,1,31,23,59,tzinfo=timezone.utc); self.world.advance(1)
        self.assertEqual(self.world.households["house-1"].shared_money_cents,900)
        self.assertEqual(self.world.people["npc-3"].money_cents,1100)
        household=self.world.households["house-1"]
        household.member_ids=[None]
        with self.assertRaises(ValueError): self.world.add_household_member("npc-1","house-1","npc-3")
        self.assertEqual(self.world.people["npc-3"].household_id,None)
    def test_household_organizer_can_add_and_remove_members(self):
        household=self._household_fixture()
        self.world.add_household_member("npc-1","house-1","npc-3")
        self.assertEqual(self.world.people["npc-3"].household_id,"house-1")
        self.world.remove_household_member("npc-1","house-1","npc-3")
        self.assertIsNone(self.world.people["npc-3"].household_id)
        self.assertEqual(self.world.people["npc-3"].home_id,"shared-home")
    def test_person_cannot_join_multiple_households(self):
        self._household_fixture()
        self.world.add_building(Building("other-home","Other Home","residential",capacity=2))
        with self.assertRaises(ValueError): self.world.create_household("house-2","Other","other-home",["npc-2"],"npc-2")
    def test_household_creation_respects_building_capacity(self):
        self.world.add_building(Building("tiny-home","Tiny Home","residential",capacity=1))
        with self.assertRaises(ValueError): self.world.create_household("house-1","Too many","tiny-home",["npc-1","npc-2"],"npc-1")
    def test_household_can_transfer_organizer_role(self):
        household=self._household_fixture()
        self.world.set_household_organizer("npc-1","house-1","npc-2")
        self.assertEqual(household.organizer_id,"npc-2")
        with self.assertRaises(ValueError): self.world.withdraw_from_household("npc-1","house-1",1)
    def test_household_survives_snapshot_round_trip(self):
        household=self._household_fixture()
        self.world.contribute_to_household("npc-1","house-1",500)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.households["house-1"],household)
        self.assertEqual(restored.people["npc-2"].household_id,"house-1")
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_household_schema_v16_migration(self):
        data=self.world.snapshot(); data["schema_version"]=16
        data.pop("households",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.households,{})

    def test_autonomous_planner_starts_eating_when_hungry(self):
        self.world.add_product(Product("meal","Meal","food","portion",300,{"hunger":25}))
        person=self.world.people["npc-1"]; person.needs["hunger"]=80; person.inventory["meal"]=1
        activity=self.world.plan_autonomous_activity("npc-1")
        self.assertEqual(activity["activity_id"],"eat")
        self.world.advance(5)
        self.assertIsNone(person.current_activity)
        self.assertEqual(person.inventory["meal"],0)
        self.assertEqual(person.needs["hunger"],55)
    def test_autonomous_planner_chooses_drink_for_thirst(self):
        self.world.add_product(Product("water","Water","drink","bottle",100,{"thirst":30}))
        person=self.world.people["npc-1"]; person.needs["hunger"]=10; person.needs["thirst"]=80; person.inventory["water"]=1
        activity=self.world.plan_autonomous_activity("npc-1")
        self.assertEqual(activity["activity_id"],"drink")
        self.world.advance(3)
        self.assertEqual(person.needs["thirst"],50)
    def test_autonomous_planner_starts_shower_at_home(self):
        self.world.add_building(Building("home","Home","residential",capacity=1))
        self.world.assign_home("npc-1","home")
        self.world.add_route_node(RouteNode("home-node","Home","residential",building_id="home"))
        person=self.world.people["npc-1"]; person.location_id="home-node"; person.needs["hygiene"]=80
        activity=self.world.plan_autonomous_activity("npc-1")
        self.assertEqual(activity["activity_id"],"shower")
        self.world.advance(10)
        self.assertEqual(person.needs["hygiene"],30)
    def test_autonomous_planner_starts_sleep_when_energy_is_low(self):
        self.world.add_building(Building("home","Home","residential",capacity=1))
        self.world.assign_home("npc-1","home")
        self.world.people["npc-1"].needs["energy"]=90
        activity=self.world.plan_autonomous_activity("npc-1")
        self.assertEqual(activity["activity_id"],"sleep")
        self.world.advance(120)
        self.assertEqual(self.world.people["npc-1"].needs["energy"],20)
    def test_autonomous_planner_does_not_interrupt_travel(self):
        self.world.people["npc-1"].active_journey={"remaining_minutes":2}
        self.world.people["npc-1"].needs["hunger"]=90
        self.world.add_product(Product("meal","Meal","food","portion",300,{"hunger":25}))
        self.world.people["npc-1"].inventory["meal"]=1
        self.assertIsNone(self.world.plan_autonomous_activity("npc-1"))
    def test_autonomous_planner_does_not_interrupt_active_work(self):
        self.world.add_job(Job("job-1","Worker","Shop",1000))
        self.world.hire("npc-1","job-1")
        task=self.world.create_work_task("npc-1","job-1",60); self.world.accept_work_task(task.task_id); self.world.start_work_task(task.task_id)
        self.world.people["npc-1"].needs["hunger"]=90
        self.world.add_product(Product("meal","Meal","food","portion",300,{"hunger":25}))
        self.world.people["npc-1"].inventory["meal"]=1
        self.assertIsNone(self.world.plan_autonomous_activity("npc-1"))
    def test_current_activity_survives_snapshot_and_completes(self):
        self.world.add_building(Building("home","Home","residential",capacity=1))
        self.world.assign_home("npc-1","home")
        self.world.start_activity("npc-1","rest",5,{"energy":20})
        self.world.advance(2)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.people["npc-1"].current_activity["remaining_minutes"],3)
        restored.advance(3)
        self.assertIsNone(restored.people["npc-1"].current_activity)
        self.assertEqual(restored.people["npc-1"].needs["energy"],0)
    def test_social_activity_uses_co_located_household_member(self):
        self.world.add_building(Building("home","Home","residential",capacity=2))
        self.world.create_household("house","Household","home",["npc-1","npc-2"],"npc-1")
        self.world.add_route_node(RouteNode("home-node","Home","residential",building_id="home"))
        self.world.people["npc-1"].location_id="home-node"; self.world.people["npc-2"].location_id="home-node"
        self.world.people["npc-1"].needs["social"]=90
        activity=self.world.plan_autonomous_activity("npc-1")
        self.assertEqual(activity["activity_id"],"socialize")
        self.assertEqual(activity["target_person_id"],"npc-2")
        self.world.advance(15)
        self.assertEqual(self.world.people["npc-1"].needs["social"],65)
    def test_social_activity_rejects_missing_self_and_non_household_targets(self):
        self._household_fixture()
        self.world.add_route_node(RouteNode("social-home","Home",building_id="shared-home"))
        self.world.people["npc-1"].location_id="social-home"
        self.world.people["npc-2"].location_id="social-home"
        self.world.people["npc-3"].location_id="social-home"

        with self.assertRaises(ValueError):
            self.world.start_activity("npc-1","socialize",15,{"social":25})
        with self.assertRaises(ValueError):
            self.world.start_activity("npc-1","socialize",15,{"social":25},target_person_id="npc-1")
        with self.assertRaises(ValueError):
            self.world.start_activity("npc-1","socialize",15,{"social":25},target_person_id="npc-3")

    def test_social_activity_rejects_household_member_at_another_location(self):
        self._household_fixture()
        self.world.add_route_node(RouteNode("social-home","Home",building_id="shared-home"))
        self.world.add_route_node(RouteNode("social-street","Street"))
        self.world.people["npc-1"].location_id="social-home"
        self.world.people["npc-2"].location_id="social-street"

        with self.assertRaisesRegex(ValueError,"co-located"):
            self.world.start_activity("npc-1","socialize",15,{"social":25},target_person_id="npc-2")

    def test_autonomous_planner_does_not_eat_without_owned_food(self):
        person=self.world.people["npc-1"]; person.needs["hunger"]=90
        self.assertIsNone(self.world.plan_autonomous_activity("npc-1"))
    def test_person_cannot_shower_away_from_home(self):
        with self.assertRaises(ValueError): self.world.start_activity("npc-1","shower",10,{"hygiene":50})
    def test_autonomous_activity_schema_v17_migration(self):
        data=self.world.snapshot(); data["schema_version"]=17
        restored=World.from_json(json.dumps(data))
        self.assertIsNone(restored.people["npc-1"].current_activity)

    def test_in_person_greeting_builds_asymmetric_familiarity(self):
        self.world.people["npc-1"].location_id="same-place"; self.world.people["npc-2"].location_id="same-place"
        result=self.world.social_interaction("npc-1","npc-2","greet")
        self.assertTrue(result["accepted"])
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","familiarity"),2)
        self.assertEqual(self.world.relationship_value("npc-2","npc-1","familiarity"),1)
    def test_in_person_interaction_requires_shared_location(self):
        with self.assertRaises(ValueError): self.world.social_interaction("npc-1","npc-2","small_talk")
    def test_phone_and_online_interactions_work_remotely(self):
        result=self.world.social_interaction("npc-1","npc-2","small_talk",channel="phone")
        self.assertTrue(result["accepted"])
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","familiarity"),4)
    def test_compliment_improves_affection_and_reduces_social_need(self):
        self.world.people["npc-1"].location_id="same"; self.world.people["npc-2"].location_id="same"
        before=self.world.people["npc-1"].needs["social"]
        self.world.social_interaction("npc-1","npc-2","compliment")
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","affection"),3)
        self.assertLess(self.world.people["npc-1"].needs["social"],before)
    def test_offer_help_builds_trust_and_respect(self):
        result=self.world.social_interaction("npc-1","npc-2","offer_help",channel="online")
        self.assertTrue(result["accepted"])
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","trust"),54)
        self.assertEqual(self.world.relationship_value("npc-2","npc-1","trust"),55)
    def test_argument_reduces_trust_and_increases_stress(self):
        before=self.world.people["npc-1"].needs["stress"]
        self.world.social_interaction("npc-1","npc-2","argue",channel="phone")
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","trust"),45)
        self.assertEqual(self.world.relationship_value("npc-2","npc-1","trust"),43)
        self.assertEqual(self.world.people["npc-1"].needs["stress"],min(100,before+8))
    def test_apology_requires_minimum_target_trust(self):
        self.world.set_relationship("npc-2","npc-1","trust",10)
        result=self.world.social_interaction("npc-1","npc-2","apologize",channel="online")
        self.assertFalse(result["accepted"])
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","trust"),50)
        self.assertEqual(self.world.relationship_value("npc-2","npc-1","trust"),9)
    def test_apology_is_accepted_when_target_trust_is_sufficient(self):
        self.world.set_relationship("npc-2","npc-1","trust",40)
        result=self.world.social_interaction("npc-1","npc-2","apologize",channel="online")
        self.assertTrue(result["accepted"])
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","trust"),53)
    def test_favor_request_uses_reciprocal_trust(self):
        self.world.set_relationship("npc-2","npc-1","trust",20)
        result=self.world.social_interaction("npc-1","npc-2","ask_favor",channel="phone")
        self.assertFalse(result["accepted"])
        self.world.set_relationship("npc-2","npc-1","trust",70)
        result=self.world.social_interaction("npc-1","npc-2","ask_favor",channel="phone")
        self.assertTrue(result["accepted"])
    def test_argument_changes_both_directions_asymmetrically(self):
        self.world.set_relationship("npc-2","npc-1","trust",80)
        self.world.social_interaction("npc-1","npc-2","argue",channel="online")
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","trust"),45)
        self.assertEqual(self.world.relationship_value("npc-2","npc-1","trust"),73)
    def test_social_interaction_options_use_the_same_reciprocal_trust_preconditions(self):
        actor=self.world.people["npc-1"]; target=self.world.people["npc-2"]
        options=self.world.social_interaction_options("npc-1","npc-2","in_person")
        self.assertFalse(options["co_located"])
        self.assertFalse(next(item for item in options["options"] if item["action_id"]=="greet")["available"])
        actor.location_id=target.location_id="same-place"
        self.world.set_relationship("npc-2","npc-1","trust",10)
        options=self.world.social_interaction_options("npc-1","npc-2","in_person")
        apology=next(item for item in options["options"] if item["action_id"]=="apologize")
        self.assertFalse(apology["available"])
        self.assertEqual(apology["reason"],"trust_required")
        self.assertEqual(apology["required_trust"],20)
        self.assertEqual(apology["current_target_trust"],10)
        self.world.set_relationship("npc-2","npc-1","trust",35)
        options=self.world.social_interaction_options("npc-1","npc-2","in_person")
        self.assertTrue(next(item for item in options["options"] if item["action_id"]=="apologize")["available"])

    def test_social_interaction_rejects_unknown_action_and_channel(self):
        with self.assertRaises(ValueError): self.world.social_interaction("npc-1","npc-2","unknown",channel="online")
        with self.assertRaises(ValueError): self.world.social_interaction("npc-1","npc-2","greet",channel="carrier_pigeon")
    def test_social_interaction_rejects_self_target(self):
        with self.assertRaises(ValueError): self.world.social_interaction("npc-1","npc-1","greet",channel="online")

    def test_age_years_respects_birthday_boundary(self):
        self.world.add_person(Person("child","Child",birth_date="2012-06-02"))
        self.assertEqual(self.world.age_years("child"),13)
        self.world.clock=datetime(2026,6,2,0,0,tzinfo=timezone.utc)
        self.assertEqual(self.world.age_years("child"),14)
    def test_person_life_stage_is_set_at_creation(self):
        self.world.add_person(Person("child","Child",birth_date="2015-01-01"))
        self.world.add_person(Person("elder","Elder",birth_date="1950-01-01"))
        self.assertEqual(self.world.people["child"].life_stage,"child")
        self.assertEqual(self.world.people["elder"].life_stage,"elder")
    def test_life_stage_changes_on_birthday_tick(self):
        self.world.add_person(Person("child","Child",birth_date="2013-01-02"))
        self.assertEqual(self.world.people["child"].life_stage,"child")
        self.world.clock=datetime(2026,1,1,23,59,tzinfo=timezone.utc)
        self.world.advance(1)
        self.assertEqual(self.world.people["child"].life_stage,"teen")
        self.assertTrue(any(e.kind=="life_stage.changed" for e in self.world.events))
    def test_parent_link_requires_adult_age_gap(self):
        self.world.add_person(Person("parent","Parent",birth_date="1980-01-01"))
        self.world.add_person(Person("child","Child",birth_date="2010-01-01"))
        link=self.world.add_family_link("parent","child","parent")
        self.assertEqual(link.relation_type,"parent")
    def test_parent_link_rejects_insufficient_age_difference(self):
        self.world.add_person(Person("parent","Parent",birth_date="2000-01-01"))
        self.world.add_person(Person("child","Child",birth_date="2010-01-01"))
        with self.assertRaises(ValueError): self.world.add_family_link("parent","child","parent")
    def test_partner_and_spouse_links_require_adults(self):
        self.world.add_person(Person("teen","Teen",birth_date="2010-01-01"))
        with self.assertRaises(ValueError): self.world.add_family_link("npc-1","teen","partner")
        self.world.add_family_link("npc-1","npc-2","spouse")
    def test_guardian_must_be_an_adult(self):
        self.world.add_person(Person("child","Child",birth_date="2012-01-01"))
        with self.assertRaises(ValueError): self.world.add_family_link("child","npc-2","guardian")
    def test_family_structure_supports_chosen_and_adoptive_links(self):
        self.world.add_person(Person("parent","Parent",birth_date="1980-01-01"))
        self.world.add_person(Person("child","Child",birth_date="2010-01-01"))
        self.world.add_family_link("parent","child","adoptive_parent")
        self.world.add_family_link("npc-1","parent","chosen_family")
        self.assertEqual(len(self.world.get_family_links("child")),1)
    def test_family_link_can_be_ended_by_a_participant(self):
        link=self.world.add_family_link("npc-1","npc-2","sibling")
        self.assertTrue(self.world.remove_family_link("npc-2",link.link_id))
        self.assertFalse(self.world.get_family_links("npc-1"))
        self.assertEqual(len(self.world.get_family_links("npc-1",active_only=False)),1)
    def test_family_links_survive_snapshot_round_trip(self):
        link=self.world.add_family_link("npc-1","npc-2","sibling")
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.family_links[link.link_id],link)
        self.assertEqual(restored.snapshot(),self.world.snapshot())
        for timestamp in ("not-a-date","2026-01-01T00:00:00",None):
            with self.subTest(timestamp=timestamp):
                with self.assertRaises(ValueError): FamilyLink("bad","npc-1","npc-2","sibling",timestamp)
        link.active="yes"
        with self.assertRaises(ValueError): self.world.remove_family_link("npc-1",link.link_id)
    def test_family_link_schema_v18_migration(self):
        data=self.world.snapshot(); data["schema_version"]=18
        data.pop("family_links",None); data["counters"].pop("family_link",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.family_links,{})
    def test_invalid_family_relation_type_is_rejected(self):
        with self.assertRaises(ValueError): self.world.add_family_link("npc-1","npc-2","roommate")
    def test_family_link_counter_survives_snapshot_and_stays_unique(self):
        first=self.world.add_family_link("npc-1","npc-2","sibling")
        restored=World.from_json(self.world.to_json())
        second=restored.add_family_link("npc-1","npc-2","chosen_family")
        self.assertNotEqual(first.link_id,second.link_id)
        self.assertEqual(second.link_id,"family-link-000002")
    def _adult_consent_fixture(self):
        self.world.add_route_node(RouteNode("same-place","Same place"))
        self.world.people["npc-1"].location_id="same-place"
        self.world.people["npc-2"].location_id="same-place"
    def test_minors_cannot_request_consent_for_intimate_interactions(self):
        self.world.add_person(Person("teen","Teen",birth_date="2010-01-01",location_id="same-place"))
        self.world.people["npc-1"].location_id="same-place"
        with self.assertRaises(ValueError): self.world.request_consent("npc-1","teen","kiss")
    def test_adult_consent_request_starts_pending(self):
        self._adult_consent_fixture()
        request=self.world.request_consent("npc-1","npc-2","kiss")
        self.assertEqual(request.status,"pending")
        self.assertEqual(request.interaction_type,"kiss")
    def test_only_recipient_can_respond_to_consent(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2")
        with self.assertRaises(ValueError): self.world.respond_to_consent("npc-1",request.request_id,True)
    def test_accepted_consent_can_be_completed_once(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2","kiss")
        self.world.respond_to_consent("npc-2",request.request_id,True)
        self.assertEqual(self.world.complete_consensual_interaction("npc-1",request.request_id),"completed")
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","affection"),5)
        with self.assertRaises(ValueError): self.world.complete_consensual_interaction("npc-1",request.request_id)
    def test_declined_consent_cannot_be_completed(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2")
        self.world.respond_to_consent("npc-2",request.request_id,False)
        with self.assertRaises(ValueError): self.world.complete_consensual_interaction("npc-1",request.request_id)
    def test_consent_request_expires_after_thirty_simulated_minutes(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2")
        self.world.advance(30)
        self.assertEqual(request.status,"expired")
        with self.assertRaises(ValueError): self.world.respond_to_consent("npc-2",request.request_id,True)
    def test_consent_can_be_withdrawn_by_either_participant(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2")
        self.world.respond_to_consent("npc-2",request.request_id,True)
        self.assertEqual(self.world.withdraw_consent("npc-1",request.request_id),"withdrawn")
        with self.assertRaises(ValueError): self.world.complete_consensual_interaction("npc-1",request.request_id)
    def test_physical_affection_requires_in_person_channel_and_co_location(self):
        with self.assertRaises(ValueError): self.world.request_consent("npc-1","npc-2","kiss",channel="online")
        self.world.people["npc-1"].location_id="one"; self.world.people["npc-2"].location_id="two"
        with self.assertRaises(ValueError): self.world.request_consent("npc-1","npc-2","intimate_contact",channel="in_person")
    def test_remote_affection_request_can_use_online_channel(self):
        request=self.world.request_consent("npc-1","npc-2","affection",channel="online")
        self.world.respond_to_consent("npc-2",request.request_id,True)
        self.assertEqual(self.world.complete_consensual_interaction("npc-1",request.request_id),"completed")
    def test_consent_request_survives_snapshot_round_trip(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2")
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.consent_requests[request.request_id].status,"pending")
        self.assertEqual(restored._consent_counter,1)
        for channel in (None,"invalid"):
            with self.subTest(channel=channel):
                with self.assertRaises(ValueError): ConsentRequest("bad","npc-1","npc-2","affection",channel,"2026-01-01T08:00:00+00:00","2026-01-01T08:30:00+00:00")
        request.expires_at="invalid"
        with self.assertRaises(ValueError): self.world.respond_to_consent("npc-2",request.request_id,True)
        self.assertEqual(request.status,"pending")
    def test_consent_does_not_force_romantic_relationship_label(self):
        self._adult_consent_fixture(); request=self.world.request_consent("npc-1","npc-2","affection")
        self.world.respond_to_consent("npc-2",request.request_id,True)
        self.world.complete_consensual_interaction("npc-1",request.request_id)
        self.assertEqual(self.world.relationship_value("npc-1","npc-2","romance"),0)
    def test_consent_schema_v19_migration(self):
        data=self.world.snapshot(); data["schema_version"]=19
        data.pop("consent_requests",None); data["counters"].pop("consent",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.consent_requests,{})

    def _secured_door(self,security=70,access="private",witnesses=0):
        self.world.add_route_node(RouteNode("door-location","Door location"))
        self.world.people["npc-1"].location_id="door-location"
        for index in range(witnesses):
            pid=f"witness-{index}"
            self.world.add_person(Person(pid,f"Witness {index}"))
            self.world.people[pid].location_id="door-location"
        door=Interactable("private-door","Private door","door",access,owner_id="npc-2",security_level=security,location_id="door-location")
        self.world.add_interactable(door)
        return door
    def test_unauthorized_access_without_security_or_witnesses_goes_unnoticed(self):
        self._secured_door(security=0)
        result=self.world.attempt_access("npc-1","private-door")
        self.assertFalse(result["success"]); self.assertFalse(result["detected"])
        self.assertEqual(self.world.legal_incidents,{})
    def test_high_security_detects_unauthorized_entry_and_creates_incident(self):
        self._secured_door(security=70)
        result=self.world.attempt_access("npc-1","private-door")
        self.assertTrue(result["detected"])
        self.assertEqual(result["fine_cents"],1200)
        self.assertEqual(len(self.world.legal_incidents),1)
    def test_nearby_witnesses_can_detect_low_security_trespass(self):
        self._secured_door(security=0,witnesses=2)
        result=self.world.attempt_access("npc-1","private-door")
        self.assertTrue(result["detected"])
        incident=self.world.legal_incidents[result["incident_id"]]
        self.assertEqual(len(incident.witness_ids),2)
    def test_restricted_access_has_higher_abstract_fine(self):
        self._secured_door(security=50,access="restricted")
        result=self.world.attempt_access("npc-1","private-door")
        self.assertEqual(result["fine_cents"],1500)
        self.assertEqual(self.world.legal_incidents[result["incident_id"]].incident_type,"unauthorized_entry")
    def test_public_interaction_does_not_create_legal_incident(self):
        self.world.add_route_node(RouteNode("public-place","Public place"))
        self.world.people["npc-1"].location_id="public-place"
        self.world.add_interactable(Interactable("public-door","Public door","door",location_id="public-place"))
        result=self.world.attempt_access("npc-1","public-door")
        self.assertTrue(result["success"])
        self.assertEqual(self.world.legal_incidents,{})
    def test_owner_can_access_private_interactable(self):
        self._secured_door(security=90)
        self.world.people["npc-2"].location_id="door-location"
        result=self.world.attempt_access("npc-2","private-door")
        self.assertTrue(result["success"])
        self.assertEqual(self.world.legal_incidents,{})
    def test_person_can_pay_legal_fine_once(self):
        self._secured_door(security=70)
        result=self.world.attempt_access("npc-1","private-door")
        before=self.world.people["npc-1"].money_cents
        self.world.pay_legal_fine("npc-1",result["incident_id"])
        self.assertEqual(self.world.people["npc-1"].money_cents,before-result["fine_cents"])
        self.assertEqual(self.world.legal_incidents[result["incident_id"]].status,"paid")
        with self.assertRaises(ValueError): self.world.pay_legal_fine("npc-1",result["incident_id"])
    def test_insufficient_funds_do_not_mark_legal_fine_paid(self):
        self._secured_door(security=70)
        result=self.world.attempt_access("npc-1","private-door")
        self.world.people["npc-1"].money_cents=0
        with self.assertRaises(ValueError): self.world.pay_legal_fine("npc-1",result["incident_id"])
        self.assertEqual(self.world.legal_incidents[result["incident_id"]].status,"open")
    def test_legal_incident_survives_snapshot_round_trip(self):
        self._secured_door(security=70)
        result=self.world.attempt_access("npc-1","private-door")
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.legal_incidents[result["incident_id"]].fine_cents,1200)
        self.assertEqual(restored._legal_incident_counter,1)
        incident=self.world.legal_incidents[result["incident_id"]]
        for invalid_severity in (True,1.5,0,3):
            with self.subTest(severity=invalid_severity):
                with self.assertRaises(ValueError):
                    LegalIncident("bad-severity","npc-1","door","trespass",invalid_severity,100,[],"2026-01-01T08:00:00+00:00")
        for invalid_witnesses in (None,["npc-2","npc-2"],[""],[1]):
            with self.subTest(witnesses=invalid_witnesses):
                with self.assertRaises(ValueError):
                    LegalIncident("bad-witness","npc-1","door","trespass",1,100,invalid_witnesses,"2026-01-01T08:00:00+00:00")
        incident.fine_cents=True
        balance=self.world.people["npc-1"].money_cents
        with self.assertRaises(ValueError):
            self.world.pay_legal_fine("npc-1",incident.incident_id)
        self.assertEqual(self.world.people["npc-1"].money_cents,balance)
        self.assertEqual(incident.status,"open")
    def test_legal_incident_schema_v20_migration(self):
        data=self.world.snapshot(); data["schema_version"]=20
        data.pop("legal_incidents",None); data["counters"].pop("legal_incident",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.legal_incidents,{})
    def test_interactable_security_level_is_bounded(self):
        with self.assertRaises(ValueError): Interactable("bad","Bad","door",security_level=101)
        with self.assertRaises(ValueError): Interactable("bad","Bad","door",security_level=-1)
    def test_access_attempt_requires_physical_location(self):
        self._secured_door(security=70)
        self.world.people["npc-1"].location_id=None
        with self.assertRaises(ValueError): self.world.attempt_access("npc-1","private-door")


    def _vehicle_fixture(self,fuel=10000,owner="npc-1",drivers=None):
        self.world.add_route_node(RouteNode("vehicle-home","Home"))
        self.world.add_route_node(RouteNode("vehicle-destination","Destination"))
        self.world.add_route_edge(RouteEdge("vehicle-road","vehicle-home","vehicle-destination",10000,10,["car"]))
        self.world.people["npc-1"].location_id="vehicle-home"
        vehicle=Vehicle("car-1","Compact Car","car",owner,"vehicle-home",50000,fuel,100,permitted_driver_ids=drivers or [])
        self.world.add_vehicle(vehicle)
        return vehicle
    def test_vehicle_travel_moves_driver_and_consumes_fuel(self):
        vehicle=self._vehicle_fixture(fuel=10000)
        route=self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
        self.assertEqual(route["fuel_used_ml"],1000)
        self.assertEqual(vehicle.fuel_ml,9000)
        self.assertEqual(vehicle.location_id,"vehicle-destination")
        self.assertEqual(self.world.people["npc-1"].location_id,"vehicle-destination")
    def test_vehicle_rejects_insufficient_fuel(self):
        self._vehicle_fixture(fuel=500)
        with self.assertRaises(ValueError): self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
    def test_only_owner_or_permitted_driver_can_drive(self):
        self._vehicle_fixture(owner="npc-2")
        self.world.people["npc-1"].location_id="vehicle-home"
        with self.assertRaises(ValueError): self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
    def test_permitted_driver_can_use_vehicle(self):
        vehicle=self._vehicle_fixture(owner="npc-2",drivers=["npc-1"])
        result=self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
        self.assertEqual(result["fuel_used_ml"],1000)
    def test_household_owned_vehicle_is_available_to_members(self):
        self.world.add_building(Building("home","Home","residential",capacity=2))
        self.world.create_household("house","Household","home",["npc-1","npc-2"],"npc-1")
        self.world.add_route_node(RouteNode("vehicle-home","Home"))
        self.world.add_route_node(RouteNode("vehicle-destination","Destination"))
        self.world.add_route_edge(RouteEdge("vehicle-road","vehicle-home","vehicle-destination",10000,10,["car"]))
        self.world.people["npc-2"].location_id="vehicle-home"
        vehicle=Vehicle("car-1","Shared Car","car","household:house","vehicle-home",50000,10000,100)
        self.world.add_vehicle(vehicle)
        self.world.drive_vehicle("npc-2","car-1","vehicle-destination")
        self.assertEqual(vehicle.location_id,"vehicle-destination")
    def test_vehicle_refueling_charges_driver_and_credits_provider(self):
        vehicle=self._vehicle_fixture(fuel=10000)
        self.world.add_business(Business("fuel-station","Fuel Station","fuel",cash_cents=1000))
        before=self.world.people["npc-1"].money_cents
        self.world.refuel_vehicle("npc-1","car-1",5000,"business:fuel-station",200)
        self.assertEqual(vehicle.fuel_ml,15000)
        self.assertEqual(self.world.people["npc-1"].money_cents,before-1000)
        self.assertEqual(self.world.businesses["fuel-station"].cash_cents,2000)
    def test_vehicle_cannot_be_refueled_above_tank_capacity(self):
        self._vehicle_fixture(fuel=49000)
        with self.assertRaises(ValueError): self.world.refuel_vehicle("npc-1","car-1",2000,"treasury",100)
    def test_vehicle_requires_a_car_route(self):
        self.world.add_route_node(RouteNode("vehicle-home","Home"))
        self.world.add_route_node(RouteNode("vehicle-destination","Destination"))
        self.world.people["npc-1"].location_id="vehicle-home"
        self.world.add_vehicle(Vehicle("car-1","Car","car","npc-1","vehicle-home",50000,10000,100))
        with self.assertRaises(ValueError): self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
    def test_vehicle_state_survives_snapshot_round_trip(self):
        vehicle=self._vehicle_fixture(fuel=12000,drivers=["npc-2"])
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.vehicles["car-1"],vehicle)
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_vehicle_schema_v21_migration(self):
        data=self.world.snapshot(); data["schema_version"]=21
        data.pop("vehicles",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.vehicles,{})
    def test_vehicle_rejects_invalid_fuel_and_condition(self):
        with self.assertRaises(ValueError): Vehicle("bad","Bad","car","npc-1","somewhere",1000,2000,100)
        with self.assertRaises(ValueError): Vehicle("bad","Bad","car","npc-1","somewhere",1000,500,100,condition=101)
        for drivers in (None,[None],["npc-1","npc-1"]):
            with self.subTest(drivers=drivers):
                with self.assertRaises(ValueError): Vehicle("bad","Bad","car","npc-1","somewhere",1000,500,100,permitted_driver_ids=drivers)
        vehicle=self._vehicle_fixture(fuel=10000)
        before_balance=self.world.people["npc-1"].money_cents
        event_count=len(self.world.events)
        vehicle.permitted_driver_ids=None
        with self.assertRaises(ValueError): self.world.refuel_vehicle("npc-1","car-1",1000,"treasury",100)
        self.assertEqual(self.world.people["npc-1"].money_cents,before_balance)
        self.assertEqual(len(self.world.events),event_count)
    def test_driver_must_be_at_vehicle_location(self):
        self._vehicle_fixture()
        self.world.people["npc-1"].location_id="vehicle-destination"
        with self.assertRaises(ValueError): self.world.drive_vehicle("npc-1","car-1","vehicle-home")
    def test_vehicle_with_zero_condition_cannot_drive(self):
        vehicle=self._vehicle_fixture()
        vehicle.condition=0
        with self.assertRaises(ValueError): self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
    def test_weather_changes_vehicle_travel_time_but_not_distance_fuel(self):
        self.world.add_route_node(RouteNode("vehicle-home","Home",region_id="storm"))
        self.world.add_route_node(RouteNode("vehicle-destination","Destination",region_id="storm"))
        self.world.add_route_edge(RouteEdge("vehicle-road","vehicle-home","vehicle-destination",10000,10,["car"]))
        self.world.people["npc-1"].location_id="vehicle-home"
        vehicle=Vehicle("car-1","Car","car","npc-1","vehicle-home",50000,10000,100)
        self.world.add_vehicle(vehicle)
        self.world.set_weather(WeatherState("storm","fog",10,0,20,200))
        result=self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
        self.assertGreater(result["minutes"],10)
        self.assertEqual(result["fuel_used_ml"],1000)

    def test_driver_does_not_start_personal_activity_while_in_vehicle(self):
        self._vehicle_fixture()
        person=self.world.people["npc-1"]
        self.world.add_product(Product("meal","Meal","food","portion",300,{"hunger":25}))
        person.needs["hunger"]=90; person.inventory["meal"]=1
        person.active_vehicle_id="car-1"
        self.assertIsNone(self.world.plan_autonomous_activity("npc-1"))
        with self.assertRaises(ValueError): self.world.start_activity("npc-1","eat",5,product_id="meal")

    def _closure_graph(self):
        for node_id in ("close-a","close-b","close-c"): self.world.add_route_node(RouteNode(node_id,node_id))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        self.world.add_route_edge(RouteEdge("close-bc","close-b","close-c",500,5,["walk"]))
        self.world.add_route_edge(RouteEdge("close-ac","close-a","close-c",3000,20,["walk"]))
    def test_closed_route_is_excluded_and_planner_uses_detour(self):
        self._closure_graph()
        self.world.close_route("close-ab","roadworks")
        route=self.world.find_route("close-a","close-c","walk")
        self.assertEqual(route["nodes"],["close-a","close-c"])
        self.assertEqual(route["minutes"],20)
    def test_closed_route_with_no_alternative_is_unreachable(self):
        self.world.add_route_node(RouteNode("close-a","A")); self.world.add_route_node(RouteNode("close-b","B"))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        self.world.close_route("close-ab","flooding")
        with self.assertRaises(ValueError): self.world.find_route("close-a","close-b","walk")
    def test_temporary_route_closure_reopens_at_scheduled_time(self):
        self.world.add_route_node(RouteNode("close-a","A")); self.world.add_route_node(RouteNode("close-b","B"))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        self.world.close_route("close-ab","temporary incident",duration_minutes=5)
        self.world.advance(4); self.assertTrue(self.world.route_edges["close-ab"].closed)
        self.world.advance(1); self.assertFalse(self.world.route_edges["close-ab"].closed)
        self.assertEqual(self.world.find_route("close-a","close-b")["minutes"],5)
    def test_permanent_route_closure_requires_manual_reopening(self):
        self.world.add_route_node(RouteNode("close-a","A")); self.world.add_route_node(RouteNode("close-b","B"))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        self.world.close_route("close-ab","long-term works")
        self.world.advance(100)
        self.assertTrue(self.world.route_edges["close-ab"].closed)
        self.assertTrue(self.world.reopen_route("close-ab"))
        self.assertFalse(self.world.route_edges["close-ab"].closed)
    def test_route_closure_survives_snapshot_round_trip(self):
        self.world.add_route_node(RouteNode("close-a","A")); self.world.add_route_node(RouteNode("close-b","B"))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        self.world.close_route("close-ab","maintenance",duration_minutes=20)
        restored=World.from_json(self.world.to_json())
        self.assertTrue(restored.route_edges["close-ab"].closed)
        restored.advance(20)
        self.assertFalse(restored.route_edges["close-ab"].closed)
    def test_route_closure_rejects_invalid_reason_and_duration(self):
        self.world.add_route_node(RouteNode("close-a","A")); self.world.add_route_node(RouteNode("close-b","B"))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        with self.assertRaises(ValueError): self.world.close_route("close-ab","")
        with self.assertRaises(ValueError): self.world.close_route("close-ab","works",duration_minutes=0)
    def test_reopening_already_open_route_is_idempotent(self):
        self.world.add_route_node(RouteNode("close-a","A")); self.world.add_route_node(RouteNode("close-b","B"))
        self.world.add_route_edge(RouteEdge("close-ab","close-a","close-b",500,5,["walk"]))
        self.assertFalse(self.world.reopen_route("close-ab"))
    def test_route_closure_schema_v22_migration(self):
        data=self.world.snapshot(); data["schema_version"]=22
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.route_edges,{})

    def test_vehicle_odometer_increases_with_distance(self):
        vehicle=self._vehicle_fixture()
        self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
        self.assertEqual(vehicle.odometer_m,10000)
    def test_vehicle_condition_wear_accumulates_over_multiple_trips(self):
        self.world.add_route_node(RouteNode("vehicle-home","Home"))
        self.world.add_route_node(RouteNode("vehicle-destination","Destination"))
        self.world.add_route_edge(RouteEdge("vehicle-road","vehicle-home","vehicle-destination",50000,20,["car"]))
        self.world.people["npc-1"].location_id="vehicle-home"
        vehicle=Vehicle("car-1","Car","car","npc-1","vehicle-home",50000,50000,100)
        self.world.add_vehicle(vehicle)
        self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
        self.assertEqual(vehicle.condition,100)
        self.world.drive_vehicle("npc-1","car-1","vehicle-home")
        self.assertEqual(vehicle.condition,99)
        self.assertEqual(vehicle.odometer_m,100000)
    def test_vehicle_repair_restores_condition_and_pays_provider(self):
        vehicle=self._vehicle_fixture()
        vehicle.condition=80
        self.world.add_business(Business("garage","Garage","repair",cash_cents=1000))
        before=self.world.people["npc-1"].money_cents
        self.world.repair_vehicle("npc-1","car-1",10,"business:garage",50)
        self.assertEqual(vehicle.condition,90)
        self.assertEqual(self.world.people["npc-1"].money_cents,before-500)
        self.assertEqual(self.world.businesses["garage"].cash_cents,1500)
    def test_vehicle_repair_rejects_restoration_above_maximum(self):
        vehicle=self._vehicle_fixture()
        with self.assertRaises(ValueError): self.world.repair_vehicle("npc-1","car-1",1,"treasury",100)
    def test_vehicle_repair_requires_authorized_person(self):
        self._vehicle_fixture(owner="npc-2")
        with self.assertRaises(ValueError): self.world.repair_vehicle("npc-1","car-1",10,"treasury",100)
    def test_vehicle_odometer_and_wear_remainder_survive_snapshot(self):
        self.world.add_route_node(RouteNode("vehicle-home","Home"))
        self.world.add_route_node(RouteNode("vehicle-destination","Destination"))
        self.world.add_route_edge(RouteEdge("vehicle-road","vehicle-home","vehicle-destination",50000,20,["car"]))
        self.world.people["npc-1"].location_id="vehicle-home"
        vehicle=Vehicle("car-1","Car","car","npc-1","vehicle-home",50000,50000,100)
        self.world.add_vehicle(vehicle)
        self.world.drive_vehicle("npc-1","car-1","vehicle-destination")
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.vehicles["car-1"].odometer_m,50000)
        self.assertEqual(restored.vehicles["car-1"].wear_remainder_m,50000)

    def _traffic_edge(self,profile=None):
        self.world.add_route_node(RouteNode("traffic-a","Traffic A"))
        self.world.add_route_node(RouteNode("traffic-b","Traffic B"))
        edge=RouteEdge("traffic-road","traffic-a","traffic-b",5000,10,["walk","car"],traffic_by_hour_permille=profile or {})
        self.world.add_route_edge(edge)
        return edge
    def test_car_route_time_increases_during_configured_rush_hour(self):
        self._traffic_edge({"8":2000})
        self.world.clock=self.world.clock.replace(hour=8)
        self.assertEqual(self.world.find_route("traffic-a","traffic-b","car")["minutes"],20)
    def test_traffic_profile_does_not_change_pedestrian_route_time(self):
        self._traffic_edge({"8":2500})
        self.world.clock=self.world.clock.replace(hour=8)
        self.assertEqual(self.world.find_route("traffic-a","traffic-b","walk")["minutes"],10)
    def test_traffic_changes_by_hour(self):
        self._traffic_edge({"8":2000,"17":3000})
        self.world.clock=self.world.clock.replace(hour=8)
        morning=self.world.find_route("traffic-a","traffic-b","car")["minutes"]
        self.world.clock=self.world.clock.replace(hour=17)
        evening=self.world.find_route("traffic-a","traffic-b","car")["minutes"]
        self.world.clock=self.world.clock.replace(hour=3)
        night=self.world.find_route("traffic-a","traffic-b","car")["minutes"]
        self.assertEqual((morning,evening,night),(20,30,10))
    def test_traffic_and_weather_factors_compose(self):
        self._traffic_edge({"8":2000})
        self.world.add_route_node(RouteNode("traffic-region-a","A",region_id="traffic-weather"))
        self.world.add_route_node(RouteNode("traffic-region-b","B",region_id="traffic-weather"))
        self.world.route_edges["traffic-road"].start_id="traffic-region-a"
        self.world.route_edges["traffic-road"].end_id="traffic-region-b"
        self.world.set_weather(WeatherState("traffic-weather","snow",0,2,5,5000))
        self.world.clock=self.world.clock.replace(hour=8)
        self.assertEqual(self.world.find_route("traffic-region-a","traffic-region-b","car")["minutes"],26)
    def test_traffic_profile_defaults_to_free_flow(self):
        self._traffic_edge()
        self.world.clock=self.world.clock.replace(hour=8)
        self.assertEqual(self.world.find_route("traffic-a","traffic-b","car")["minutes"],10)
    def test_traffic_profile_survives_snapshot_round_trip(self):
        self._traffic_edge({"7":1800,"8":2400,"17":2100})
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.route_edges["traffic-road"].traffic_by_hour_permille,{"7":1800,"8":2400,"17":2100})
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_traffic_profile_schema_v24_migration(self):
        self._traffic_edge()
        data=self.world.snapshot(); data["schema_version"]=24
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.SCHEMA_VERSION,28)
        self.assertEqual(restored.route_edges["traffic-road"].traffic_by_hour_permille,{})
    def test_traffic_profile_rejects_invalid_hours_and_factors(self):
        with self.assertRaises(ValueError): RouteEdge("bad","a","b",1,1,["car"],traffic_by_hour_permille={"24":1200})
        with self.assertRaises(ValueError): RouteEdge("bad","a","b",1,1,["car"],traffic_by_hour_permille={"8":0})
        with self.assertRaises(ValueError): RouteEdge("bad","a","b",1,1,["car"],traffic_by_hour_permille={"8":True})
    def test_traffic_profile_rejects_non_numeric_hour_key(self):
        with self.assertRaises(ValueError): RouteEdge("bad","a","b",1,1,["car"],traffic_by_hour_permille={"rush":1500})

    def _transit_fixture(self,clock=None,weekdays=None,fare=200):
        if clock is not None: self.world.clock=clock
        else: self.world.clock=self.world.clock.replace(minute=2)
        for stop in ("stop-a","stop-b","stop-c"):
            self.world.add_route_node(RouteNode(stop,stop))
        self.world.people["npc-1"].location_id="stop-a"
        line=TransitLine("line-1","District Bus","bus",["stop-a","stop-b","stop-c"],[5,7],
            15,8*60,9*60,weekdays if weekdays is not None else [3],fare,"treasury")
        self.world.add_transit_line(line)
        return line
    def test_transit_pass_purchase_charges_and_records_validity(self):
        self._transit_fixture()
        before=self.world.people["npc-1"].money_cents
        purchased=self.world.buy_transit_pass("npc-1","day-bus",60,["bus"],500,"treasury")
        self.assertEqual(self.world.people["npc-1"].money_cents,before-500)
        self.assertEqual(self.world.treasury_cents,500)
        self.assertEqual(purchased["modes"],["bus"])
        self.assertEqual(purchased["valid_from"],self.world.clock.isoformat())
        self.assertEqual(purchased["expires_at"],"2026-01-01T09:02:00+00:00")
        self.assertEqual(purchased["transaction_id"],"txn-000001")
        for timestamp in (None,"invalid","2026-01-01T08:00:00"):
            with self.subTest(timestamp=timestamp):
                with self.assertRaises(ValueError): TransitPass("bad","npc-1",["bus"],timestamp,"2026-01-01T09:00:00+00:00",100,"treasury")
        fare_pass=self.world.transit_passes["day-bus"]
        fare_pass.valid_from=None
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","stop-b")

    def test_active_mode_scoped_transit_pass_waives_boarding_fare(self):
        self._transit_fixture()
        self.world.buy_transit_pass("npc-1","bus-pass",60,["bus"],500,"treasury")
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["fare_cents"],0)
        self.assertEqual(plan["pass_ids"],["bus-pass"])
        self.assertEqual(plan["legs"][0]["fare_pass_id"],"bus-pass")
        before=self.world.people["npc-1"].money_cents
        result=self.world.travel_public_transport("npc-1","stop-b")
        self.assertEqual(result["transaction_ids"],[])
        self.assertIsNone(result["transaction_id"])
        self.assertEqual(self.world.people["npc-1"].money_cents,before)

    def test_transit_pass_covers_selected_modes_across_transfers(self):
        self._transfer_transit_fixture()
        self.world.buy_transit_pass("npc-1","integrated-pass",60,["bus","tram"],700,"treasury")
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        self.assertEqual(plan["fare_cents"],0)
        self.assertEqual(plan["pass_ids"],["integrated-pass"])
        self.assertEqual([leg["fare_pass_id"] for leg in plan["legs"] if leg["leg_type"]=="transit"],
            ["integrated-pass","integrated-pass"])

    def test_transit_pass_does_not_cover_unselected_modes(self):
        self._transfer_transit_fixture()
        self.world.buy_transit_pass("npc-1","bus-only",60,["bus"],500,"treasury")
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        self.assertEqual(plan["fare_cents"],300)
        self.assertEqual(plan["pass_ids"],["bus-only"])
        transit_legs=[leg for leg in plan["legs"] if leg["leg_type"]=="transit"]
        self.assertEqual([leg["fare_cents"] for leg in transit_legs],[0,300])
        self.assertEqual([leg["fare_pass_id"] for leg in transit_legs],["bus-only",None])

    def test_transit_pass_does_not_cover_another_operator(self):
        self._transfer_transit_fixture()
        self.world.buy_transit_pass("npc-1","issuer-pass",60,["bus","tram"],500,"treasury")
        self.world.transit_lines["line-tram"].operator_account="separate-operator"
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        transit_legs=[leg for leg in plan["legs"] if leg["leg_type"]=="transit"]
        self.assertEqual([leg["fare_cents"] for leg in transit_legs],[0,300])
        self.assertEqual([leg["fare_pass_id"] for leg in transit_legs],["issuer-pass",None])

    def test_transit_pass_is_valid_at_exact_activation_instant(self):
        self._transit_fixture()
        self.world.transit_lines["line-1"].first_departure_minute=8*60+2
        self.world.buy_transit_pass("npc-1","starts-now",60,["bus"],100,"treasury")
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["departure_at"],"2026-01-01T08:02:00+00:00")
        self.assertEqual(plan["fare_cents"],0)
        self.assertEqual(plan["pass_ids"],["starts-now"])

    def test_transit_pass_is_expired_at_exact_expiry_instant(self):
        self._transit_fixture()
        self.world.buy_transit_pass("npc-1","ends-at-departure",13,["bus"],100,"treasury")
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["departure_at"],"2026-01-01T08:15:00+00:00")
        self.assertEqual(plan["fare_cents"],200)
        self.assertEqual(plan["pass_ids"],[])

    def test_transit_pass_validity_is_checked_at_boarding_time(self):
        self._transit_fixture()
        self.world.buy_transit_pass("npc-1","short-pass",10,["bus"],100,"treasury")
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["pass_ids"],[])
        self.assertEqual(plan["fare_cents"],200)
        self.assertIsNone(plan["legs"][0]["fare_pass_id"])

    def test_transit_pass_can_expire_between_transfer_legs(self):
        self._transfer_transit_fixture()
        self.world.buy_transit_pass("npc-1","short-bus-pass",25,["bus","tram"],100,"treasury")
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        transit_legs=[leg for leg in plan["legs"] if leg["leg_type"]=="transit"]
        self.assertEqual([leg["fare_cents"] for leg in transit_legs],[0,300])
        self.assertEqual([leg["fare_pass_id"] for leg in transit_legs],["short-bus-pass",None])

    def test_transit_pass_selection_prefers_earliest_expiry(self):
        self._transit_fixture()
        self.world.buy_transit_pass("npc-1","later-pass",50,["bus"],100,"treasury")
        self.world.buy_transit_pass("npc-1","earlier-pass",40,["bus"],100,"treasury")
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["pass_ids"],["earlier-pass"])

    def test_transit_pass_belongs_only_to_its_owner(self):
        self._transit_fixture()
        self.world.people["npc-2"].location_id="stop-a"
        self.world.buy_transit_pass("npc-1","personal-pass",60,["bus"],100,"treasury")
        plan=self.world.plan_transit_journey("npc-2","stop-b")
        self.assertEqual(plan["fare_cents"],200)
        self.assertEqual(plan["pass_ids"],[])

    def test_transit_pass_survives_snapshot_round_trip(self):
        self._transit_fixture()
        self.world.buy_transit_pass("npc-1","saved-pass",60,["bus"],100,"treasury")
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.transit_passes["saved-pass"],self.world.transit_passes["saved-pass"])
        self.assertEqual(restored.snapshot(),self.world.snapshot())
        self.assertEqual(restored.plan_transit_journey("npc-1","stop-b")["fare_cents"],0)

    def test_transit_pass_schema_v27_migration(self):
        self._transit_fixture()
        data=self.world.snapshot()
        data["schema_version"]=27
        data.pop("transit_passes",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.SCHEMA_VERSION,28)
        self.assertEqual(restored.transit_passes,{})

    def test_transit_pass_purchase_is_atomic_when_unaffordable(self):
        self._transit_fixture()
        self.world.people["npc-1"].money_cents=400
        before=len(self.world.transactions)
        with self.assertRaises(ValueError):
            self.world.buy_transit_pass("npc-1","unaffordable-pass",60,["bus"],500,"treasury")
        self.assertNotIn("unaffordable-pass",self.world.transit_passes)
        self.assertEqual(self.world.people["npc-1"].money_cents,400)
        self.assertEqual(self.world.treasury_cents,0)
        self.assertEqual(len(self.world.transactions),before)

    def test_transit_pass_rejects_invalid_duration_modes_and_price(self):
        self._transit_fixture()
        before=self.world.people["npc-1"].money_cents
        with self.assertRaises(ValueError): self.world.buy_transit_pass("npc-1","bad-duration",0,["bus"],100,"treasury")
        with self.assertRaises(ValueError): self.world.buy_transit_pass("npc-1","bad-mode",60,["helicopter"],100,"treasury")
        with self.assertRaises(ValueError): self.world.buy_transit_pass("npc-1","bad-price",60,["bus"],0,"treasury")
        with self.assertRaises(ValueError): self.world.buy_transit_pass("npc-1","empty-modes",60,[],100,"treasury")
        self.assertEqual(self.world.people["npc-1"].money_cents,before)
        self.assertEqual(self.world.transit_passes,{})

    def test_transit_pass_snapshot_rejects_unknown_owner(self):
        self._transit_fixture()
        data=self.world.snapshot()
        data["transit_passes"]={"orphan":{"pass_id":"orphan","owner_id":"missing","modes":["bus"],
            "valid_from":self.world.clock.isoformat(),"expires_at":"2026-01-01T09:00:00+00:00",
            "price_cents":100,"seller_account":"treasury"}}
        with self.assertRaises(ValueError): World.from_json(json.dumps(data))

    def test_public_transport_waits_for_next_departure_and_charges_fare(self):
        self._transit_fixture()
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual((plan["wait_minutes"],plan["ride_minutes"],plan["total_minutes"]),(13,5,18))
        before=self.world.people["npc-1"].money_cents
        result=self.world.travel_public_transport("npc-1","stop-b")
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:20")
        self.assertEqual(self.world.people["npc-1"].location_id,"stop-b")
        self.assertEqual(self.world.people["npc-1"].money_cents,before-200)
        self.assertIsNotNone(result["transaction_id"])
    def test_transit_departure_at_intermediate_stop_includes_schedule_offset(self):
        self.world.clock=self.world.clock.replace(hour=8,minute=7)
        self._transit_fixture(clock=self.world.clock)
        self.world.people["npc-1"].location_id="stop-b"
        plan=self.world.plan_transit_journey("npc-1","stop-c")
        self.assertEqual(plan["wait_minutes"],13)
        self.assertEqual(plan["ride_minutes"],7)
    def test_bidirectional_transit_service_supports_reverse_direction(self):
        self._transit_fixture()
        self.world.people["npc-1"].location_id="stop-c"
        plan=self.world.plan_transit_journey("npc-1","stop-a")
        self.assertEqual(plan["ride_minutes"],12)
    def test_one_way_transit_service_rejects_reverse_direction(self):
        self._transit_fixture()
        line=self.world.transit_lines["line-1"]
        line.bidirectional=False
        self.world.people["npc-1"].location_id="stop-c"
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","stop-a")
    def test_transit_waits_until_service_starts(self):
        self.world.clock=self.world.clock.replace(hour=7,minute=50)
        self._transit_fixture(clock=self.world.clock)
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["wait_minutes"],10)
    def test_transit_skips_non_service_days(self):
        self._transit_fixture(weekdays=[4])
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["departure_at"][:10],"2026-01-02")
    def test_transit_fare_zero_does_not_create_payment(self):
        self._transit_fixture(fare=0)
        before=len(self.world.transactions)
        result=self.world.travel_public_transport("npc-1","stop-b")
        self.assertIsNone(result["transaction_id"])
        self.assertEqual(len(self.world.transactions),before)
    def test_transit_rejects_insufficient_fare(self):
        self._transit_fixture(fare=3000)
        before=self.world.clock
        with self.assertRaises(ValueError): self.world.travel_public_transport("npc-1","stop-b")
        self.assertEqual(self.world.clock,before)
        self.assertEqual(self.world.people["npc-1"].location_id,"stop-a")
    def test_transit_line_survives_snapshot_round_trip(self):
        self._transit_fixture()
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.transit_lines["line-1"],self.world.transit_lines["line-1"])
        self.assertEqual(restored.snapshot(),self.world.snapshot())
    def test_transit_schema_v25_migration(self):
        self._transit_fixture()
        data=self.world.snapshot(); data["schema_version"]=25
        data.pop("transit_lines",None)
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.transit_lines,{})
    def test_transit_line_requires_valid_stops_and_schedule(self):
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a"],[],10,0,60,[0],100,"treasury")
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","a"],[5],10,0,60,[0],100,"treasury")
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","b"],[0],10,0,60,[0],100,"treasury")
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","b"],[5],0,0,60,[0],100,"treasury")
    def test_transit_line_rejects_invalid_weekdays_fare_and_departure_window(self):
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","b"],[5],10,60,30,[0],100,"treasury")
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","b"],[5],10,60,90,[7],100,"treasury")
        with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","b"],[5],10,60,90,[0],-1,"treasury")
        for weekdays in (None,[True],[0,0],[7]):
            with self.subTest(weekdays=weekdays):
                with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",["a","b"],[5],10,60,90,weekdays,100,"treasury")
        for stops in (None,["a",1],["a","a"]):
            with self.subTest(stops=stops):
                with self.assertRaises(ValueError): TransitLine("bad","Bad","bus",stops,[5],10,60,90,[0],100,"treasury")
        line=TransitLine("bad","Bad","bus",["a","b"],[5],10,60,90,[0],100,"treasury")
        line.bidirectional=1
        with self.assertRaises(ValueError): line.__post_init__()
    def test_transit_line_rejects_unknown_stops(self):
        with self.assertRaises(ValueError):
            self.world.add_transit_line(TransitLine("line","Line","bus",["missing-a","missing-b"],[5],10,0,60,[0],100,"treasury"))
    def test_transit_planner_rejects_unknown_line_and_destination(self):
        self._transit_fixture()
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","stop-b","missing")
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","missing")

    def _transfer_transit_fixture(self,fare_a=200,fare_b=300):
        for stop in ("transfer-a","transfer-b","transfer-c"):
            self.world.add_route_node(RouteNode(stop,stop))
        self.world.clock=self.world.clock.replace(minute=2)
        self.world.people["npc-1"].location_id="transfer-a"
        self.world.add_transit_line(TransitLine("line-bus","Bus","bus",["transfer-a","transfer-b"],[5],15,8*60,8*60+30,[3],fare_a,"treasury",False))
        self.world.add_transit_line(TransitLine("line-tram","Tram","tram",["transfer-b","transfer-c"],[4],10,8*60,8*60+30,[3],fare_b,"treasury",False))
    def test_public_transport_plans_a_connection_with_one_transfer(self):
        self._transfer_transit_fixture()
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        self.assertEqual(plan["line_ids"],["line-bus","line-tram"])
        self.assertEqual(plan["transfer_count"],1)
        self.assertEqual((plan["wait_minutes"],plan["ride_minutes"],plan["total_minutes"]),(23,9,32))
        self.assertEqual(plan["fare_cents"],500)
    def test_public_transport_transfer_time_is_included_in_wait(self):
        self._transfer_transit_fixture()
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        self.assertEqual(plan["legs"][1]["transfer_minutes"],3)
        self.assertEqual(plan["legs"][1]["wait_minutes"],10)
    def test_public_transport_transfer_collects_each_boarding_fare(self):
        self._transfer_transit_fixture()
        before=self.world.people["npc-1"].money_cents
        result=self.world.travel_public_transport("npc-1","transfer-c")
        self.assertEqual(self.world.people["npc-1"].money_cents,before-500)
        self.assertEqual(result["transaction_ids"].__len__(),2)
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:34")
    def test_public_transport_multi_line_fare_is_atomic_when_unaffordable(self):
        self._transfer_transit_fixture()
        self.world.people["npc-1"].money_cents=400
        before=self.world.clock
        with self.assertRaises(ValueError): self.world.travel_public_transport("npc-1","transfer-c")
        self.assertEqual(self.world.clock,before)
        self.assertEqual(self.world.people["npc-1"].location_id,"transfer-a")
        self.assertEqual(self.world.treasury_cents,0)
    def test_same_line_multiple_stops_charge_one_boarding_fare(self):
        self._transit_fixture()
        plan=self.world.plan_transit_journey("npc-1","stop-c")
        self.assertEqual(plan["line_ids"],["line-1"])
        self.assertEqual(plan["fare_cents"],200)
        self.assertEqual(plan["transfer_count"],0)
    def test_transit_transfer_route_is_saved_as_directed_line_legs(self):
        self._transfer_transit_fixture()
        plan=self.world.plan_transit_journey("npc-1","transfer-c")
        self.assertEqual([(leg["from"],leg["to"]) for leg in plan["legs"]],[("transfer-a","transfer-b"),("transfer-b","transfer-c")])

    def test_public_transport_walks_to_stop_before_boarding(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("walk-origin","Walk origin"))
        self.world.add_route_edge(RouteEdge("walk-to-stop","walk-origin","stop-a",400,4,["walk"]))
        self.world.people["npc-1"].location_id="walk-origin"
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual((plan["walk_minutes"],plan["wait_minutes"],plan["ride_minutes"],plan["total_minutes"]),(4,9,5,18))
        self.assertEqual(plan["legs"][0]["leg_type"],"walk")
    def test_public_transport_walks_from_last_stop_to_destination(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("walk-destination","Walk destination"))
        self.world.add_route_edge(RouteEdge("walk-from-stop","stop-b","walk-destination",600,6,["walk"]))
        plan=self.world.plan_transit_journey("npc-1","walk-destination")
        self.assertEqual((plan["wait_minutes"],plan["ride_minutes"],plan["walk_minutes"],plan["total_minutes"]),(13,5,6,24))
        self.assertEqual(plan["legs"][-1]["leg_type"],"walk")
    def test_public_transport_supports_first_and_last_mile_walking(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("walk-origin","Walk origin"))
        self.world.add_route_node(RouteNode("walk-destination","Walk destination"))
        self.world.add_route_edge(RouteEdge("walk-to-stop","walk-origin","stop-a",400,4,["walk"]))
        self.world.add_route_edge(RouteEdge("walk-from-stop","stop-b","walk-destination",600,6,["walk"]))
        self.world.people["npc-1"].location_id="walk-origin"
        result=self.world.travel_public_transport("npc-1","walk-destination")
        self.assertEqual(result["walk_minutes"],10)
        self.assertEqual(result["total_minutes"],24)
        self.assertEqual(self.world.people["npc-1"].location_id,"walk-destination")
    def test_public_transport_requires_walkable_access_to_a_stop(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("isolated-origin","Isolated origin"))
        self.world.people["npc-1"].location_id="isolated-origin"
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","stop-b")
    def test_public_transport_requires_walkable_egress_from_a_stop(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("isolated-destination","Isolated destination"))
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","isolated-destination")
    def test_public_transport_total_time_includes_access_and_egress(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("walk-origin","Walk origin"))
        self.world.add_route_node(RouteNode("walk-destination","Walk destination"))
        self.world.add_route_edge(RouteEdge("walk-to-stop","walk-origin","stop-a",400,4,["walk"]))
        self.world.add_route_edge(RouteEdge("walk-from-stop","stop-b","walk-destination",600,6,["walk"]))
        self.world.people["npc-1"].location_id="walk-origin"
        plan=self.world.plan_transit_journey("npc-1","walk-destination")
        self.assertEqual(plan["walk_minutes"],10)
        self.assertEqual(plan["total_minutes"],plan["wait_minutes"]+plan["ride_minutes"]+10)

    def _schedule_transit_commute(self,destination="stop-b"):
        self._transit_fixture()
        self.world.people["npc-1"].schedule.append({"time":"08:03","activity":"commute","destination_id":destination,"travel_mode":"transit"})
        return len(self.world.people["npc-1"].schedule)-1
    def test_scheduled_npc_transit_commute_starts_at_departure_time(self):
        index=self._schedule_transit_commute()
        before=self.world.people["npc-1"].money_cents
        self.world.advance(1)
        person=self.world.people["npc-1"]
        self.assertIsNotNone(person.active_journey)
        self.assertEqual(person.active_journey["mode"],"transit")
        self.assertEqual(person.active_journey["remaining_minutes"],17)
        self.assertEqual(person.money_cents,before-200)
        self.assertEqual(person.location_id,"stop-a")
        self.assertEqual(person.active_journey["schedule_index"],index)
    def test_scheduled_npc_transit_commute_uses_valid_fare_pass(self):
        self._schedule_transit_commute()
        self.world.buy_transit_pass("npc-1","npc-commuter-pass",60,["bus"],500,"treasury")
        transactions_before=len(self.world.transactions)
        balance_before=self.world.people["npc-1"].money_cents
        self.world.advance(1)
        person=self.world.people["npc-1"]
        self.assertIsNotNone(person.active_journey)
        self.assertEqual(person.active_journey["transit_fare_cents"],0)
        self.assertEqual(person.active_journey["transit_plan"]["pass_ids"],["npc-commuter-pass"])
        self.assertEqual(person.active_journey["transit_transaction_ids"],[])
        self.assertEqual(len(self.world.transactions),transactions_before)
        self.assertEqual(person.money_cents,balance_before)

    def test_scheduled_npc_transit_commute_arrives_and_completes_schedule(self):
        index=self._schedule_transit_commute()
        self.world.advance(1)
        self.world.advance(17)
        person=self.world.people["npc-1"]
        self.assertEqual(person.location_id,"stop-b")
        self.assertIsNone(person.active_journey)
        self.assertIn(f"{self.world.clock.date().isoformat()}:{index}",person.completed_schedule_keys)
    def test_scheduled_transit_journey_survives_snapshot_restore(self):
        self._schedule_transit_commute()
        self.world.advance(1)
        restored=World.from_json(self.world.to_json())
        self.assertEqual(restored.people["npc-1"].active_journey["mode"],"transit")
        restored.advance(17)
        self.assertEqual(restored.people["npc-1"].location_id,"stop-b")
    def test_scheduled_transit_commute_without_fare_is_marked_missed(self):
        self._schedule_transit_commute()
        self.world.people["npc-1"].money_cents=100
        self.world.advance(1)
        person=self.world.people["npc-1"]
        self.assertIsNone(person.active_journey)
        self.assertEqual(person.money_cents,100)
        self.assertTrue(any(event.kind=="npc.schedule_missed" and event.payload["reason"]=="insufficient_transit_fare" for event in self.world.events))
    def test_scheduled_transit_commute_without_walking_or_transit_route_is_missed(self):
        self._schedule_transit_commute()
        self.world.add_route_node(RouteNode("isolated","Isolated"))
        self.world.people["npc-1"].location_id="isolated"
        self.world.advance(1)
        self.assertIsNone(self.world.people["npc-1"].active_journey)
        self.assertTrue(any(event.kind=="npc.schedule_missed" and event.payload["reason"]=="transit_route_unavailable" for event in self.world.events))

    def test_scheduled_transit_commute_departs_at_latest_feasible_minute(self):
        self._transit_fixture()
        self.world.people["npc-1"].schedule.append({"time":"08:02","arrival_time":"08:20","activity":"work",
            "destination_id":"stop-b","travel_mode":"transit"})
        self.world.advance(12)
        self.assertIsNone(self.world.people["npc-1"].active_journey)
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:14")
        self.world.advance(1)
        self.assertIsNotNone(self.world.people["npc-1"].active_journey)
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:15")
        self.world.advance(5)
        self.assertEqual(self.world.people["npc-1"].location_id,"stop-b")
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:20")
    def test_scheduled_transit_deadline_accounts_for_first_mile_walking(self):
        self._transit_fixture()
        self.world.add_route_node(RouteNode("walk-origin","Walk origin"))
        self.world.add_route_edge(RouteEdge("walk-to-stop","walk-origin","stop-a",400,4,["walk"]))
        self.world.people["npc-1"].location_id="walk-origin"
        self.world.people["npc-1"].schedule.append({"time":"08:02","arrival_time":"08:20",
            "destination_id":"stop-b","travel_mode":"transit"})
        self.world.advance(8)
        self.assertIsNone(self.world.people["npc-1"].active_journey)
        self.world.advance(1)
        self.assertIsNotNone(self.world.people["npc-1"].active_journey)
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:11")
        self.world.advance(9)
        self.assertEqual(self.world.people["npc-1"].location_id,"stop-b")
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:20")
    def test_scheduled_transit_arrival_deadline_missed_when_no_service_fits(self):
        self._transit_fixture()
        self.world.transit_lines["line-1"].first_departure_minute=9*60
        self.world.transit_lines["line-1"].last_departure_minute=9*60
        self.world.people["npc-1"].schedule.append({"time":"08:02","arrival_time":"08:20",
            "destination_id":"stop-b","travel_mode":"transit"})
        self.world.advance(18)
        self.assertIsNone(self.world.people["npc-1"].active_journey)
        self.assertTrue(any(event.kind=="npc.schedule_missed" and event.payload["reason"]=="no_transit_arrival_feasible" for event in self.world.events))
    def test_latest_transit_departure_restores_world_clock_after_planning(self):
        self._transit_fixture()
        person=self.world.people["npc-1"]
        deadline=datetime(2026,1,1,8,20,tzinfo=timezone.utc)
        before=self.world.clock
        self.world._latest_transit_departure(person,"stop-b",deadline)
        self.assertEqual(self.world.clock,before)

    def test_closed_transit_line_is_excluded_from_journey_planning(self):
        self._transit_fixture()
        self.world.close_transit_line("line-1","service disruption")
        with self.assertRaises(ValueError): self.world.plan_transit_journey("npc-1","stop-b")
    def test_temporary_transit_line_closure_reopens_automatically(self):
        self._transit_fixture()
        self.world.close_transit_line("line-1","temporary disruption",duration_minutes=5)
        self.world.advance(4)
        self.assertTrue(self.world.transit_lines["line-1"].closed)
        self.world.advance(1)
        self.assertFalse(self.world.transit_lines["line-1"].closed)
        self.assertEqual(self.world.plan_transit_journey("npc-1","stop-b")["ride_minutes"],5)
    def test_permanent_transit_closure_requires_manual_reopening(self):
        self._transit_fixture()
        self.world.close_transit_line("line-1","long-term service suspension")
        self.world.advance(100)
        self.assertTrue(self.world.transit_lines["line-1"].closed)
        self.assertTrue(self.world.reopen_transit_line("line-1"))
        self.assertFalse(self.world.transit_lines["line-1"].closed)
    def test_transit_line_closure_survives_snapshot_round_trip(self):
        self._transit_fixture()
        self.world.close_transit_line("line-1","signal failure",duration_minutes=10)
        restored=World.from_json(self.world.to_json())
        self.assertTrue(restored.transit_lines["line-1"].closed)
        restored.advance(10)
        self.assertFalse(restored.transit_lines["line-1"].closed)
    def test_transit_line_closure_schema_v26_migration(self):
        self._transit_fixture()
        data=self.world.snapshot(); data["schema_version"]=26
        restored=World.from_json(json.dumps(data))
        self.assertEqual(restored.SCHEMA_VERSION,28)
        self.assertFalse(restored.transit_lines["line-1"].closed)
    def test_transit_line_closure_rejects_invalid_reason_and_duration(self):
        self._transit_fixture()
        with self.assertRaises(ValueError): self.world.close_transit_line("line-1","")
        with self.assertRaises(ValueError): self.world.close_transit_line("line-1","works",duration_minutes=0)
    def test_reopening_open_transit_line_is_idempotent(self):
        self._transit_fixture()
        self.assertFalse(self.world.reopen_transit_line("line-1"))
    def test_closed_line_can_be_bypassed_by_an_alternative_service(self):
        self._transit_fixture()
        self.world.add_transit_line(TransitLine("line-express","Express Bus","bus",["stop-a","stop-b"],[8],20,8*60,9*60,[3],300,"treasury"))
        self.world.close_transit_line("line-1","service disruption")
        plan=self.world.plan_transit_journey("npc-1","stop-b")
        self.assertEqual(plan["line_ids"],["line-express"])



class SimulationBridgeTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.bridge=SimulationBridge(self.world)

    def test_contract_version_is_explicit(self):
        self.assertEqual(self.bridge.CONTRACT_VERSION,1)

    def test_constructor_requires_a_world(self):
        with self.assertRaisesRegex(TypeError,"requires a World"):
            SimulationBridge(object())

    def test_read_clock_returns_the_authoritative_world_time(self):
        self.assertEqual(self.bridge.read_clock(),"2026-01-01T08:00:00+00:00")
        self.bridge.advance_world(3)
        self.assertEqual(self.bridge.read_clock(),self.world.clock.isoformat())

    def test_advance_world_rejects_non_integer_and_boolean_minutes(self):
        for invalid in (True,False,1.5,"2",None):
            with self.subTest(minutes=invalid):
                with self.assertRaisesRegex(ValueError,"non-negative integer"):
                    self.bridge.advance_world(invalid)

    def test_advance_world_rejects_negative_minutes(self):
        with self.assertRaisesRegex(ValueError,"non-negative integer"):
            self.bridge.advance_world(-1)

    def test_advance_world_returns_exact_time_and_event_receipt(self):
        receipt=self.bridge.advance_world(5)
        self.assertEqual(receipt.start_time,"2026-01-01T08:00:00+00:00")
        self.assertEqual(receipt.end_time,"2026-01-01T08:05:00+00:00")
        self.assertEqual(receipt.advanced_minutes,5)
        self.assertEqual(receipt.emitted_event_count,1)
        self.assertEqual(receipt.first_event_sequence,1)
        self.assertEqual(receipt.last_event_sequence,1)
        self.assertEqual(self.world.events[-1].kind,"world.time_advanced")

    def test_zero_minute_advance_is_a_no_op(self):
        receipt=self.bridge.advance_world(0)
        self.assertEqual(receipt.start_time,receipt.end_time)
        self.assertEqual(receipt.advanced_minutes,0)
        self.assertEqual(receipt.emitted_event_count,0)
        self.assertIsNone(receipt.first_event_sequence)
        self.assertIsNone(receipt.last_event_sequence)
        self.assertEqual(self.world.events,[])

    def test_event_pages_are_ordered_and_resume_after_the_last_sequence(self):
        first=self.world.emit("test.first","bridge_fixture")
        second=self.world.emit("test.second","bridge_fixture")
        page_one=self.bridge.read_events(limit=1)
        self.assertEqual([event.event_id for event in page_one.events],[first.event_id])
        self.assertEqual(page_one.events[0].sequence,1)
        self.assertEqual(page_one.next_sequence,1)
        self.assertTrue(page_one.has_more)
        page_two=self.bridge.read_events(after_sequence=page_one.next_sequence,limit=1)
        self.assertEqual([event.event_id for event in page_two.events],[second.event_id])
        self.assertEqual(page_two.events[0].sequence,2)
        self.assertEqual(page_two.next_sequence,2)
        self.assertFalse(page_two.has_more)

    def test_event_reader_rejects_invalid_or_future_cursors(self):
        for cursor in (-1,True,1.5,"1",None):
            with self.subTest(cursor=cursor):
                with self.assertRaisesRegex(ValueError,"non-negative integer"):
                    self.bridge.read_events(after_sequence=cursor)
        with self.assertRaisesRegex(ValueError,"ahead of the event log"):
            self.bridge.read_events(after_sequence=1)

    def test_event_reader_rejects_invalid_page_sizes(self):
        for limit in (0,-1,True,1.5,"2",SimulationBridge.MAX_EVENT_PAGE_SIZE+1):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError,"limit must be an integer"):
                    self.bridge.read_events(limit=limit)

    def test_event_reader_detects_non_contiguous_event_ids(self):
        self.world.emit("test.first","bridge_fixture")
        self.world.events.append(self.world.events[0])
        with self.assertRaisesRegex(ValueError,"event log is not contiguous"):
            self.bridge.read_events()

    def test_event_payloads_are_detached_from_authoritative_history(self):
        event=self.world.emit("test.payload","bridge_fixture",payload={"nested":{"value":1}})
        page=self.bridge.read_events()
        page.events[0].payload["nested"]["value"]=99
        self.assertEqual(self.world.events[0].event_id,event.event_id)
        self.assertEqual(self.world.events[0].payload["nested"]["value"],1)

    def test_snapshot_is_json_compatible_and_detached(self):
        self.world.add_person(Person("bridge-npc","Bridge NPC",money_cents=500))
        snapshot=self.bridge.read_snapshot()
        self.assertEqual(json.loads(json.dumps(snapshot)),snapshot)
        snapshot["people"]["bridge-npc"]["money_cents"]=0
        self.assertEqual(self.world.people["bridge-npc"].money_cents,500)

    def test_event_cursor_survives_snapshot_restore_and_new_events(self):
        first=self.world.emit("test.first","bridge_fixture")
        self.assertEqual(self.bridge.read_events(limit=1).events[0].event_id,first.event_id)
        restored=World.from_json(self.world.to_json())
        second=restored.emit("test.second","bridge_fixture")
        restored_bridge=SimulationBridge(restored)
        page=restored_bridge.read_events(after_sequence=1)
        self.assertEqual([event.event_id for event in page.events],[second.event_id])
        self.assertEqual(page.events[0].sequence,2)
        self.assertFalse(page.has_more)

    def test_concurrent_bridge_advances_are_serialized(self):
        with ThreadPoolExecutor(max_workers=4) as executor:
            receipts=list(executor.map(self.bridge.advance_world,[1,1,1,1]))
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:04")
        self.assertEqual(sum(receipt.emitted_event_count for receipt in receipts),4)
        self.assertEqual(len(self.bridge.read_events(limit=10).events),4)


class SimulationBridgeCommandTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.world.add_person(Person("player-1","Player",money_cents=1000))
        self.world.add_person(Person("npc-1","Neighbour",money_cents=500))
        self.bridge=SimulationBridge(self.world)

    def test_ensure_person_registers_home_occupancy_without_mutating_seed(self):
        from lifesim.kernel import Building, RouteNode

        self.world.add_building(Building("building-bridge-home-test", "Player home", "residential", capacity=1))
        self.world.add_route_node(RouteNode("node-bridge-home-test", "Player home", "residential", building_id="building-bridge-home-test"))
        resident = Person("existing-home-resident", "Resident", location_id="node-bridge-home-test")
        self.world.add_person(resident)
        self.world.assign_home(resident.person_id, "building-bridge-home-test")
        self.assertEqual(self.bridge.ensure_building_capacity("building-bridge-home-test", 2), 2)
        seeded = Person("player-home-seed", "Player", location_id="node-bridge-home-test", home_id="building-bridge-home-test")
        self.assertTrue(self.bridge.ensure_person(seeded))
        self.assertEqual(seeded.home_id, "building-bridge-home-test")
        self.assertEqual(self.world.people["player-home-seed"].home_id, "building-bridge-home-test")
        self.assertIn("player-home-seed", self.world.buildings["building-bridge-home-test"].occupants)
        self.assertFalse(self.bridge.ensure_person(seeded))
        self.assertEqual(self.bridge.ensure_building_capacity("building-bridge-home-test", 1), 2)
        self.assertEqual(self.world.buildings["building-bridge-home-test"].occupants, ["existing-home-resident", "player-home-seed"])

    def test_start_activity_command_runs_to_completion_and_retries_idempotently(self):
        before_stress = self.world.people["player-1"].needs["stress"]
        command_id = "player-relax-activity"
        first = self.bridge.dispatch_command(
            command_id, "player-1", "start_activity", None,
            {"activity_id": "relax", "duration_minutes": 5, "need_relief": {"stress": 10}},
        )
        self.assertTrue(first.success)
        self.assertEqual(self.world.people["player-1"].current_activity["remaining_minutes"], 5)
        first.result["activity"]["remaining_minutes"] = 0
        self.world.advance(5)
        self.assertIsNone(self.world.people["player-1"].current_activity)
        self.assertEqual(self.world.people["player-1"].needs["stress"], before_stress - 10)
        replay = self.bridge.dispatch_command(
            command_id, "player-1", "start_activity", None,
            {"activity_id": "relax", "duration_minutes": 5, "need_relief": {"stress": 10}},
        )
        self.assertTrue(replay.replayed)
        self.assertIsNone(self.world.people["player-1"].current_activity)
        self.assertEqual(self.world.people["player-1"].needs["stress"], before_stress - 10)

    def test_read_person_returns_compact_detached_host_model(self):
        model=self.bridge.read_person("player-1")
        self.assertEqual(model["person_id"],"player-1")
        self.assertEqual(model["money_cents"],1000)
        self.assertIn("needs",model)
        self.assertIn("inventory",model)
        self.assertNotIn("memories",model)
        model["needs"]["hunger"]=100
        model["inventory"]["bread"]=99
        self.assertNotEqual(self.world.people["player-1"].needs["hunger"],100)
        self.assertNotIn("bread",self.world.people["player-1"].inventory)

    def test_read_social_context_is_directional_detached_and_uses_kernel_options(self):
        self.world.people["player-1"].location_id = "plaza"
        self.world.people["npc-1"].location_id = "plaza"
        self.world.set_relationship("player-1", "npc-1", "trust", 68)
        self.world.set_relationship("npc-1", "player-1", "trust", 12)
        before_events = len(self.world.events)
        context = self.bridge.read_social_context("player-1", "npc-1")
        self.assertTrue(context["co_located"])
        self.assertEqual(context["actor"]["name"], "Player")
        self.assertEqual(context["target"]["name"], "Neighbour")
        self.assertEqual(context["actor_to_target"]["trust"], 68)
        self.assertEqual(context["target_to_actor"]["trust"], 12)
        apology = next(item for item in context["options"] if item["action_id"] == "apologize")
        self.assertFalse(apology["available"])
        self.assertEqual(apology["reason"], "trust_required")
        self.assertEqual(apology["current_target_trust"], 12)
        context["actor_to_target"]["trust"] = 0
        context["options"][0]["available"] = False
        self.assertEqual(self.world.relationship_value("player-1", "npc-1", "trust"), 68)
        self.assertEqual(len(self.world.events), before_events)

    def test_read_accessible_storage_lists_only_permitted_containers_in_current_building(self):
        self.world.add_building(Building("storage-home","Home","residential"))
        self.world.add_building(Building("storage-away","Away","residential"))
        self.world.add_route_node(RouteNode("home-node","Home","residential",building_id="storage-home"))
        self.world.add_route_node(RouteNode("away-node","Away","residential",building_id="storage-away"))
        self.world.add_person(Person("npc-2","Other owner",money_cents=0))
        self.world.people["player-1"].location_id="home-node"
        self.world.add_product(Product("storage-food","Food","food","piece",100,{},50))
        self.world.add_storage_container(StorageContainer(
            "own-home","My cupboard","storage-home","player-1",500,
            inventory={"storage-food":2},access_level="private",
        ))
        self.world.add_storage_container(StorageContainer(
            "hidden-home","Private cupboard","storage-home","npc-2",500,
            inventory={"storage-food":1},access_level="private",
        ))
        self.world.add_storage_container(StorageContainer(
            "own-away","Away locker","storage-away","player-1",500,
            inventory={"storage-food":3},access_level="private",
        ))
        before_events=len(self.world.events)
        home=self.bridge.read_accessible_storage_containers("player-1")
        self.assertEqual(home["building_id"],"storage-home")
        self.assertEqual([item["container_id"] for item in home["containers"]],["own-home"])
        self.assertEqual(home["containers"][0]["stored_weight_grams"],100)
        self.assertEqual(len(self.world.events),before_events)
        self.world.people["player-1"].location_id="away-node"
        away=self.bridge.read_accessible_storage_containers("player-1")
        self.assertEqual([item["container_id"] for item in away["containers"]],["own-away"])

    def test_read_storage_container_rejects_remote_access_even_for_owner(self):
        self.world.add_building(Building("storage-home","Home","residential"))
        self.world.add_building(Building("storage-away","Away","residential"))
        self.world.add_route_node(RouteNode("home-node","Home","residential",building_id="storage-home"))
        self.world.add_route_node(RouteNode("away-node","Away","residential",building_id="storage-away"))
        self.world.people["player-1"].location_id="home-node"
        self.world.add_storage_container(StorageContainer("own-away","Away locker","storage-away","player-1",500))
        with self.assertRaisesRegex(ValueError,"person must be at the container building"):
            self.bridge.read_storage_container("player-1","own-away")

    def test_read_social_context_disables_in_person_options_without_colocation(self):
        context = self.bridge.read_social_context("player-1", "npc-1", "in_person")
        self.assertFalse(context["co_located"])
        greet = next(item for item in context["options"] if item["action_id"] == "greet")
        self.assertFalse(greet["available"])
        self.assertEqual(greet["reason"], "not_colocated")
        with self.assertRaisesRegex(ValueError, "unknown person"):
            self.bridge.read_social_context("player-1", "missing")
        with self.assertRaisesRegex(ValueError, "unsupported social channel"):
            self.bridge.read_social_context("player-1", "npc-1", "carrier_pigeon")

    def test_player_work_task_commands_enforce_ownership_and_pay_once_after_restore(self):
        self.world.add_business(Business("market", "Market", "retail", cash_cents=50000))
        self.world.add_job(Job("market-clerk", "Market assistant", "Market", 1200, business_id="market"))
        self.assertTrue(self.bridge.dispatch_command("hire-player", "player-1", "accept_job", "market-clerk", {}).success)
        created = self.bridge.dispatch_command("create-player-task", "player-1", "create_work_task", "market-clerk", {"planned_minutes": 60})
        self.assertTrue(created.success)
        task_id = created.result["task"]["task_id"]
        self.assertTrue(self.bridge.dispatch_command("start-player-task", "player-1", "start_work_task", task_id, {}).success)
        denied = self.bridge.dispatch_command("steal-player-task", "npc-1", "advance_work_task", task_id, {"minutes": 60})
        self.assertFalse(denied.success)
        self.assertTrue(self.bridge.dispatch_command("progress-player-task", "player-1", "advance_work_task", task_id, {"minutes": 60}).success)
        self.assertTrue(self.bridge.dispatch_command("submit-player-task", "player-1", "submit_work_task", task_id, {}).success)
        before = self.world.people["player-1"].money_cents
        paid = self.bridge.dispatch_command("pay-player-task", "player-1", "complete_work_task", task_id, {})
        self.assertTrue(paid.success)
        self.assertEqual(self.world.people["player-1"].money_cents, before + 1200)
        replay = self.bridge.dispatch_command("pay-player-task", "player-1", "complete_work_task", task_id, {})
        self.assertTrue(replay.replayed)
        self.assertEqual(self.world.people["player-1"].money_cents, before + 1200)
        self.assertEqual(len([tx for tx in self.world.transactions if tx.reason == f"work-task:{task_id}"]), 1)
        restored = World.from_json(self.world.to_json())
        restored_bridge = SimulationBridge(restored)
        replay_after_restore = restored_bridge.dispatch_command("pay-player-task", "player-1", "complete_work_task", task_id, {})
        self.assertTrue(replay_after_restore.replayed)
        self.assertEqual(len([tx for tx in restored.transactions if tx.reason == f"work-task:{task_id}"]), 1)

    def test_read_person_exposes_only_active_detached_work_task_summaries(self):
        self.world.add_business(Business("market", "Market", "retail", cash_cents=50000))
        self.world.add_job(Job("market-clerk", "Market assistant", "Market", 1200, business_id="market"))
        self.world.hire("player-1", "market-clerk")
        task = self.world.create_work_task("player-1", "market-clerk", 30)
        model = self.bridge.read_person("player-1")
        self.assertEqual(model["active_work_tasks"][0]["task_id"], task.task_id)
        model["active_work_tasks"][0]["status"] = "completed"
        self.assertEqual(self.world.work_tasks[task.task_id].status, "offered")

    def test_read_shop_catalog_returns_detached_stock_prices_and_opening_state(self):
        self.world.add_product(Product("bread", "Bread", "food", "loaf", 100, {"hunger": 20}, 250))
        self.world.add_business(Business(
            "market", "Market", "retail", cash_cents=1000,
            inventory={"bread": 3}, prices={"bread": 125},
        ))
        self.world.set_business_hours("market", 3, [("07:00", "20:00")])
        self.world.people["player-1"].location_id = "node-market"
        model = self.bridge.read_shop_catalog("player-1", "market")
        self.assertTrue(model["is_open"])
        self.assertEqual(model["actor_location_id"], "node-market")
        self.assertEqual(model["products"], [{
            "product_id": "bread", "name": "Bread", "category": "food",
            "unit": "loaf", "unit_price_cents": 125, "stock_quantity": 3,
            "weight_grams": 250, "need_relief": {"hunger": 20},
        }])
        model["products"][0]["need_relief"]["hunger"] = 100
        model["products"].append({"product_id": "injected"})
        self.assertEqual(self.world.products["bread"].need_relief["hunger"], 20)
        self.assertEqual(self.world.businesses["market"].inventory["bread"], 3)
        self.world.clock = self.world.clock.replace(hour=21)
        self.assertFalse(self.bridge.read_shop_catalog("player-1", "market")["is_open"])

    def test_read_shop_catalog_rejects_unknown_actor_or_business(self):
        with self.assertRaisesRegex(ValueError, "unknown person"):
            self.bridge.read_shop_catalog("missing", "market")
        with self.assertRaisesRegex(ValueError, "unknown business"):
            self.bridge.read_shop_catalog("player-1", "missing")

    def test_read_memories_returns_detached_event_evidence_without_claiming_observation(self):
        event=self.world.emit("social.greeted","social_interaction",("player-1","npc-1"),
                              {"topic":"weather","nested":{"value":1}})
        model=self.bridge.read_memories("npc-1")
        self.assertEqual(model["person_id"],"npc-1")
        self.assertEqual(model["returned_count"],2)
        record=model["records"][-1]
        self.assertEqual(record["event_id"],event.event_id)
        self.assertEqual(record["provenance"],"participant_event")
        self.assertIsNone(record["confidence"])
        self.assertEqual(record["retention"],"event_log_lifetime")
        record["payload"]["nested"]["value"]=99
        self.assertEqual(event.payload["nested"]["value"],1)
        self.assertEqual(self.world.people["npc-1"].memories[-1],event.event_id)

    def test_read_memories_pages_older_evidence_without_gaps_or_duplicates(self):
        # Exclude the setup-time person.created event so fixture ordinals are exact.
        self.world.people["npc-1"].memories.clear()
        for index in range(5):
            self.world.emit(
                f"memory.fixture.{index}","pagination_fixture",("npc-1",),
                {"ordinal":index+1}
            )
        latest=self.bridge.read_memories("npc-1",limit=2)
        self.assertEqual([item["payload"]["ordinal"] for item in latest["records"]],[4,5])
        self.assertTrue(latest["has_older"])
        self.assertEqual(latest["next_before_sequence"],latest["records"][0]["sequence"])

        # A later event must not move an already-issued older-page cursor.
        appended=self.world.emit(
            "memory.fixture.appended","pagination_fixture",("npc-1",),
            {"ordinal":"later"}
        )
        middle=self.bridge.read_memories(
            "npc-1",limit=2,before_sequence=latest["next_before_sequence"]
        )
        self.assertEqual([item["payload"]["ordinal"] for item in middle["records"]],[2,3])
        self.assertTrue(middle["has_older"])
        self.assertEqual(middle["next_before_sequence"],middle["records"][0]["sequence"])

        oldest=self.bridge.read_memories(
            "npc-1",limit=2,before_sequence=middle["next_before_sequence"]
        )
        self.assertEqual([item["payload"]["ordinal"] for item in oldest["records"]],[1])
        self.assertFalse(oldest["has_older"])
        self.assertIsNone(oldest["next_before_sequence"])
        combined=[item["event_id"] for page in (latest,middle,oldest) for item in page["records"]]
        self.assertEqual(len(combined),len(set(combined)))
        self.assertEqual(len(combined),5)
        self.assertNotIn(appended.event_id,combined)
        fresh=self.bridge.read_memories("npc-1",limit=2)
        self.assertEqual([item["payload"]["ordinal"] for item in fresh["records"]],[5,"later"])

    def test_read_memories_validates_exclusive_page_cursor(self):
        for cursor in (-1,True,False,1.5,"2"):
            with self.subTest(cursor=cursor):
                with self.assertRaisesRegex(ValueError,"before_sequence"):
                    self.bridge.read_memories("npc-1",before_sequence=cursor)
        empty=self.bridge.read_memories("npc-1",before_sequence=0)
        self.assertEqual(empty["records"],[])
        self.assertFalse(empty["has_older"])
        self.assertIsNone(empty["next_before_sequence"])

    def test_read_memories_validates_identity_limit_and_missing_event(self):
        for limit in (0,257,True):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    self.bridge.read_memories("npc-1",limit)
        with self.assertRaisesRegex(ValueError,"unknown person"):
            self.bridge.read_memories("missing")
        with self.assertRaisesRegex(ValueError,"non-empty"):
            self.bridge.read_memories(" ")
        self.world.people["npc-1"].memories.append("evt-999999")
        with self.assertRaisesRegex(ValueError,"unknown event"):
            self.bridge.read_memories("npc-1")

    def test_share_memory_transfers_explicit_event_evidence_to_colocated_recipient(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),
                               {"fact":"the bridge is closed","nested":{"severity":"high"}})
        before=len(self.world.events)
        receipt=self.bridge.dispatch_command(
            "cmd-share","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id,"channel":"in_person"}
        )
        self.assertTrue(receipt.success)
        self.assertEqual(receipt.status,"completed")
        self.assertEqual(len(self.world.events),before+2)
        shared=next(event for event in self.world.events if event.event_id==receipt.result["event_id"])
        self.assertEqual(shared.kind,"npc.memory_shared")
        self.assertEqual(shared.payload["source_event_id"],source.event_id)
        source.payload["nested"]["severity"]="changed"
        self.assertEqual(shared.payload["source_payload"]["nested"]["severity"],"high")
        model=self.bridge.read_memories("npc-1")
        record=next(item for item in model["records"] if item["event_id"]==shared.event_id)
        self.assertEqual(record["provenance"],"communication")
        self.assertEqual(record["payload"]["source_payload"]["nested"]["severity"],"high")
        self.assertIsNone(record["confidence"])
        self.assertEqual(record["retention"],"event_log_lifetime")
        events=len(self.world.events)
        replay=self.bridge.dispatch_command(
            "cmd-share","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id,"channel":"in_person"}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),events)

    def test_multi_recipient_memory_fanout_preserves_per_recipient_lineage_and_converges(self):
        recipient_ids=[f"npc-{index}" for index in range(1,9)]
        for person_id in ["player-1",*recipient_ids]:
            if person_id not in self.world.people:
                self.world.add_person(Person(person_id,person_id,location_id="plaza"))
            else:
                self.world.people[person_id].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"bridge closed"})
        receipt=self.bridge.dispatch_command(
            "cmd-fanout","player-1","share_memory_many",None,
            {"recipient_ids":recipient_ids,"source_event_id":source.event_id,
             "retelling":{"mode":"summary","content":{"notice":"bridge likely closed"}}}
        )
        self.assertTrue(receipt.success)
        self.assertEqual(receipt.result["recipient_ids"],recipient_ids)
        self.assertEqual(len(receipt.result["event_ids"]),8)
        self.assertEqual(len(set(receipt.result["event_ids"])),8)
        self.assertEqual(receipt.emitted_event_count,8)
        fanout_events=[next(event for event in self.world.events if event.event_id==event_id)
                       for event_id in receipt.result["event_ids"]]
        for recipient_id,event in zip(recipient_ids,fanout_events):
            self.assertEqual(event.kind,"npc.memory_shared")
            self.assertEqual(event.payload["recipient_id"],recipient_id)
            self.assertEqual(event.payload["root_source_event_id"],source.event_id)
            self.assertEqual(event.payload["lineage_event_ids"],[source.event_id])
            self.assertEqual(event.payload["retelling_history"][0]["reporter_id"],"player-1")
            record=next(item for item in self.bridge.read_memories(recipient_id)["records"]
                        if item["event_id"]==event.event_id)
            self.assertEqual(record["provenance"],"communication")
        count=len(self.world.events)
        replay=self.bridge.dispatch_command(
            "cmd-fanout","player-1","share_memory_many",None,
            {"recipient_ids":recipient_ids,"source_event_id":source.event_id,
             "retelling":{"mode":"summary","content":{"notice":"bridge likely closed"}}}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),count)

        first_relay=self.bridge.dispatch_command(
            "cmd-fanout-branch-1","npc-1","share_memory","npc-3",
            {"source_event_id":fanout_events[0].event_id}
        )
        second_relay=self.bridge.dispatch_command(
            "cmd-fanout-branch-2","npc-2","share_memory","npc-3",
            {"source_event_id":fanout_events[1].event_id}
        )
        self.assertTrue(first_relay.success)
        self.assertTrue(second_relay.success)
        converged=self.bridge.read_memories("npc-3")["records"]
        branch_records=[item for item in converged
                        if item["event_id"] in {first_relay.result["event_id"],second_relay.result["event_id"]}]
        self.assertEqual(len(branch_records),2)
        self.assertEqual({item["payload"]["root_source_event_id"] for item in branch_records},{source.event_id})
        self.assertEqual(
            {tuple(item["payload"]["lineage_event_ids"]) for item in branch_records},
            {(source.event_id,fanout_events[0].event_id),(source.event_id,fanout_events[1].event_id)}
        )

    def test_multi_recipient_memory_fanout_rejects_all_targets_before_any_delivery(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        self.world.add_person(Person("npc-2","Remote neighbour",location_id="remote"))
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"road closed"})
        before=len(self.world.events)
        receipt=self.bridge.dispatch_command(
            "cmd-fanout-invalid-location","player-1","share_memory_many",None,
            {"recipient_ids":["npc-1","npc-2"],"source_event_id":source.event_id}
        )
        self.assertFalse(receipt.success)
        self.assertEqual(receipt.status,"rejected")
        self.assertEqual(receipt.emitted_event_count,0)
        appended=self.world.events[before:]
        self.assertEqual(len(appended),1)
        self.assertEqual(appended[0].kind,"bridge.command_recorded")
        self.assertFalse(any(event.kind=="npc.memory_shared" for event in appended))

        for command_id,recipient_ids in (
            ("cmd-fanout-duplicate",["npc-1","npc-1"]),
            ("cmd-fanout-self",["npc-1","player-1"]),
            ("cmd-fanout-short",["npc-1"]),
            ("cmd-fanout-too-many",[f"npc-{index}" for index in range(1,10)]),
        ):
            before=len(self.world.events)
            rejected=self.bridge.dispatch_command(
                command_id,"player-1","share_memory_many",None,
                {"recipient_ids":recipient_ids,"source_event_id":source.event_id}
            )
            self.assertFalse(rejected.success)
            self.assertEqual(rejected.emitted_event_count,0)
            self.assertFalse(any(event.kind=="npc.memory_shared" for event in self.world.events[before:]))

    def test_memory_sharing_tracks_root_lineage_across_social_relay(self):
        for person_id in ("player-1","npc-1"):
            self.world.people[person_id].location_id="plaza"
        self.world.add_person(Person("npc-2","Second neighbour",location_id="plaza"))
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"bridge closed"})
        first=self.bridge.dispatch_command("cmd-relay-1","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id,"channel":"in_person"})
        self.assertTrue(first.success)
        first_event=next(event for event in self.world.events if event.event_id==first.result["event_id"])
        self.assertEqual(first_event.payload["root_source_event_id"],source.event_id)
        self.assertEqual(first_event.payload["lineage_event_ids"],[source.event_id])
        self.assertEqual(first_event.payload["transmission_depth"],1)
        second=self.bridge.dispatch_command("cmd-relay-2","npc-1","share_memory","npc-2",
            {"source_event_id":first_event.event_id,"channel":"in_person"})
        self.assertTrue(second.success)
        second_event=next(event for event in self.world.events if event.event_id==second.result["event_id"])
        self.assertEqual(second_event.payload["root_source_event_id"],source.event_id)
        self.assertEqual(second_event.payload["lineage_event_ids"],[source.event_id,first_event.event_id])
        self.assertEqual(second_event.payload["transmission_depth"],2)
        record=next(item for item in self.bridge.read_memories("npc-2")["records"] if item["event_id"]==second_event.event_id)
        self.assertEqual(record["payload"]["root_source_event_id"],source.event_id)
        self.assertEqual(record["payload"]["transmission_depth"],2)

    def test_memory_sharing_records_sender_retelling_without_replacing_source_evidence(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),
                               {"notice":"bridge closed","detail":{"until":"18:00"}})
        receipt=self.bridge.dispatch_command(
            "cmd-retelling-1","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id,
             "retelling":{"mode":"paraphrase","content":{"notice":"the bridge may be closed until six"}}}
        )
        self.assertTrue(receipt.success)
        shared=next(event for event in self.world.events if event.event_id==receipt.result["event_id"])
        self.assertEqual(shared.payload["source_payload"],source.payload)
        self.assertEqual(shared.payload["root_source_event_id"],source.event_id)
        self.assertEqual(shared.payload["retelling_history"],[{
            "reporter_id":"player-1","source_event_id":source.event_id,"mode":"paraphrase",
            "content":{"notice":"the bridge may be closed until six"}}])
        record=next(item for item in self.bridge.read_memories("npc-1")["records"]
                    if item["event_id"]==shared.event_id)
        self.assertEqual(record["payload"]["source_payload"]["notice"],"bridge closed")
        self.assertEqual(record["payload"]["retelling_history"][0]["mode"],"paraphrase")
        record["payload"]["retelling_history"][0]["content"]["notice"]="tampered"
        self.assertEqual(shared.payload["retelling_history"][0]["content"]["notice"],
                         "the bridge may be closed until six")

    def test_memory_sharing_inherits_and_extends_retelling_history_across_relay(self):
        for person_id in ("player-1","npc-1","npc-2"):
            if person_id not in self.world.people:
                self.world.add_person(Person(person_id,person_id,location_id="plaza"))
            else:
                self.world.people[person_id].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"library open"})
        first=self.bridge.dispatch_command(
            "cmd-retelling-2","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id,
             "retelling":{"mode":"summary","content":{"notice":"library is open"}}}
        )
        first_event=next(event for event in self.world.events if event.event_id==first.result["event_id"])
        second=self.bridge.dispatch_command(
            "cmd-retelling-3","npc-1","share_memory","npc-2",
            {"source_event_id":first_event.event_id}
        )
        self.assertTrue(second.success)
        second_event=next(event for event in self.world.events if event.event_id==second.result["event_id"])
        self.assertEqual(second_event.payload["root_source_event_id"],source.event_id)
        self.assertEqual(second_event.payload["retelling_history"],first_event.payload["retelling_history"])
        third=self.bridge.dispatch_command(
            "cmd-retelling-4","npc-2","share_memory","player-1",
            {"source_event_id":second_event.event_id,
             "retelling":{"mode":"uncertain","content":{"notice":"I am not sure the library is open"}}}
        )
        self.assertTrue(third.success)
        third_event=next(event for event in self.world.events if event.event_id==third.result["event_id"])
        self.assertEqual(third_event.payload["root_source_event_id"],source.event_id)
        self.assertEqual(third_event.payload["lineage_event_ids"],
                         [source.event_id,first_event.event_id,second_event.event_id])
        self.assertEqual([item["reporter_id"] for item in third_event.payload["retelling_history"]],
                         ["player-1","npc-2"])
        self.assertEqual([item["source_event_id"] for item in third_event.payload["retelling_history"]],
                         [source.event_id,second_event.event_id])

    def test_memory_sharing_rejects_malformed_retelling_without_partial_event(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"test"})
        invalid=(
            {"mode":"invented","content":{"notice":"test"}},
            {"mode":"summary","content":[]},
            {"mode":"summary","content":{"text":"x"*17000}},
            {"mode":"summary","content":{"notice":"test"},"extra":True},
        )
        for index,retelling in enumerate(invalid):
            with self.subTest(retelling=index):
                before=len(self.world.events)
                receipt=self.bridge.dispatch_command(
                    f"cmd-invalid-retelling-{index}","player-1","share_memory","npc-1",
                    {"source_event_id":source.event_id,"retelling":retelling}
                )
                self.assertFalse(receipt.success)
                self.assertEqual(receipt.status,"rejected")
                self.assertEqual(receipt.emitted_event_count,0)
                appended=self.world.events[before:]
                self.assertEqual(len(appended),1)
                self.assertEqual(appended[0].kind,"bridge.command_recorded")
                self.assertFalse(any(event.kind=="npc.memory_shared" for event in appended))

        before=len(self.world.events)
        with self.assertRaisesRegex(ValueError,"JSON-compatible"):
            self.bridge.dispatch_command(
                "cmd-invalid-retelling-nan","player-1","share_memory","npc-1",
                {"source_event_id":source.event_id,
                 "retelling":{"mode":"summary","content":{"bad":float("nan")}}}
            )
        self.assertEqual(len(self.world.events),before)

    def test_memory_sharing_rejects_malformed_stored_retelling_history(self):
        for person_id in ("player-1","npc-1","npc-2"):
            if person_id not in self.world.people:
                self.world.add_person(Person(person_id,person_id,location_id="plaza"))
            else:
                self.world.people[person_id].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"test"})
        shared=self.world.share_memory("player-1","npc-1",source.event_id)
        shared.payload["retelling_history"]=[{"reporter_id":"player-1","source_event_id":source.event_id,
                                              "mode":"paraphrase","content":[]}]
        before=len(self.world.events)
        with self.assertRaisesRegex(ValueError,"malformed retelling history"):
            self.world.share_memory("npc-1","npc-2",shared.event_id)
        self.assertEqual(len(self.world.events),before)

    def test_memory_sharing_stops_after_eight_transmissions(self):
        for index in range(1,10):
            person_id=f"relay-{index}"
            self.world.add_person(Person(person_id,f"Relay {index}",location_id="plaza"))
        self.world.people["player-1"].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"test"})
        sender="player-1"
        source_id=source.event_id
        for index in range(1,9):
            recipient=f"relay-{index}"
            receipt=self.bridge.dispatch_command(f"cmd-depth-{index}",sender,"share_memory",recipient,
                {"source_event_id":source_id,"channel":"in_person"})
            self.assertTrue(receipt.success)
            source_id=receipt.result["event_id"]
            sender=recipient
        before=len(self.world.events)
        with self.assertRaisesRegex(ValueError,"maximum transmission depth"):
            self.world.share_memory(sender,"relay-9",source_id,"in_person")
        self.assertEqual(len(self.world.events),before)

    def test_memory_sharing_rejects_malformed_existing_lineage(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        self.world.add_person(Person("npc-2","Second neighbour",location_id="plaza"))
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"test"})
        shared=self.world.share_memory("player-1","npc-1",source.event_id)
        shared.payload["lineage_event_ids"]=[source.event_id,source.event_id]
        with self.assertRaisesRegex(ValueError,"invalid source lineage"):
            self.world.share_memory("npc-1","npc-2",shared.event_id)

    def test_infer_memory_records_multiple_owned_sources_as_a_hypothesis(self):
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("player-1",),{"place":"bakery"})
        receipt=self.bridge.dispatch_command(
            "cmd-infer","player-1","infer_memory",
            arguments={"source_event_ids":[first.event_id,second.event_id],"inference_type":"shared_schedule_pattern"}
        )
        self.assertTrue(receipt.success)
        self.assertEqual(receipt.result["provenance"],"inference")
        inferred=next(event for event in self.world.events if event.event_id==receipt.result["event_id"])
        self.assertEqual(inferred.kind,"npc.memory_inferred")
        self.assertEqual(inferred.payload["epistemic_status"],"hypothesis")
        self.assertEqual(inferred.payload["source_event_ids"],[first.event_id,second.event_id])
        self.assertEqual([item["payload"]["place"] for item in inferred.payload["source_evidence"]],["market","bakery"])
        model=self.bridge.read_memories("player-1")
        record=next(item for item in model["records"] if item["event_id"]==inferred.event_id)
        self.assertEqual(record["provenance"],"inference")
        self.assertIsNone(record["confidence"])
        before=len(self.world.events)
        replay=self.bridge.dispatch_command(
            "cmd-infer","player-1","infer_memory",
            arguments={"source_event_ids":[first.event_id,second.event_id],"inference_type":"shared_schedule_pattern"}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),before)

    def test_inferred_hypothesis_can_be_shared_without_becoming_a_fact(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("player-1",),{"place":"bakery"})
        inferred=self.world.infer_memory("player-1",[first.event_id,second.event_id],"shared_schedule_pattern")
        shared=self.bridge.dispatch_command(
            "cmd-rumour","player-1","share_memory","npc-1",
            {"source_event_id":inferred.event_id,"channel":"in_person"}
        )
        self.assertTrue(shared.success)
        received=next(event for event in self.world.events if event.event_id==shared.result["event_id"])
        self.assertEqual(received.kind,"npc.memory_shared")
        self.assertEqual(received.payload["source_kind"],"npc.memory_inferred")
        self.assertEqual(received.payload["source_payload"]["epistemic_status"],"hypothesis")
        model=self.bridge.read_memories("npc-1")
        record=next(item for item in model["records"] if item["event_id"]==received.event_id)
        self.assertEqual(record["provenance"],"communication")
        self.assertEqual(record["payload"]["source_kind"],"npc.memory_inferred")
        self.assertEqual(record["payload"]["source_payload"]["epistemic_status"],"hypothesis")

    def test_infer_memory_rejects_insufficient_duplicate_unknown_or_unowned_evidence(self):
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("npc-1",),{"place":"bakery"})
        with self.assertRaisesRegex(ValueError,"between 2 and 8"):
            self.world.infer_memory("player-1",[first.event_id],"pattern")
        with self.assertRaisesRegex(ValueError,"duplicates"):
            self.world.infer_memory("player-1",[first.event_id,first.event_id],"pattern")
        with self.assertRaisesRegex(ValueError,"unknown source event"):
            self.world.infer_memory("player-1",[first.event_id,"evt-999999"],"pattern")
        with self.assertRaisesRegex(ValueError,"does not have source event"):
            self.world.infer_memory("player-1",[first.event_id,second.event_id],"pattern")
        with self.assertRaisesRegex(ValueError,"lowercase stable label"):
            self.world.infer_memory("player-1",[first.event_id,first.event_id+"x"],"Not Valid")

    def test_contest_memory_preserves_hypothesis_and_counter_evidence_as_unresolved(self):
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("player-1",),{"place":"bakery"})
        hypothesis=self.world.infer_memory("player-1",[first.event_id,second.event_id],"shared_schedule_pattern")
        counter=self.world.emit("shop.opened","fixture",("player-1",),{"place":"market","day":"holiday"})
        before=len(self.world.events)
        receipt=self.bridge.dispatch_command("cmd-contest","player-1","contest_memory",
            arguments={"hypothesis_event_id":hypothesis.event_id,"counter_event_ids":[counter.event_id]})
        self.assertTrue(receipt.success)
        self.assertEqual(receipt.result["epistemic_status"],"contested")
        self.assertEqual(receipt.result["resolution_status"],"unresolved")
        contested=next(event for event in self.world.events if event.event_id==receipt.result["event_id"])
        self.assertEqual(contested.kind,"npc.memory_contested")
        self.assertEqual(contested.payload["hypothesis_evidence"]["event_id"],hypothesis.event_id)
        self.assertEqual(contested.payload["hypothesis_evidence"]["payload"]["epistemic_status"],"hypothesis")
        self.assertEqual(contested.payload["counter_evidence"][0]["payload"]["day"],"holiday")
        self.assertEqual(len(self.world.events),before+2)
        record=next(item for item in self.bridge.read_memories("player-1")["records"] if item["event_id"]==contested.event_id)
        self.assertEqual(record["provenance"],"contestation")
        self.assertEqual(record["epistemic_status"],"contested")
        self.assertEqual(record["resolution_status"],"unresolved")
        self.assertIsNone(record["confidence"])
        replay=self.bridge.dispatch_command("cmd-contest","player-1","contest_memory",
            arguments={"hypothesis_event_id":hypothesis.event_id,"counter_event_ids":[counter.event_id]})
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),before+2)

    def test_contested_hypothesis_can_be_shared_without_resolving_it(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("player-1",),{"place":"bakery"})
        hypothesis=self.world.infer_memory("player-1",[first.event_id,second.event_id],"shared_schedule_pattern")
        counter=self.world.emit("shop.opened","fixture",("player-1",),{"place":"market"})
        contested=self.world.contest_memory("player-1",hypothesis.event_id,[counter.event_id])
        shared=self.bridge.dispatch_command("cmd-contested-share","player-1","share_memory","npc-1",
            {"source_event_id":contested.event_id,"channel":"in_person"})
        self.assertTrue(shared.success)
        received=next(event for event in self.world.events if event.event_id==shared.result["event_id"])
        self.assertEqual(received.payload["source_kind"],"npc.memory_contested")
        self.assertEqual(received.payload["source_payload"]["epistemic_status"],"contested")
        self.assertEqual(received.payload["source_payload"]["resolution_status"],"unresolved")

    def test_contest_memory_rejects_non_hypotheses_unknown_or_unowned_evidence(self):
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("player-1",),{"place":"bakery"})
        hypothesis=self.world.infer_memory("player-1",[first.event_id,second.event_id],"pattern")
        unowned=self.world.emit("shop.opened","fixture",("npc-1",),{"place":"market"})
        plain=self.world.emit("shop.opened","fixture",("player-1",),{"place":"bakery"})
        with self.assertRaisesRegex(ValueError,"between 1 and 8"):
            self.world.contest_memory("player-1",hypothesis.event_id,[])
        with self.assertRaisesRegex(ValueError,"duplicates"):
            self.world.contest_memory("player-1",hypothesis.event_id,[plain.event_id,plain.event_id])
        with self.assertRaisesRegex(ValueError,"unknown counter-evidence"):
            self.world.contest_memory("player-1",hypothesis.event_id,["evt-999999"])
        with self.assertRaisesRegex(ValueError,"does not have counter-evidence"):
            self.world.contest_memory("player-1",hypothesis.event_id,[unowned.event_id])
        with self.assertRaisesRegex(ValueError,"not an unresolved inference hypothesis"):
            self.world.contest_memory("player-1",first.event_id,[plain.event_id])
        with self.assertRaisesRegex(ValueError,"cannot cite the hypothesis itself"):
            self.world.contest_memory("player-1",hypothesis.event_id,[hypothesis.event_id])
        with self.assertRaisesRegex(ValueError,"does not have the hypothesis"):
            self.world.contest_memory("npc-1",hypothesis.event_id,[plain.event_id])

    def test_contest_memory_rejects_malformed_counter_evidence_without_partial_event(self):
        first=self.world.emit("shop.closed","fixture",("player-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("player-1",),{"place":"bakery"})
        hypothesis=self.world.infer_memory("player-1",[first.event_id,second.event_id],"pattern")
        counter=self.world.emit("shop.opened","fixture",("player-1",),{"place":"market"})
        counter.payload["invalid"]=float("nan")
        before=len(self.world.events)
        with self.assertRaisesRegex(ValueError,"JSON-compatible"):
            self.world.contest_memory("player-1",hypothesis.event_id,[counter.event_id])
        self.assertEqual(len(self.world.events),before)

    def test_memory_read_model_deduplicates_convergent_relay_branches_by_root(self):
        for person_id in ("player-1","npc-1","npc-2","npc-3"):
            if person_id not in self.world.people:
                self.world.add_person(Person(person_id,person_id,location_id="plaza"))
            else:
                self.world.people[person_id].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"notice":"one source"})
        deliveries=self.world.share_memory_many("player-1",["npc-1","npc-2"],source.event_id)
        first_branch=self.world.share_memory("npc-1","npc-3",deliveries[0].event_id)
        second_branch=self.world.share_memory("npc-2","npc-3",deliveries[1].event_id)
        self.assertNotEqual(first_branch.event_id,second_branch.event_id)
        self.assertEqual(first_branch.payload["root_source_event_id"],source.event_id)
        self.assertEqual(second_branch.payload["root_source_event_id"],source.event_id)

        inferred=self.world.infer_memory(
            "npc-3",[first_branch.event_id,second_branch.event_id],"convergent_relay_pattern"
        )
        record=next(item for item in self.bridge.read_memories("npc-3")["records"]
                    if item["event_id"]==inferred.event_id)
        self.assertEqual(record["source_root_event_ids"],[source.event_id])
        self.assertEqual(record["distinct_source_root_count"],1)

    def test_memory_read_model_counts_distinct_original_source_roots(self):
        first=self.world.emit("shop.closed","fixture",("npc-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("npc-1",),{"place":"bakery"})
        inferred=self.world.infer_memory(
            "npc-1",[first.event_id,second.event_id],"two_source_pattern"
        )
        record=next(item for item in self.bridge.read_memories("npc-1")["records"]
                    if item["event_id"]==inferred.event_id)
        self.assertEqual(record["source_root_event_ids"],[first.event_id,second.event_id])
        self.assertEqual(record["distinct_source_root_count"],2)

    def test_memory_read_model_keeps_hypothesis_and_counter_roots_separate(self):
        first=self.world.emit("shop.closed","fixture",("npc-1",),{"place":"market"})
        second=self.world.emit("shop.closed","fixture",("npc-1",),{"place":"bakery"})
        counter=self.world.emit("shop.opened","fixture",("npc-1",),{"place":"market"})
        hypothesis=self.world.infer_memory(
            "npc-1",[first.event_id,second.event_id],"opening_pattern"
        )
        contested=self.world.contest_memory("npc-1",hypothesis.event_id,[counter.event_id])
        record=next(item for item in self.bridge.read_memories("npc-1")["records"]
                    if item["event_id"]==contested.event_id)
        self.assertEqual(record["hypothesis_source_root_event_ids"],[first.event_id,second.event_id])
        self.assertEqual(record["counter_source_root_event_ids"],[counter.event_id])
        self.assertEqual(record["source_root_event_ids"],[first.event_id,second.event_id,counter.event_id])
        self.assertEqual(record["distinct_source_root_count"],3)
        self.assertEqual(record["epistemic_status"],"contested")
        self.assertEqual(record["resolution_status"],"unresolved")

    def test_memory_read_model_resolves_deep_inference_chain_without_recursion(self):
        first=self.world.emit("world.notice","fixture",(),{"notice":"first root"})
        second=self.world.emit("world.notice","fixture",(),{"notice":"second root"})
        previous=self.world.emit(
            "npc.memory_inferred","fixture",(),
            {"source_event_ids":[first.event_id,second.event_id]},
        )
        for _ in range(1100):
            previous=self.world.emit(
                "npc.memory_inferred","fixture",(),
                {"source_event_ids":[previous.event_id,second.event_id]},
            )
        self.world.people["npc-1"].memories.append(previous.event_id)

        record=next(item for item in self.bridge.read_memories("npc-1")["records"]
                    if item["event_id"]==previous.event_id)
        self.assertEqual(record["source_root_event_ids"],[first.event_id,second.event_id])
        self.assertEqual(record["distinct_source_root_count"],2)

    def test_memory_read_model_rejects_cyclic_source_lineage(self):
        self.world.people["npc-1"].location_id="plaza"
        self.world.add_person(Person("npc-3","Second reader",location_id="plaza"))
        source=self.world.emit("world.notice","fixture",("npc-1",),{"notice":"cycle fixture"})
        shared=self.world.share_memory("npc-1","npc-3",source.event_id)
        shared.payload["root_source_event_id"]=shared.event_id
        shared.payload["lineage_event_ids"]=[shared.event_id,source.event_id]
        shared.payload["transmission_depth"]=2
        with self.assertRaisesRegex(ValueError,"source lineage contains a cycle"):
            self.bridge.read_memories("npc-3")
        shared.payload["root_source_event_id"]=source.event_id
        shared.payload["lineage_event_ids"]=[source.event_id,source.event_id]
        with self.assertRaisesRegex(ValueError,"malformed source lineage"):
            self.bridge.read_memories("npc-3")

    def test_observe_event_records_direct_same_tick_co_located_evidence(self):
        for person_id in ("player-1","npc-1"):
            self.world.people[person_id].location_id="plaza"
        source=self.world.emit("social.greeted","fixture",("player-1","npc-1"),
                               {"topic":"weather","nested":{"detail":"rain"}})
        self.world.people["observer-1"]=Person("observer-1","Witness",location_id="plaza")
        self.world.people["observer-2"]=Person("observer-2","Second witness",location_id="plaza")
        receipt=self.bridge.dispatch_command(
            "cmd-observe","observer-1","observe_event",arguments={"source_event_id":source.event_id}
        )
        self.assertTrue(receipt.success)
        self.assertEqual(receipt.result["provenance"],"observation")
        observed=next(event for event in self.world.events if event.event_id==receipt.result["event_id"])
        self.assertEqual(observed.kind,"npc.memory_observed")
        self.assertEqual(observed.payload["observer_id"],"observer-1")
        self.assertEqual(observed.payload["source_event_id"],source.event_id)
        self.assertEqual(observed.payload["observation_mode"],"co_located_same_tick")
        model=self.bridge.read_memories("observer-1")
        record=next(item for item in model["records"] if item["event_id"]==observed.event_id)
        self.assertEqual(record["provenance"],"observation")
        self.assertIsNone(record["confidence"])
        self.assertEqual(record["payload"]["source_payload"]["nested"]["detail"],"rain")

        second=self.bridge.dispatch_command(
            "cmd-observe-second","observer-2","observe_event",
            arguments={"source_event_id":source.event_id}
        )
        self.assertTrue(second.success)
        second_observation=next(event for event in self.world.events
                                if event.event_id==second.result["event_id"])
        self.assertEqual(second_observation.payload["observer_id"],"observer-2")
        self.assertEqual(second_observation.payload["source_event_id"],source.event_id)
        second_record=next(item for item in self.bridge.read_memories("observer-2")["records"]
                           if item["event_id"]==second_observation.event_id)
        self.assertEqual(second_record["source_root_event_ids"],[source.event_id])
        self.assertEqual(record["source_root_event_ids"],[source.event_id])
        self.assertNotEqual(observed.event_id,second_observation.event_id)

        replay=self.bridge.dispatch_command(
            "cmd-observe","observer-1","observe_event",arguments={"source_event_id":source.event_id}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(len([event for event in self.world.events if event.kind=="npc.memory_observed"]),2)

    def test_observe_event_rejects_non_witnesses_and_stale_events(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        self.world.people["observer-1"]=Person("observer-1","Witness",location_id="elsewhere")
        source=self.world.emit("social.greeted","fixture",("player-1","npc-1"),{"topic":"weather"})
        remote=self.bridge.dispatch_command(
            "cmd-remote-observe","observer-1","observe_event",arguments={"source_event_id":source.event_id}
        )
        self.assertEqual(remote.status,"rejected")
        self.assertIn("co-located",remote.error_message)
        self.world.people["observer-1"].location_id="plaza"
        self.world.advance(1)
        stale=self.bridge.dispatch_command(
            "cmd-stale-observe","observer-1","observe_event",arguments={"source_event_id":source.event_id}
        )
        self.assertEqual(stale.status,"rejected")
        self.assertIn("current world tick",stale.error_message)
        with self.assertRaisesRegex(ValueError,"participant cannot separately observe"):
            self.world.observe_event("player-1",source.event_id)

    def test_memory_transfer_rejects_non_json_source_payload_without_crashing_bridge(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        source=self.world.emit("world.notice","fixture",("player-1",),{"fact":"closed"})
        source.payload["invalid"]=object()
        before=len(self.world.events)
        shared=self.bridge.dispatch_command(
            "cmd-invalid-share","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id}
        )
        self.assertEqual(shared.status,"rejected")
        self.assertIn("JSON-compatible",shared.error_message)
        self.assertEqual(len(self.world.events),before+1)
        self.assertFalse(any(event.kind=="npc.memory_shared" for event in self.world.events))

        self.world.people["observer-1"]=Person("observer-1","Witness",location_id="plaza")
        observed_source=self.world.emit(
            "world.notice","fixture",("player-1",),{"fact":"unsafe numeric payload"}
        )
        observed_source.payload["invalid"]=float("nan")
        before=len(self.world.events)
        observed=self.bridge.dispatch_command(
            "cmd-invalid-observe","observer-1","observe_event",
            arguments={"source_event_id":observed_source.event_id}
        )
        self.assertEqual(observed.status,"rejected")
        self.assertIn("JSON-compatible",observed.error_message)
        self.assertEqual(len(self.world.events),before+1)
        self.assertFalse(any(event.kind=="npc.memory_observed" for event in self.world.events))

    def test_share_memory_rejects_unknown_or_unavailable_evidence(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="elsewhere"
        source=self.world.emit("world.notice","fixture",("player-1",),{"fact":"closed"})
        remote=self.bridge.dispatch_command(
            "cmd-remote-share","player-1","share_memory","npc-1",
            {"source_event_id":source.event_id}
        )
        self.assertEqual(remote.status,"rejected")
        self.assertIn("same location",remote.error_message)
        self.world.people["npc-1"].location_id="plaza"
        unowned=self.bridge.dispatch_command(
            "cmd-unowned-share","npc-1","share_memory","player-1",
            {"source_event_id":source.event_id}
        )
        self.assertEqual(unowned.status,"rejected")
        self.assertIn("does not have the source event",unowned.error_message)
        missing=self.bridge.dispatch_command(
            "cmd-missing-share","player-1","share_memory","npc-1",
            {"source_event_id":"evt-999999"}
        )
        self.assertEqual(missing.status,"rejected")
        self.assertIn("unknown source event",missing.error_message)

    def test_read_person_rejects_unknown_identity(self):
        with self.assertRaisesRegex(ValueError,"unknown person"):
            self.bridge.read_person("missing")

    def test_dispatch_rejects_malformed_command_ids_and_arguments(self):
        for command_id in ("", "with spaces", "x"*129, "../unsafe"):
            with self.subTest(command_id=command_id):
                with self.assertRaises(ValueError):
                    self.bridge.dispatch_command(command_id,"player-1","interact")
        with self.assertRaisesRegex(ValueError,"JSON object"):
            self.bridge.dispatch_command("bad-json","player-1","interact",arguments=["not","an","object"])
        before=len(self.world.events)
        with self.assertRaisesRegex(ValueError,"JSON-compatible"):
            self.bridge.dispatch_command("bad-nan","player-1","interact",arguments={"value":float("nan")})
        self.assertEqual(len(self.world.events),before)

    def test_supported_commands_are_explicit_and_versioned(self):
        self.assertEqual(self.bridge.CONTRACT_VERSION,1)
        self.assertEqual(self.bridge.SUPPORTED_COMMANDS,{
            "interact","travel","register_presence","start_activity","adjust_needs","social_interaction","share_memory","share_memory_many","observe_event","infer_memory","contest_memory","purchase_product","consume_product","accept_job","create_work_task","start_work_task","advance_work_task","pause_work_task","resume_work_task","submit_work_task","complete_work_task","store_product","take_product"
        })

    def test_register_presence_updates_location_with_a_persisted_idempotent_receipt(self):
        self.world.add_route_node(RouteNode("plaza","Neighbourhood plaza"))
        first=self.bridge.dispatch_command("cmd-presence","player-1","register_presence","plaza",{})
        self.assertEqual(first.status,"completed")
        self.assertTrue(first.success)
        self.assertTrue(first.result["changed"])
        self.assertEqual(self.world.people["player-1"].location_id,"plaza")
        self.assertEqual(self.world.events[first.first_event_sequence-1].kind,"person.location_changed")
        event_count=len(self.world.events)
        replay=self.bridge.dispatch_command("cmd-presence","player-1","register_presence","plaza",{})
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),event_count)
        self.assertEqual(replay.result,first.result)

    def test_register_presence_rejects_unknown_locations_and_active_journeys(self):
        unknown=self.bridge.dispatch_command("cmd-presence-unknown","player-1","register_presence","missing",{})
        self.assertEqual(unknown.status,"rejected")
        self.assertFalse(unknown.success)
        self.assertIsNone(self.world.people["player-1"].location_id)
        self.world.add_route_node(RouteNode("origin","Origin"))
        self.world.add_route_node(RouteNode("destination","Destination"))
        self.world.people["player-1"].active_journey={
            "origin_id":"origin","destination_id":"destination","mode":"walk",
            "total_minutes":5,"remaining_minutes":3
        }
        during_journey=self.bridge.dispatch_command("cmd-presence-journey","player-1","register_presence","destination",{})
        self.assertEqual(during_journey.status,"rejected")
        self.assertIsNone(self.world.people["player-1"].location_id)

    def test_adjust_needs_command_is_persisted_idempotent_and_updates_energy_projection(self):
        person=self.world.people["player-1"]
        initial_needs=dict(person.needs)
        command={
            "command_id":"cmd-player-needs",
            "actor_id":"player-1",
            "action":"adjust_needs",
            "target_id":None,
            "arguments":{"changes":{"energy":-8,"hunger":5,"social":-3}}
        }
        first=self.bridge.dispatch_command(**command)
        self.assertEqual(first.status,"completed")
        self.assertTrue(first.success)
        self.assertEqual(person.needs["energy"],max(0,initial_needs["energy"]-8))
        self.assertEqual(person.needs["hunger"],min(100,initial_needs["hunger"]+5))
        self.assertEqual(person.needs["social"],max(0,initial_needs["social"]-3))
        self.assertEqual(person.energy,100-person.needs["energy"])
        event_count=len(self.world.events)
        replay=self.bridge.dispatch_command(**command)
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.result,first.result)
        self.assertEqual(len(self.world.events),event_count)
        self.assertEqual(person.energy,100-person.needs["energy"])

    def test_interaction_command_executes_and_replay_does_not_duplicate_events(self):
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture")
        before=len(self.world.events)
        first=self.bridge.dispatch_command("cmd-lamp","player-1","interact","lamp",{"verb":"activate"})
        self.assertEqual(first.status,"completed")
        self.assertTrue(first.success)
        self.assertFalse(first.replayed)
        self.assertTrue(self.world.interactables["lamp"].state["active"])
        after=len(self.world.events)
        self.assertEqual(first.emitted_event_count,1)
        second=self.bridge.dispatch_command("cmd-lamp","player-1","interact","lamp",{"verb":"activate"})
        self.assertTrue(second.replayed)
        self.assertEqual(len(self.world.events),after)
        self.assertEqual(second.first_event_sequence,first.first_event_sequence)
        self.assertEqual(len(self.world.events),before+2)

    def test_private_interaction_is_a_recorded_domain_denial(self):
        self.world.interactables["private-door"]=Interactable(
            "private-door","Private door","door","private",owner_id="npc-1"
        )
        receipt=self.bridge.dispatch_command(
            "cmd-denied","player-1","interact","private-door",{"verb":"open"}
        )
        self.assertEqual(receipt.status,"completed")
        self.assertFalse(receipt.success)
        self.assertNotIn("open",self.world.interactables["private-door"].state)
        self.assertEqual(self.world.events[receipt.last_event_sequence-1].kind,"interaction.denied")

    def test_command_id_cannot_be_reused_for_a_different_request(self):
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture")
        self.bridge.dispatch_command("cmd-unique","player-1","interact","lamp",{"verb":"activate"})
        with self.assertRaisesRegex(ValueError,"different request"):
            self.bridge.dispatch_command("cmd-unique","player-1","interact","lamp",{"verb":"deactivate"})

    def test_command_idempotency_survives_snapshot_restore(self):
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture")
        first=self.bridge.dispatch_command("cmd-persist","player-1","interact","lamp",{"verb":"activate"})
        restored=World.from_json(self.world.to_json())
        restored_bridge=SimulationBridge(restored)
        event_count=len(restored.events)
        replay=restored_bridge.dispatch_command("cmd-persist","player-1","interact","lamp",{"verb":"activate"})
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.result,first.result)
        self.assertEqual(len(restored.events),event_count)
        self.assertTrue(restored.interactables["lamp"].state["active"])

    def test_travel_command_uses_kernel_route_and_authoritative_clock(self):
        self.world.add_route_node(RouteNode("origin","Origin"))
        self.world.add_route_node(RouteNode("destination","Destination"))
        self.world.add_route_edge(RouteEdge("road","origin","destination",500,5,["walk"]))
        self.world.people["player-1"].location_id="origin"
        receipt=self.bridge.dispatch_command("cmd-travel","player-1","travel","destination",{"mode":"walk"})
        self.assertEqual(receipt.status,"completed")
        self.assertTrue(receipt.success)
        self.assertEqual(self.world.people["player-1"].location_id,"destination")
        self.assertEqual(self.world.clock.strftime("%H:%M"),"08:05")
        self.assertEqual(receipt.result["route"]["minutes"],5)

    def test_travel_command_retry_does_not_repeat_time_or_journey(self):
        self.world.add_route_node(RouteNode("origin","Origin"))
        self.world.add_route_node(RouteNode("destination","Destination"))
        self.world.add_route_edge(RouteEdge("road","origin","destination",500,5,["walk"]))
        self.world.people["player-1"].location_id="origin"
        first=self.bridge.dispatch_command("cmd-travel-once","player-1","travel","destination")
        events=len(self.world.events)
        clock=self.world.clock
        second=self.bridge.dispatch_command("cmd-travel-once","player-1","travel","destination")
        self.assertTrue(second.replayed)
        self.assertEqual(self.world.clock,clock)
        self.assertEqual(len(self.world.events),events)
        self.assertEqual(first.result,second.result)

    def test_social_command_uses_shared_kernel_relationship_rules(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        receipt=self.bridge.dispatch_command(
            "cmd-greet","player-1","social_interaction","npc-1",
            {"action_id":"greet","channel":"in_person"}
        )
        self.assertEqual(receipt.status,"completed")
        self.assertTrue(receipt.success)
        self.assertGreater(self.world.relationship_value("player-1","npc-1","familiarity"),0)
        self.assertGreater(self.world.relationship_value("npc-1","player-1","trust"),0)

    def test_social_rejection_is_a_completed_command_with_negative_outcome(self):
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        self.world.set_relationship("npc-1","player-1","trust",0)
        receipt=self.bridge.dispatch_command(
            "cmd-invite","player-1","social_interaction","npc-1",
            {"action_id":"apologize","channel":"in_person"}
        )
        self.assertEqual(receipt.status,"completed")
        self.assertFalse(receipt.success)
        self.assertEqual(receipt.result["accepted"],False)
        self.assertEqual(receipt.result["reason"],"trust_required")
        self.assertEqual(receipt.result["required_trust"],20)

    def test_purchase_command_records_transaction_and_is_idempotent(self):
        self.world.add_product(Product("bread","Bread","food","loaf",100))
        self.world.add_business(Business(
            "market","Market","retail",cash_cents=1000,
            inventory={"bread":3},prices={"bread":100}
        ))
        first=self.bridge.dispatch_command(
            "cmd-buy","player-1","purchase_product","market",
            {"product_id":"bread","quantity":1}
        )
        self.assertEqual(first.status,"completed")
        self.assertTrue(first.success)
        self.assertEqual(first.result["transaction"]["amount_cents"],100)
        self.assertEqual(self.world.people["player-1"].money_cents,900)
        self.assertEqual(self.world.people["player-1"].inventory["bread"],1)
        event_count=len(self.world.events)
        transaction_count=len(self.world.transactions)
        replay=self.bridge.dispatch_command(
            "cmd-buy","player-1","purchase_product","market",
            {"product_id":"bread","quantity":1}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),event_count)
        self.assertEqual(len(self.world.transactions),transaction_count)

    def test_consume_command_applies_existing_need_relief_once(self):
        self.world.add_product(Product("meal","Meal","food","portion",100,{"hunger":20}))
        self.world.people["player-1"].inventory["meal"]=2
        before=self.world.people["player-1"].needs["hunger"]
        receipt=self.bridge.dispatch_command(
            "cmd-eat","player-1","consume_product","meal",{"quantity":1}
        )
        self.assertEqual(receipt.status,"completed")
        self.assertTrue(receipt.success)
        self.assertEqual(self.world.people["player-1"].inventory["meal"],1)
        self.assertEqual(self.world.people["player-1"].needs["hunger"],max(0,before-20))
        event_count=len(self.world.events)
        replay=self.bridge.dispatch_command(
            "cmd-eat","player-1","consume_product","meal",{"quantity":1}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(len(self.world.events),event_count)
        self.assertEqual(self.world.people["player-1"].inventory["meal"],1)

    def test_precondition_rejection_is_persisted_and_not_retried_as_success(self):
        self.world.add_product(Product("meal","Meal","food","portion",100,{"hunger":20}))
        failed=self.bridge.dispatch_command("cmd-no-meal","player-1","consume_product","meal")
        self.assertEqual(failed.status,"rejected")
        self.assertFalse(failed.success)
        self.assertEqual(failed.error_code,"precondition_failed")
        self.world.people["player-1"].inventory["meal"]=1
        event_count=len(self.world.events)
        replay=self.bridge.dispatch_command("cmd-no-meal","player-1","consume_product","meal")
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.status,"rejected")
        self.assertEqual(len(self.world.events),event_count)
        self.assertEqual(self.world.people["player-1"].inventory["meal"],1)

    def test_unknown_command_is_rejected_and_recorded(self):
        before=len(self.world.events)
        receipt=self.bridge.dispatch_command("cmd-unknown","player-1","teleport","somewhere")
        self.assertEqual(receipt.status,"rejected")
        self.assertEqual(receipt.error_code,"precondition_failed")
        self.assertEqual(len(self.world.events),before+1)

    def test_concurrent_retries_execute_one_command_once(self):
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture")
        before=len(self.world.events)
        with ThreadPoolExecutor(max_workers=8) as executor:
            receipts=list(executor.map(
                lambda _: self.bridge.dispatch_command(
                    "cmd-concurrent","player-1","interact","lamp",{"verb":"activate"}
                ),
                range(8)
            ))
        self.assertEqual(sum(not item.replayed for item in receipts),1)
        self.assertEqual(len(self.world.events),before+2)
        self.assertTrue(self.world.interactables["lamp"].state["active"])

    def test_bad_arguments_are_recorded_as_rejections(self):
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture")
        receipt=self.bridge.dispatch_command(
            "cmd-extra","player-1","interact","lamp",{"verb":"activate","extra":1}
        )
        self.assertEqual(receipt.status,"rejected")
        self.assertIn("unexpected command arguments",receipt.error_message)
        self.assertFalse(self.world.interactables["lamp"].state.get("active",False))


    def test_read_nearby_returns_only_co_located_entities_in_stable_order(self):
        self.world.add_route_node(RouteNode("plaza","Plaza"))
        self.world.add_route_node(RouteNode("home","Home"))
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        self.world.interactables["lamp-z"]=Interactable("lamp-z","Lamp Z","fixture",location_id="plaza")
        self.world.interactables["door-a"]=Interactable("door-a","Door A","door",location_id="home")
        page=self.bridge.read_nearby("player-1","plaza")
        self.assertEqual([x["entity_id"] for x in page["entities"]],["lamp-z","npc-1","player-1"])
        self.assertEqual(page["location_id"],"plaza")
        self.assertFalse(page["has_more"])
        self.assertIsNone(page["next_cursor"])

    def test_read_nearby_cursor_pages_without_duplicates(self):
        self.world.add_route_node(RouteNode("plaza","Plaza"))
        self.world.people["player-1"].location_id="plaza"
        self.world.people["npc-1"].location_id="plaza"
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture",location_id="plaza")
        first=self.bridge.read_nearby("player-1","plaza",limit=2)
        second=self.bridge.read_nearby("player-1","plaza",after_cursor=first["next_cursor"],limit=2)
        self.assertEqual(len(first["entities"]),2)
        self.assertTrue(first["has_more"])
        self.assertEqual(len(second["entities"]),1)
        self.assertFalse(second["has_more"])
        self.assertIsNone(second["next_cursor"])
        self.assertTrue(set(x["entity_id"] for x in first["entities"]).isdisjoint(x["entity_id"] for x in second["entities"]))

    def test_read_nearby_hides_private_interaction_options_until_authorized(self):
        self.world.add_route_node(RouteNode("home","Home"))
        self.world.people["player-1"].location_id="home"
        self.world.interactables["private-door"]=Interactable(
            "private-door","Private door","door","private",owner_id="npc-1",location_id="home"
        )
        denied=self.bridge.read_nearby("player-1","home")
        door=next(x for x in denied["entities"] if x["entity_id"]=="private-door")
        self.assertEqual(door["available_interactions"],[])
        self.world.people["player-1"].permissions.append("private-door")
        allowed=self.bridge.read_nearby("player-1","home")
        door=next(x for x in allowed["entities"] if x["entity_id"]=="private-door")
        self.assertIn("open",door["available_interactions"])
        self.assertEqual(len(door["available_interactions"]),6)

    def test_read_nearby_returns_detached_entity_models(self):
        self.world.add_route_node(RouteNode("plaza","Plaza"))
        self.world.people["player-1"].location_id="plaza"
        self.world.interactables["lamp"]=Interactable("lamp","Lamp","fixture",location_id="plaza")
        page=self.bridge.read_nearby("player-1","plaza")
        page["entities"][0]["available_interactions"].clear()
        page["entities"][0]["name"]="Changed"
        self.assertEqual(self.world.interactables["lamp"].name,"Lamp")
        self.assertEqual(self.bridge.read_nearby("player-1","plaza")["entities"][0]["name"],"Lamp")

    def test_read_nearby_validates_actor_location_cursor_and_limit(self):
        self.world.add_route_node(RouteNode("plaza","Plaza"))
        with self.assertRaisesRegex(ValueError,"unknown person"):
            self.bridge.read_nearby("missing","plaza")
        with self.assertRaisesRegex(ValueError,"unknown location"):
            self.bridge.read_nearby("player-1","missing")
        for invalid in (0,-1,True,1.5,"2",257):
            with self.subTest(limit=invalid):
                with self.assertRaisesRegex(ValueError,"limit must be an integer"):
                    self.bridge.read_nearby("player-1","plaza",limit=invalid)
        with self.assertRaisesRegex(ValueError,"unknown or stale"):
            self.bridge.read_nearby("player-1","plaza",after_cursor="person:removed")

    def test_read_nearby_returns_empty_page_for_empty_location(self):
        self.world.add_route_node(RouteNode("empty","Empty"))
        page=self.bridge.read_nearby("player-1","empty")
        self.assertEqual(page["entities"],[])
        self.assertFalse(page["has_more"])
        self.assertIsNone(page["next_cursor"])



class SimulationPersistenceTests(unittest.TestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        from lifesim import SaveStore, SimulationPersistence
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.world.add_person(Person("persist-player", "Player", money_cents=500))
        self.bridge = SimulationBridge(self.world)
        self.persistence = SimulationPersistence(SaveStore(self.temp.name))

    def test_slot_round_trip_restores_world_and_command_idempotency(self):
        self.world.interactables["lamp"] = Interactable("lamp", "Lamp", "fixture")
        first = self.bridge.dispatch_command(
            "persist-command", "persist-player", "interact", "lamp", {"verb": "activate"}
        )
        saved = self.persistence.save_slot("manual-1", self.bridge)
        self.assertEqual(saved["generation"], 1)

        restored = self.persistence.load_slot("manual-1")
        self.assertEqual(restored.read_clock(), self.bridge.read_clock())
        self.assertTrue(restored.read_snapshot()["interactables"]["lamp"]["state"]["active"])
        replay = restored.dispatch_command(
            "persist-command", "persist-player", "interact", "lamp", {"verb": "activate"}
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.result, first.result)

    def test_missing_slot_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            self.persistence.load_slot("missing")

    def test_presentation_state_round_trips_with_the_authoritative_bridge(self):
        presentation = {
            "schema_version": 1,
            "player": {"position": [4.5, 0.25, -2.0], "yaw": 1.2},
        }
        self.persistence.save_slot("presentation", self.bridge, presentation)

        restored, restored_presentation = self.persistence.load_slot_record("presentation")

        self.assertEqual(restored.read_snapshot(), self.bridge.read_snapshot())
        self.assertEqual(restored_presentation, presentation)
        restored_presentation["player"]["position"][0] = -999
        self.assertEqual(self.persistence.load_slot_record("presentation")[1], presentation)

    def test_slot_listing_returns_detached_metadata(self):
        self.persistence.save_slot("manual-1", self.bridge)
        slots = self.persistence.list_slots()
        self.assertEqual(slots[0]["status"], "valid")
        slots[0]["status"] = "tampered"
        self.assertEqual(self.persistence.list_slots()[0]["status"], "valid")

    def test_delete_slot_removes_primary_and_backup(self):
        self.persistence.save_slot("manual-1", self.bridge)
        self.persistence.save_slot("manual-1", self.bridge)
        self.assertTrue(self.persistence.delete_slot("manual-1"))
        self.assertFalse(self.persistence.delete_slot("manual-1"))
        self.assertEqual(self.persistence.list_slots(), [])

    def test_autosave_uses_save_store_rotation_and_validation(self):
        self.persistence.autosave(self.bridge, keep=2)
        self.bridge.advance_world(1)
        self.persistence.autosave(self.bridge, keep=2)
        self.bridge.advance_world(1)
        self.persistence.autosave(self.bridge, keep=2)
        slots = self.persistence.list_slots()
        self.assertEqual([slot["slot_id"] for slot in slots], ["autosave-1", "autosave-2"])
        self.assertEqual(self.persistence.load_slot("autosave-1").read_clock(), "2026-01-01T08:02:00+00:00")

    def test_corrupt_primary_recovers_through_save_store_backup(self):
        from pathlib import Path
        self.persistence.save_slot("manual-1", self.bridge)
        self.bridge.advance_world(5)
        self.persistence.save_slot("manual-1", self.bridge)
        Path(self.temp.name, "manual-1.json").write_text("{broken", encoding="utf-8")
        restored = self.persistence.load_slot("manual-1")
        self.assertEqual(restored.read_clock(), "2026-01-01T08:00:00+00:00")
        self.assertEqual(self.persistence.last_recovery, "backup")

    def test_constructor_and_bridge_arguments_are_type_checked(self):
        from lifesim import SaveStore, SimulationPersistence
        with self.assertRaisesRegex(TypeError, "SaveStore"):
            SimulationPersistence(object())
        with self.assertRaisesRegex(TypeError, "SimulationBridge"):
            self.persistence.save_slot("manual-1", object())
        with self.assertRaisesRegex(TypeError, "SimulationBridge"):
            self.persistence.autosave(object())

    def test_loaded_bridge_can_advance_and_be_saved_again(self):
        self.persistence.save_slot("manual-1", self.bridge)
        restored = self.persistence.load_slot("manual-1")
        receipt = restored.advance_world(3)
        self.assertEqual(receipt.advanced_minutes, 3)
        second = self.persistence.save_slot("manual-1", restored)
        self.assertEqual(second["generation"], 2)
        self.assertEqual(self.persistence.load_slot("manual-1").read_clock(), "2026-01-01T08:03:00+00:00")


class SimulationActivityInterruptionTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.world.add_person(Person("activity-npc","NPC"))

    def test_interrupt_stops_activity_and_records_causal_event(self):
        self.world.start_activity("activity-npc","meditate",10,{"stress":20})
        self.world.advance(2)
        interrupted=self.world.interrupt_activity("activity-npc","urgent_schedule")
        self.assertIsNone(self.world.people["activity-npc"].current_activity)
        self.assertEqual(interrupted["remaining_minutes"],8)
        event=self.world.events[-1]
        self.assertEqual(event.kind,"npc.activity_interrupted")
        self.assertEqual(event.cause,"activity_interruption")
        self.assertEqual(event.payload["reason"],"urgent_schedule")
        self.assertEqual(event.payload["elapsed_minutes"],2)

    def test_interrupt_requires_active_activity_and_valid_reason(self):
        with self.assertRaisesRegex(ValueError,"no active personal activity"):
            self.world.interrupt_activity("activity-npc","external_event")
        self.world.start_activity("activity-npc","meditate",10,{"energy":5})
        for reason in ("", " ", None, "x"*129):
            with self.subTest(reason=reason):
                with self.assertRaisesRegex(ValueError,"reason must contain"):
                    self.world.interrupt_activity("activity-npc",reason)
        self.assertIsNotNone(self.world.people["activity-npc"].current_activity)

    def test_interruption_does_not_consume_product_or_apply_need_relief(self):
        self.world.add_product(Product("meal","Meal","food","portion",100,{"hunger":30}))
        person=self.world.people["activity-npc"]
        person.inventory["meal"]=1
        person.needs["hunger"]=80
        self.world.start_activity("activity-npc","eat",5,product_id="meal")
        self.world.advance(2)
        interrupted=self.world.interrupt_activity("activity-npc","higher_priority_need")
        self.assertEqual(interrupted["remaining_minutes"],3)
        self.assertEqual(person.inventory["meal"],1)
        self.assertEqual(person.needs["hunger"],80)

    def test_planner_reselects_activity_from_current_needs_after_interruption(self):
        self.world.add_building(Building("home","Home","residential",capacity=1))
        self.world.assign_home("activity-npc","home")
        self.world.add_product(Product("meal","Meal","food","portion",100,{"hunger":30}))
        person=self.world.people["activity-npc"]
        person.inventory["meal"]=1
        person.needs["hunger"]=80
        self.world.start_activity("activity-npc","sleep",120,{"energy":60})
        self.world.interrupt_activity("activity-npc","hunger_priority")
        replanned=self.world.plan_autonomous_activity("activity-npc")
        self.assertEqual(replanned["activity_id"],"eat")
        self.assertEqual(replanned["product_id"],"meal")


class SimulationActivityExplanationTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.world.add_person(Person("planner-npc","Planner"))

    def test_explanation_is_read_only_and_returns_ordered_candidates(self):
        person=self.world.people["planner-npc"]
        person.needs["hunger"]=80
        person.needs["thirst"]=80
        self.world.add_product(Product("food-a","Food A","food","portion",100,{"hunger":20}))
        person.inventory["food-a"]=1
        before=(self.world.clock,len(self.world.events),dict(person.needs),dict(person.inventory))
        explanation=self.world.explain_autonomous_activity(person.person_id)
        self.assertEqual(before,(self.world.clock,len(self.world.events),dict(person.needs),dict(person.inventory)))
        self.assertEqual([item["priority"] for item in explanation["candidates"]],[1,2,3,4,5,6])
        self.assertEqual(explanation["selected"]["activity_id"],"eat")
        self.assertEqual(explanation["selected"]["product_id"],"food-a")

    def test_unavailable_higher_priority_candidate_falls_back_to_available_need(self):
        person=self.world.people["planner-npc"]
        person.needs["hunger"]=90
        person.needs["thirst"]=90
        self.world.add_product(Product("water","Water","drink","bottle",100,{"thirst":30}))
        person.inventory["water"]=1
        explanation=self.world.explain_autonomous_activity(person.person_id)
        self.assertEqual(explanation["candidates"][0]["reason"],"no_owned_food")
        self.assertEqual(explanation["selected"]["activity_id"],"drink")
        self.assertEqual(self.world.plan_autonomous_activity(person.person_id)["activity_id"],"drink")

    def test_home_dependent_candidates_explain_location_requirement(self):
        person=self.world.people["planner-npc"]
        person.needs["hygiene"]=90
        person.needs["energy"]=90
        explanation=self.world.explain_autonomous_activity(person.person_id)
        self.assertEqual(explanation["candidates"][2]["reason"],"not_at_home")
        self.assertEqual(explanation["candidates"][3]["reason"],"not_at_home")
        self.assertEqual(explanation["status"],"no_action")
        self.assertIsNone(self.world.plan_autonomous_activity(person.person_id))

    def test_social_candidate_selects_stable_colocated_household_target(self):
        person=self.world.people["planner-npc"]
        person.household_id="house"
        person.location_id="home-node"
        person.needs["social"]=90
        for pid in ("z-person","a-person"):
            other=Person(pid,pid)
            other.household_id="house"
            other.location_id="home-node"
            self.world.add_person(other)
        explanation=self.world.explain_autonomous_activity(person.person_id)
        self.assertEqual(explanation["selected"]["activity_id"],"socialize")
        self.assertEqual(explanation["selected"]["target_person_id"],"a-person")

    def test_blocked_person_reports_current_occupation_without_mutation(self):
        person=self.world.people["planner-npc"]
        self.world.start_activity(person.person_id,"meditate",10,{"stress":5})
        before=(dict(person.current_activity),len(self.world.events))
        explanation=self.world.explain_autonomous_activity(person.person_id)
        self.assertEqual(explanation["status"],"blocked")
        self.assertEqual(explanation["reason"],"activity_in_progress")
        self.assertIsNone(explanation["selected"])
        self.assertEqual(before,(dict(person.current_activity),len(self.world.events)))

    def test_equal_product_relief_uses_stable_product_id_tiebreak(self):
        person=self.world.people["planner-npc"]
        person.needs["hunger"]=80
        for pid in ("food-z","food-a"):
            self.world.add_product(Product(pid,pid,"food","portion",100,{"hunger":25}))
            person.inventory[pid]=1
        explanation=self.world.explain_autonomous_activity(person.person_id)
        self.assertEqual(explanation["selected"]["product_id"],"food-z")


class SimulationBridgeActivityPlanTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.world.add_person(Person("host-npc","Host NPC"))
        self.bridge=SimulationBridge(self.world)

    def test_read_activity_plan_returns_explanation_without_mutating_world(self):
        person=self.world.people["host-npc"]
        person.needs["hunger"]=85
        self.world.add_product(Product("meal","Meal","food","portion",100,{"hunger":30}))
        person.inventory["meal"]=1
        before=(self.world.clock,len(self.world.events),dict(person.needs),dict(person.inventory))
        plan=self.bridge.read_activity_plan(person.person_id)
        self.assertEqual(plan["status"],"ready")
        self.assertEqual(plan["selected"]["activity_id"],"eat")
        self.assertEqual(plan["selected"]["product_id"],"meal")
        self.assertEqual(before,(self.world.clock,len(self.world.events),dict(person.needs),dict(person.inventory)))

    def test_read_activity_plan_rejects_invalid_or_unknown_person(self):
        for person_id in ("", "missing"):
            with self.subTest(person_id=person_id):
                with self.assertRaises(ValueError):
                    self.bridge.read_activity_plan(person_id)

    def test_read_activity_plan_returns_detached_nested_data(self):
        first=self.bridge.read_activity_plan("host-npc")
        first["candidates"][0]["need_relief"]["hunger"]=99
        first["selected"]={"activity_id":"tampered"}
        second=self.bridge.read_activity_plan("host-npc")
        self.assertEqual(second["candidates"][0]["need_relief"],{})
        self.assertNotEqual(second["selected"],{"activity_id":"tampered"})

class WorkplaceAttendanceClaimTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        self.world.add_person(Person("claim-npc-1","Ada"))
        self.world.add_person(Person("claim-npc-2","Luca"))
        self.world.add_building(Building("claim-office-1","Office","workplace"))
        self.world.add_building(Building("claim-office-2","Other Office","workplace"))
        self.evidence=self.world.emit(
            "test.evidence","workplace-claim-fixture",("claim-npc-1",),{"detail":"recorded evidence"}
        )
        self.valid_from=datetime(2026,1,1,9,0,tzinfo=timezone.utc)
        self.valid_until=datetime(2026,1,1,17,0,tzinfo=timezone.utc)

    def make_claim(self,person_id="claim-npc-1",building_id="claim-office-1",valid_from=None,valid_until=None):
        return create_workplace_attendance_claim(
            self.world,person_id,building_id,
            self.valid_from if valid_from is None else valid_from,
            self.valid_until if valid_until is None else valid_until,
        )

    def make_assertion(self,claim=None,polarity=WorkplaceAttendancePolarity.POSITIVE,
                       links=None,source_account_id="npc-account:claim-npc-1",recorded_at=None):
        return create_workplace_attendance_assertion(
            self.world,self.make_claim() if claim is None else claim,polarity,
            (WorkplaceAttendanceEvidenceLink(self.evidence.event_id,WorkplaceAttendanceEvidenceRelation.ASSERTS),)
            if links is None else links,
            source_account_id=source_account_id,recorded_at=recorded_at,
        )

    def test_workplace_attendance_claim_identity_is_versioned_and_stable(self):
        first=self.make_claim()
        second=self.make_claim()
        self.assertEqual(first.claim_id,second.claim_id)
        self.assertTrue(first.claim_id.startswith("npc.workplace_attendance/v1:"))
        record=first.to_dict()
        self.assertEqual(record["namespace"],"npc.workplace_attendance/v1")
        self.assertEqual(record["predicate"],"present_at_workplace")
        self.assertEqual(record["interval_semantics"],"half_open")

    def test_claim_identity_preserves_each_canonical_field(self):
        original=self.make_claim()
        variants=(
            self.make_claim(person_id="claim-npc-2"),
            self.make_claim(building_id="claim-office-2"),
            self.make_claim(valid_from=self.valid_from.replace(hour=10)),
            self.make_claim(valid_until=self.valid_until.replace(hour=18)),
        )
        for variant in variants:
            with self.subTest(claim_id=variant.claim_id):
                self.assertNotEqual(original.claim_id,variant.claim_id)

    def test_claim_identity_does_not_include_assertion_polarity(self):
        claim=self.make_claim()
        positive=self.make_assertion(claim,WorkplaceAttendancePolarity.POSITIVE)
        negative=self.make_assertion(claim,WorkplaceAttendancePolarity.NEGATIVE)
        self.assertEqual(positive.claim_id,negative.claim_id)
        self.assertNotEqual(positive.assertion_id,negative.assertion_id)

    def test_claim_builder_requires_registered_person_and_building(self):
        with self.assertRaisesRegex(ValueError,"unknown subject person"):
            create_workplace_attendance_claim(
                self.world,"missing-person","claim-office-1",self.valid_from,self.valid_until
            )
        with self.assertRaisesRegex(ValueError,"unknown workplace building"):
            create_workplace_attendance_claim(
                self.world,"claim-npc-1","missing-building",self.valid_from,self.valid_until
            )

    def test_claim_rejects_empty_padded_and_control_character_ids(self):
        for person_id in (""," claim-npc-1","claim-npc-1 ","claim\x00npc"):
            with self.subTest(person_id=person_id):
                with self.assertRaises(ValueError):
                    WorkplaceAttendanceClaim(person_id,"claim-office-1",self.valid_from,self.valid_until)

    def test_claim_requires_utc_aware_half_open_validity_interval(self):
        with self.assertRaisesRegex(ValueError,"timezone-aware UTC"):
            WorkplaceAttendanceClaim(
                "claim-npc-1","claim-office-1",datetime(2026,1,1,9),self.valid_until
            )
        with self.assertRaisesRegex(ValueError,"expressed in UTC"):
            WorkplaceAttendanceClaim(
                "claim-npc-1","claim-office-1",
                datetime(2026,1,1,9,tzinfo=timezone(timedelta(hours=1))),self.valid_until
            )
        for end in (self.valid_from,self.valid_from.replace(hour=8)):
            with self.subTest(valid_until=end):
                with self.assertRaisesRegex(ValueError,"valid_from < valid_until"):
                    WorkplaceAttendanceClaim("claim-npc-1","claim-office-1",self.valid_from,end)

    def test_claim_canonicalizes_zero_offset_timestamps_to_utc(self):
        utc_alias=timezone(timedelta(0),"UTC-alias")
        claim=self.make_claim(
            valid_from=self.valid_from.replace(tzinfo=utc_alias),
            valid_until=self.valid_until.replace(tzinfo=utc_alias),
        )
        self.assertTrue(claim.to_dict()["valid_from"].endswith("Z"))
        self.assertEqual(claim.claim_id,self.make_claim().claim_id)

    def test_assertion_supports_three_explicit_polarities(self):
        for polarity in WorkplaceAttendancePolarity:
            with self.subTest(polarity=polarity):
                assertion=self.make_assertion(polarity=polarity)
                self.assertEqual(assertion.to_dict()["polarity"],polarity.value)

    def test_assertion_identity_is_stable_when_evidence_link_order_changes(self):
        second_event=self.world.emit("test.second_evidence","fixture",("claim-npc-2",),{})
        first_link=WorkplaceAttendanceEvidenceLink(
            self.evidence.event_id,WorkplaceAttendanceEvidenceRelation.SUPPORTS
        )
        second_link=WorkplaceAttendanceEvidenceLink(
            second_event.event_id,WorkplaceAttendanceEvidenceRelation.MENTIONS
        )
        first=self.make_assertion(links=(first_link,second_link))
        second=self.make_assertion(links=(second_link,first_link))
        self.assertEqual(first.assertion_id,second.assertion_id)

    def test_assertion_identity_changes_with_polarity_source_time_or_link(self):
        baseline=self.make_assertion()
        alternatives=(
            self.make_assertion(polarity=WorkplaceAttendancePolarity.NEGATIVE),
            self.make_assertion(source_account_id="npc-account:claim-npc-2"),
            self.make_assertion(recorded_at=datetime(2026,1,1,9,0,tzinfo=timezone.utc)),
            self.make_assertion(links=(WorkplaceAttendanceEvidenceLink(
                self.evidence.event_id,WorkplaceAttendanceEvidenceRelation.REFUTES
            ),)),
        )
        for alternative in alternatives:
            with self.subTest(assertion_id=alternative.assertion_id):
                self.assertNotEqual(baseline.assertion_id,alternative.assertion_id)

    def test_evidence_link_rejects_unsupported_relations(self):
        with self.assertRaisesRegex(ValueError,"unsupported"):
            WorkplaceAttendanceEvidenceLink(self.evidence.event_id,"derived_from")
        for relation in WorkplaceAttendanceEvidenceRelation:
            self.assertEqual(
                WorkplaceAttendanceEvidenceLink(self.evidence.event_id,relation).relation,
                relation,
            )

    def test_assertion_requires_nonempty_unique_typed_event_links(self):
        claim=self.make_claim()
        with self.assertRaisesRegex(ValueError,"at least one explicit"):
            WorkplaceAttendanceAssertion(
                claim,WorkplaceAttendancePolarity.POSITIVE,self.world.clock,()
            )
        link=WorkplaceAttendanceEvidenceLink(
            self.evidence.event_id,WorkplaceAttendanceEvidenceRelation.ASSERTS
        )
        with self.assertRaisesRegex(ValueError,"repeat an event ID"):
            WorkplaceAttendanceAssertion(
                claim,WorkplaceAttendancePolarity.POSITIVE,self.world.clock,(link,link)
            )
        with self.assertRaisesRegex(ValueError,"only WorkplaceAttendanceEvidenceLink"):
            WorkplaceAttendanceAssertion(
                claim,WorkplaceAttendancePolarity.POSITIVE,self.world.clock,("event-id",)
            )

    def test_assertion_requires_utc_recorded_at(self):
        with self.assertRaisesRegex(ValueError,"timezone-aware UTC"):
            self.make_assertion(recorded_at=datetime(2026,1,1,8,0))
        with self.assertRaisesRegex(ValueError,"expressed in UTC"):
            self.make_assertion(
                recorded_at=datetime(2026,1,1,8,0,tzinfo=timezone(timedelta(hours=1)))
            )

    def test_assertion_builder_rejects_unknown_evidence_event_ids(self):
        missing=WorkplaceAttendanceEvidenceLink(
            "evt-missing",WorkplaceAttendanceEvidenceRelation.SUPPORTS
        )
        with self.assertRaisesRegex(ValueError,"unknown evidence event"):
            self.make_assertion(links=(missing,))

    def test_assertion_builder_revalidates_claim_entity_references(self):
        claim=self.make_claim()
        self.world.people.pop("claim-npc-1")
        with self.assertRaisesRegex(ValueError,"unknown subject person"):
            self.make_assertion(claim=claim)

    def test_assertion_builder_defaults_recorded_at_to_world_clock_utc(self):
        self.world.clock=datetime(2026,1,1,10,0,tzinfo=timezone(timedelta(hours=2)))
        assertion=self.make_assertion()
        self.assertEqual(
            assertion.to_dict()["recorded_at"],"2026-01-01T08:00:00.000000Z"
        )

    def test_assertion_recorded_at_is_separate_from_claim_validity(self):
        recorded=datetime(2026,1,1,8,0,tzinfo=timezone.utc)
        claim=self.make_claim()
        assertion=self.make_assertion(claim,recorded_at=recorded)
        self.assertLess(assertion.recorded_at,claim.valid_from)
        self.assertNotEqual(assertion.recorded_at,claim.valid_from)

    def test_source_account_is_explicit_and_never_inferred_from_event_participants(self):
        unknown=self.make_assertion(source_account_id=None)
        known=self.make_assertion(source_account_id="npc-account:claim-npc-1")
        self.assertIsNone(unknown.source_account_id)
        self.assertNotEqual(unknown.assertion_id,known.assertion_id)

    def test_assertion_dictionary_is_detached_and_has_no_incident_identity(self):
        assertion=self.make_assertion()
        record=assertion.to_dict()
        record["claim"]["subject_person_id"]="tampered"
        record["evidence_links"][0]["relation"]="refutes"
        self.assertEqual(assertion.claim.subject_person_id,"claim-npc-1")
        self.assertEqual(
            assertion.evidence_links[0].relation,WorkplaceAttendanceEvidenceRelation.ASSERTS
        )
        self.assertNotIn("incident_id",record)
        self.assertNotIn("incident",record)

    def test_multiple_claims_can_link_the_same_event_without_merging_identity(self):
        first=self.make_claim()
        second=self.make_claim(person_id="claim-npc-2")
        first_assertion=self.make_assertion(first)
        second_assertion=self.make_assertion(second)
        self.assertEqual(
            first_assertion.evidence_links[0].event_id,
            second_assertion.evidence_links[0].event_id,
        )
        self.assertNotEqual(first_assertion.claim_id,second_assertion.claim_id)

    def test_claim_and_assertion_factories_do_not_mutate_world_or_snapshot_schema(self):
        before=self.world.snapshot()
        before_event_count=len(self.world.events)
        claim=self.make_claim()
        assertion=self.make_assertion(claim)
        after=self.world.snapshot()
        self.assertEqual(before,after)
        self.assertEqual(after["schema_version"],28)
        self.assertEqual(len(self.world.events),before_event_count)
        self.assertEqual(assertion.claim_id,claim.claim_id)

class EvidenceAcquisitionMetadataTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        for person_id in ("observer","sender","recipient","relay","participant","other"):
            self.world.add_person(Person(person_id,person_id.title()))
            self.world.people[person_id].location_id="shared-room"

    def record_observation(self):
        source=self.world.emit(
            "fixture.source","fixture",("participant",),{"content":"recorded source"}
        )
        return self.world.observe_event("observer",source.event_id)

    def record_share(self):
        source=self.world.emit(
            "fixture.source","fixture",("sender",),{"content":"shared source"}
        )
        return source,self.world.share_memory("sender","recipient",source.event_id)

    def record_inference(self):
        first=self.world.emit("fixture.first","fixture",("observer",),{"value":1})
        second=self.world.emit("fixture.second","fixture",("observer",),{"value":2})
        return self.world.infer_memory("observer",[first.event_id,second.event_id],"cross_reference")

    def test_direct_observation_exposes_only_the_recorded_colocation_fact(self):
        event=self.record_observation()
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.RECORDED_COLOCATED_OBSERVATION)
        self.assertEqual(metadata.observer_person_id,"observer")
        self.assertIsNone(metadata.account_author_person_id)
        self.assertIsNone(metadata.recipient_person_id)
        self.assertIsNone(metadata.channel_id)
        self.assertEqual(metadata.source_event_ids,(event.payload["source_event_id"],))
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.COMPLETE)
        self.assertEqual(metadata.information_path_status,InformationPathStatus.NOT_APPLICABLE)
        self.assertNotIn("line_of_sight",metadata.to_dict())
        self.assertNotIn("heard",metadata.to_dict())
        self.assertNotIn("comprehended",metadata.to_dict())

    def test_direct_observation_source_snapshot_mismatch_is_incomplete(self):
        event=self.record_observation()
        event.payload["source_payload"]["content"]="tampered copy"
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.RECORDED_COLOCATED_OBSERVATION)
        self.assertEqual(metadata.observer_person_id,"observer")
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_direct_observation_with_a_dangling_source_remains_incomplete(self):
        event=self.world.emit(
            "npc.memory_observed","direct_co_located_observation",("observer",),
            {"observer_id":"observer","source_event_id":"evt-missing","observation_mode":"co_located_same_tick"},
        )
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.source_event_ids,("evt-missing",))
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_in_person_relay_separates_account_author_recipient_and_channel(self):
        source,event=self.record_share()
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.IN_PERSON_RELAY)
        self.assertIsNone(metadata.observer_person_id)
        self.assertEqual(metadata.account_author_person_id,"sender")
        self.assertEqual(metadata.recipient_person_id,"recipient")
        self.assertEqual(metadata.channel_id,"in_person")
        self.assertEqual(metadata.source_event_ids,(source.event_id,))
        self.assertEqual(metadata.information_path_event_ids,(source.event_id,))
        self.assertEqual(metadata.information_path_status,InformationPathStatus.COMPLETE)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.COMPLETE)

    def test_nested_relay_path_preserves_order_and_validates_each_hop(self):
        source,first=self.record_share()
        second=self.world.share_memory("recipient","relay",first.event_id)
        metadata=read_evidence_acquisition_metadata(self.world,second.event_id)
        self.assertEqual(metadata.information_path_event_ids,(source.event_id,first.event_id))
        self.assertEqual(metadata.account_author_person_id,"recipient")
        self.assertEqual(metadata.recipient_person_id,"relay")
        self.assertEqual(metadata.information_path_status,InformationPathStatus.COMPLETE)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.COMPLETE)
        first.payload["source_payload"]["content"]="tampered intermediate source copy"
        tampered=read_evidence_acquisition_metadata(self.world,second.event_id)
        self.assertEqual(tampered.information_path_status,InformationPathStatus.INCOMPLETE)
        self.assertEqual(tampered.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_missing_legacy_relay_lineage_is_not_reconstructed(self):
        _,event=self.record_share()
        event.payload.pop("lineage_event_ids")
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.source_event_ids,(event.payload["source_event_id"],))
        self.assertIsNone(metadata.information_path_event_ids)
        self.assertEqual(metadata.information_path_status,InformationPathStatus.UNKNOWN)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_dangling_relay_path_is_preserved_but_marked_incomplete(self):
        _,event=self.record_share()
        source_id=event.payload["source_event_id"]
        event.payload["lineage_event_ids"]=["evt-missing",source_id]
        event.payload["root_source_event_id"]="evt-missing"
        event.payload["transmission_depth"]=2
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.information_path_event_ids,("evt-missing",source_id))
        self.assertEqual(metadata.information_path_status,InformationPathStatus.INCOMPLETE)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_cyclic_or_reversed_relay_edge_is_rejected_fail_closed(self):
        source,first=self.record_share()
        second=self.world.share_memory("recipient","relay",first.event_id)
        first.payload["source_event_id"]=second.event_id
        metadata=read_evidence_acquisition_metadata(self.world,second.event_id)
        self.assertEqual(metadata.information_path_status,InformationPathStatus.INCOMPLETE)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_inference_keeps_account_author_distinct_from_observer_and_sources(self):
        event=self.record_inference()
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.INFERENCE)
        self.assertIsNone(metadata.observer_person_id)
        self.assertEqual(metadata.account_author_person_id,"observer")
        self.assertIsNone(metadata.recipient_person_id)
        self.assertIsNone(metadata.channel_id)
        self.assertEqual(metadata.source_event_ids,tuple(event.payload["source_event_ids"]))
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.COMPLETE)
        self.assertEqual(metadata.information_path_status,InformationPathStatus.NOT_APPLICABLE)

    def test_inference_with_stale_evidence_snapshot_is_incomplete(self):
        event=self.record_inference()
        event.payload["source_evidence"][0]["payload"]["value"]=999
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.INFERENCE)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)

    def test_contestation_preserves_hypothesis_and_counter_evidence_sources(self):
        hypothesis=self.record_inference()
        counter=self.world.emit("fixture.counter","fixture",("observer",),{"value":"counter"})
        event=self.world.contest_memory("observer",hypothesis.event_id,[counter.event_id])
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.CONTESTATION)
        self.assertEqual(metadata.account_author_person_id,"observer")
        self.assertIsNone(metadata.observer_person_id)
        self.assertEqual(metadata.source_event_ids,(hypothesis.event_id,counter.event_id))
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.COMPLETE)
        self.assertEqual(metadata.information_path_status,InformationPathStatus.NOT_APPLICABLE)

    def test_untyped_historical_event_remains_unknown_despite_actor_like_payload(self):
        event=self.world.emit(
            "fixture.legacy","fixture",("observer",),
            {"observer_id":"observer","sender_id":"sender","channel":"in_person"},
        )
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.UNKNOWN)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.UNKNOWN)
        self.assertEqual(metadata.information_path_status,InformationPathStatus.UNKNOWN)
        self.assertIsNone(metadata.observer_person_id)
        self.assertIsNone(metadata.account_author_person_id)
        self.assertIsNone(metadata.source_event_ids)

    def test_recognized_event_with_missing_acquisition_fields_is_incomplete(self):
        event=self.world.emit(
            "npc.memory_observed","direct_co_located_observation",("observer",),{}
        )
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(metadata.acquisition_mode,EvidenceAcquisitionMode.RECORDED_COLOCATED_OBSERVATION)
        self.assertEqual(metadata.provenance_status,ProvenanceStatus.INCOMPLETE)
        self.assertIsNone(metadata.observer_person_id)
        self.assertIsNone(metadata.source_event_ids)

    def test_duplicate_event_ids_fail_closed_and_unknown_requested_id_is_rejected(self):
        event=self.world.emit("fixture.source","fixture",("observer",),{})
        with self.assertRaisesRegex(ValueError,"duplicate event IDs"):
            self.world.events.append(event)
            read_evidence_acquisition_metadata(self.world,event.event_id)
        self.world.events.pop()
        with self.assertRaisesRegex(ValueError,"unknown acquisition event ID"):
            read_evidence_acquisition_metadata(self.world,"evt-not-present")

    def test_metadata_projection_is_read_only_for_every_recognized_event_kind(self):
        direct=self.record_observation()
        _,relay=self.record_share()
        inference=self.record_inference()
        counter=self.world.emit("fixture.counter","fixture",("observer",),{})
        contest=self.world.contest_memory("observer",inference.event_id,[counter.event_id])
        before=self.world.snapshot()
        for event in (direct,relay,inference,contest):
            with self.subTest(kind=event.kind):
                read_evidence_acquisition_metadata(self.world,event.event_id)
        self.assertEqual(self.world.snapshot(),before)
        self.assertEqual(self.world.snapshot()["schema_version"],28)

    def test_metadata_dto_is_frozen_and_serialization_is_detached(self):
        source,event=self.record_share()
        metadata=read_evidence_acquisition_metadata(self.world,event.event_id)
        record=metadata.to_dict()
        record["source_event_ids"].append("tampered")
        record["information_path_event_ids"].append("tampered")
        self.assertEqual(metadata.source_event_ids,(source.event_id,))
        self.assertEqual(metadata.information_path_event_ids,(source.event_id,))
        with self.assertRaises(AttributeError):
            metadata.account_author_person_id="tampered"

    def test_metadata_reader_rejects_empty_or_padded_event_ids(self):
        for event_id in (""," evt-000001","evt-000001 "):
            with self.subTest(event_id=event_id):
                with self.assertRaisesRegex(ValueError,"stable ID"):
                    read_evidence_acquisition_metadata(self.world,event_id)

class ClaimEvidenceDependencyTests(unittest.TestCase):
    def setUp(self):
        self.world=World(datetime(2026,1,1,8,0,tzinfo=timezone.utc))
        person_ids=(
            "subject","participant-a","participant-b","observer-a","observer-b",
            "relay-a","relay-b","recipient-a","recipient-b","inference-author",
        )
        for person_id in person_ids:
            self.world.add_person(Person(person_id,person_id.title()))
            self.world.people[person_id].location_id="shared-room"
        self.world.add_building(Building("dependency-office","Office","workplace"))
        self.valid_from=datetime(2026,1,1,9,0,tzinfo=timezone.utc)
        self.valid_until=datetime(2026,1,1,17,0,tzinfo=timezone.utc)
        self.claim=create_workplace_attendance_claim(
            self.world,"subject","dependency-office",self.valid_from,self.valid_until
        )

    def emit_source(self,participant="participant-a",value="source"):
        return self.world.emit(
            "fixture.source","same-fixture-cause",(participant,),{"value":value}
        )

    def observe(self,observer,source):
        return self.world.observe_event(observer,source.event_id)

    def share(self,sender,recipient,source):
        sender_person=self.world.people[sender]
        if source.event_id not in sender_person.memories:
            sender_person.memories.append(source.event_id)
        return self.world.share_memory(sender,recipient,source.event_id)

    def infer(self,author,sources,label):
        for source in sources:
            if source.event_id not in self.world.people[author].memories:
                self.world.people[author].memories.append(source.event_id)
        return self.world.infer_memory(author,[x.event_id for x in sources],label)

    def assertion(self,event_ids,source_account_id=None,claim=None):
        links=tuple(
            WorkplaceAttendanceEvidenceLink(event_id,WorkplaceAttendanceEvidenceRelation.ASSERTS)
            for event_id in event_ids
        )
        return create_workplace_attendance_assertion(
            self.world,self.claim if claim is None else claim,
            WorkplaceAttendancePolarity.POSITIVE,links,
            source_account_id=source_account_id,
        )

    def classify(self,left,right):
        return classify_claim_evidence_dependency(self.world,left,right)

    def test_distinct_observers_of_one_occurrence_are_independent_only_as_observers(self):
        source=self.emit_source()
        left=self.assertion((self.observe("observer-a",source).event_id,))
        right=self.assertion((self.observe("observer-b",source).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.incident,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.instrument_or_channel,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.left_provenance_status,ProvenanceStatus.COMPLETE)
        self.assertEqual(result.right_provenance_status,ProvenanceStatus.COMPLETE)

    def test_distinct_observers_and_distinct_roots_are_independent(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        left=self.assertion((self.observe("observer-a",source_a).event_id,))
        right=self.assertion((self.observe("observer-b",source_b).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.INDEPENDENT)

    def test_same_observer_on_distinct_roots_is_dependent_only_as_observer(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        left=self.assertion((self.observe("observer-a",source_a).event_id,))
        right=self.assertion((self.observe("observer-a",source_b).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.INDEPENDENT)

    def test_reusing_the_same_acquisition_event_is_dependent(self):
        source=self.emit_source()
        observation=self.observe("observer-a",source)
        left=self.assertion((observation.event_id,))
        right=self.assertion((observation.event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)

    def test_observing_a_relay_is_not_a_direct_observation_of_the_underlying_claim(self):
        source=self.emit_source()
        relay_one=self.share("relay-a","recipient-a",source)
        relay_two=self.share("relay-b","recipient-b",source)
        relay_observation_one=self.observe("observer-a",relay_one)
        relay_observation_two=self.observe("observer-b",relay_two)
        result=self.classify(
            self.assertion((relay_observation_one.event_id,)),
            self.assertion((relay_observation_two.event_id,))
        )
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)

    def test_two_relay_recipients_of_the_same_upstream_source_are_information_dependent(self):
        source=self.emit_source()
        left=self.assertion((self.share("relay-a","recipient-a",source).event_id,))
        right=self.assertion((self.share("relay-a","recipient-b",source).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)

    def test_distinct_relay_paths_with_distinct_origins_are_independent(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        left=self.assertion((self.share("relay-a","recipient-a",source_a).event_id,))
        right=self.assertion((self.share("relay-b","recipient-b",source_b).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.INDEPENDENT)

    def test_same_relay_author_on_distinct_sources_is_information_dependent(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        left=self.assertion((self.share("relay-a","recipient-a",source_a).event_id,))
        right=self.assertion((self.share("relay-a","recipient-b",source_b).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)

    def test_same_explicit_source_account_affects_only_information_path(self):
        source=self.emit_source()
        left=self.assertion((self.observe("observer-a",source).event_id,),"account:shared")
        right=self.assertion((self.observe("observer-b",source).event_id,),"account:shared")
        result=self.classify(left,right)
        self.assertEqual(result.observer,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)

    def test_different_source_account_ids_do_not_establish_independence_without_provenance(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        left=self.assertion((source_a.event_id,),"account:a")
        right=self.assertion((source_b.event_id,),"account:b")
        result=self.classify(left,right)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.left_provenance_status,ProvenanceStatus.UNKNOWN)

    def test_inference_authors_are_not_direct_observers(self):
        sources_a=[self.emit_source(value="a1"),self.emit_source("participant-b","a2")]
        sources_b=[self.emit_source(value="b1"),self.emit_source("participant-b","b2")]
        left_event=self.infer("inference-author",sources_a,"hypothesis_a")
        right_event=self.infer("inference-author",sources_b,"hypothesis_b")
        result=self.classify(
            self.assertion((left_event.event_id,)),
            self.assertion((right_event.event_id,))
        )
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.INDEPENDENT)

    def test_inferences_with_a_common_raw_source_are_information_dependent(self):
        common=self.emit_source(value="common")
        extra_a=self.emit_source("participant-b","a")
        extra_b=self.emit_source(value="b")
        left_event=self.infer("inference-author",[common,extra_a],"hypothesis_a")
        right_event=self.infer("observer-a",[common,extra_b],"hypothesis_b")
        result=self.classify(
            self.assertion((left_event.event_id,)),
            self.assertion((right_event.event_id,))
        )
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)

    def test_contestations_with_a_common_hypothesis_share_information_path(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        hypothesis=self.infer("inference-author",[source_a,source_b],"hypothesis")
        counter_a=self.emit_source(value="counter-a")
        counter_b=self.emit_source("participant-b","counter-b")
        self.world.people["observer-a"].memories.append(hypothesis.event_id)
        self.world.people["observer-a"].memories.append(counter_a.event_id)
        self.world.people["observer-b"].memories.append(hypothesis.event_id)
        self.world.people["observer-b"].memories.append(counter_b.event_id)
        left_event=self.world.contest_memory("observer-a",hypothesis.event_id,[counter_a.event_id])
        right_event=self.world.contest_memory("observer-b",hypothesis.event_id,[counter_b.event_id])
        result=self.classify(
            self.assertion((left_event.event_id,)),
            self.assertion((right_event.event_id,))
        )
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)

    def test_unknown_legacy_actor_fields_never_create_observer_identity(self):
        raw_a=self.world.emit("legacy.event","fixture",("observer-a",),{"observer_id":"observer-a"})
        raw_b=self.world.emit("legacy.event","fixture",("observer-b",),{"observer_id":"observer-b"})
        result=self.classify(
            self.assertion((raw_a.event_id,)),
            self.assertion((raw_b.event_id,))
        )
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.INDEPENDENT)

    def test_incomplete_acquisition_never_proves_independence(self):
        source_a=self.emit_source(value="a")
        source_b=self.emit_source("participant-b","b")
        observation_a=self.observe("observer-a",source_a)
        observation_b=self.observe("observer-b",source_b)
        observation_a.payload["source_payload"]["value"]="tampered"
        result=self.classify(
            self.assertion((observation_a.event_id,)),
            self.assertion((observation_b.event_id,))
        )
        self.assertEqual(result.left_provenance_status,ProvenanceStatus.INCOMPLETE)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.observer,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.UNKNOWN)

    def test_shared_incomplete_acquisition_still_proves_shared_event_identity(self):
        source=self.emit_source()
        observation=self.observe("observer-a",source)
        observation.payload["source_payload"]["value"]="tampered"
        result=self.classify(
            self.assertion((observation.event_id,)),
            self.assertion((observation.event_id,))
        )
        self.assertEqual(result.left_provenance_status,ProvenanceStatus.INCOMPLETE)
        self.assertEqual(result.observer,EvidenceDependencyRelation.DEPENDENT)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.DEPENDENT)

    def test_same_claim_is_required_for_comparison(self):
        other_claim=create_workplace_attendance_claim(
            self.world,"participant-a","dependency-office",self.valid_from,self.valid_until
        )
        raw_a=self.emit_source()
        raw_b=self.emit_source("participant-b","b")
        with self.assertRaisesRegex(ValueError,"same claim"):
            self.classify(
                self.assertion((raw_a.event_id,)),
                self.assertion((raw_b.event_id,),claim=other_claim)
            )

    def test_duplicate_event_ids_fail_closed(self):
        source=self.emit_source()
        observation=self.observe("observer-a",source)
        assertion=self.assertion((observation.event_id,))
        self.world.events.append(source)
        with self.assertRaisesRegex(ValueError,"duplicate event IDs"):
            self.classify(assertion,assertion)

    def test_incident_and_instrument_channel_stay_unknown_without_stable_ids(self):
        source=self.emit_source()
        left=self.assertion((self.share("relay-a","recipient-a",source).event_id,))
        right=self.assertion((self.share("relay-b","recipient-b",source).event_id,))
        result=self.classify(left,right)
        self.assertEqual(result.incident,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.instrument_or_channel,EvidenceDependencyRelation.UNKNOWN)

    def test_assessment_is_symmetric_and_has_no_overall_score(self):
        source=self.emit_source()
        left=self.assertion((self.observe("observer-a",source).event_id,))
        right=self.assertion((self.observe("observer-b",source).event_id,))
        forward=self.classify(left,right)
        reverse=self.classify(right,left)
        self.assertEqual(forward.causal_root,reverse.causal_root)
        self.assertEqual(forward.observer,reverse.observer)
        self.assertEqual(forward.information_path,reverse.information_path)
        self.assertEqual(
            set(forward.to_dict()["dimensions"]),
            {"causal_root","observer","information_path","incident","instrument_or_channel"}
        )
        self.assertNotIn("overall",forward.to_dict())

    def test_classifier_is_read_only_for_events_memories_and_snapshot_schema(self):
        source=self.emit_source()
        left=self.assertion((self.observe("observer-a",source).event_id,))
        right=self.assertion((self.observe("observer-b",source).event_id,))
        before=self.world.snapshot()
        events_before=tuple(self.world.events)
        for _ in range(3):
            self.classify(left,right)
        self.assertEqual(self.world.snapshot(),before)
        self.assertEqual(tuple(self.world.events),events_before)
        self.assertEqual(self.world.snapshot()["schema_version"],28)

    def test_evidence_graph_limits_fail_closed(self):
        sources=[self.emit_source(value=str(i)) for i in range(65)]
        oversized=self.assertion(tuple(item.event_id for item in sources))
        regular_source=self.emit_source("participant-b","regular")
        regular=self.assertion((self.observe("observer-b",regular_source).event_id,))
        result=self.classify(oversized,regular)
        self.assertEqual(result.left_provenance_status,ProvenanceStatus.INCOMPLETE)
        self.assertEqual(result.causal_root,EvidenceDependencyRelation.UNKNOWN)
        self.assertEqual(result.information_path,EvidenceDependencyRelation.UNKNOWN)


from types import SimpleNamespace
from lifesim.reliability import (
    ReliabilityDimension, CalibrationOutcome, EvidenceBasis, AccessEligibility,
    DependencyStatus, SamplingMethod, CalibrationStatus, ReliabilityContext,
    ReliabilitySamplingFrame, ReliabilitySample, ReliabilityCalibrationResult, calibrate_source_reliability,
    wilson_interval,
)


class ReliabilityCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.world.add_person(Person("source", "Source"))

    def context(self, dimension=ReliabilityDimension.COMPETENCE, domain="workplace"):
        return ReliabilityContext(
            "source", dimension, "claim.example/v1", domain, "direct", "observation",
            datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc),
            datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc),
        )

    def frame(self, context, count, method=SamplingMethod.CENSUS, population=None,
              non_response=0, declared_at=None):
        return ReliabilitySamplingFrame(
            "frame-1", context, method,
            declared_at or context.period_start,
            population if population is not None else count,
            count, non_response,
            0.5 if method in (SamplingMethod.RANDOM, SamplingMethod.STRATIFIED_RANDOM,
                              SamplingMethod.SYSTEMATIC) else None,
            True,
        )

    def sample(self, context, index, outcome=CalibrationOutcome.CORRECT, *,
               cluster=None, dependency=DependencyStatus.INDEPENDENT,
               access=AccessEligibility.ELIGIBLE, episode=None, observed_at=None,
               frame_id="frame-1", evidence_ids=None, basis=None):
        if outcome == CalibrationOutcome.UNKNOWN:
            evidence_ids = () if evidence_ids is None else evidence_ids
            basis = EvidenceBasis.UNKNOWN if basis is None else basis
        elif evidence_ids is None or basis is None:
            defaults = {
                ReliabilityDimension.HONESTY: (EvidenceBasis.BELIEF_AND_INTENT_RECORD,
                                                (f"belief-{index}", f"intent-{index}")),
                ReliabilityDimension.COMPETENCE: (EvidenceBasis.AUTHORITATIVE_GROUND_TRUTH,
                                                   (f"truth-{index}",)),
                ReliabilityDimension.RECALL_QUALITY: (EvidenceBasis.SOURCE_PRIOR_RECORD,
                                                       (f"prior-{index}",)),
                ReliabilityDimension.ACCESS: (EvidenceBasis.ACCESS_RECORD,
                                                (f"access-{index}",)),
                ReliabilityDimension.COMMUNICATION_FIDELITY: (EvidenceBasis.IMMEDIATE_PARENT_ACCOUNT,
                                                               (f"parent-{index}",)),
            }
            default_basis, default_ids = defaults[context.dimension]
            basis = default_basis if basis is None else basis
            evidence_ids = default_ids if evidence_ids is None else evidence_ids
        return ReliabilitySample(
            f"sample-{index}", episode or f"episode-{index}", context, frame_id,
            observed_at or context.period_start + timedelta(minutes=index + 1),
            outcome, basis, tuple(evidence_ids),
            cluster if cluster is not None else f"cluster-{index}",
            dependency,
            access if context.dimension == ReliabilityDimension.COMPETENCE else None,
        )

    def add_events(self, samples):
        ids = {
            event_id
            for sample in samples
            for event_id in sample.evidence_event_ids
        }
        self.world.events.extend(SimpleNamespace(event_id=item) for item in sorted(ids))

    def test_wilson_interval_handles_all_successes_and_all_failures(self):
        lower, upper = wilson_interval(30, 30)
        self.assertGreater(lower, 0.88)
        self.assertEqual(upper, 1.0)
        lower, upper = wilson_interval(0, 30)
        self.assertEqual(lower, 0.0)
        self.assertLess(upper, 0.12)

    def test_wilson_interval_rejects_invalid_counts_and_booleans(self):
        for successes, trials in ((0, 0), (2, 1), (True, 5), (1, False), (-1, 5)):
            with self.subTest(successes=successes, trials=trials):
                with self.assertRaises(ValueError):
                    wilson_interval(successes, trials)

    def test_context_requires_ordered_utc_period_and_stable_identity(self):
        with self.assertRaisesRegex(ValueError, "period_start < period_end"):
            ReliabilityContext(
                "source", ReliabilityDimension.COMPETENCE, "claim/v1", "domain",
                "channel", "mode", datetime(2026, 1, 2, tzinfo=timezone.utc),
                datetime(2026, 1, 1, tzinfo=timezone.utc),
            )
        with self.assertRaisesRegex(ValueError, "stable ID"):
            ReliabilityContext(
                "source", ReliabilityDimension.COMPETENCE, "claim/v1", " ",
                "channel", "mode", datetime(2026, 1, 1, tzinfo=timezone.utc),
                datetime(2026, 1, 2, tzinfo=timezone.utc),
            )

    def test_honesty_requires_explicit_belief_and_intent_evidence(self):
        context = self.context(ReliabilityDimension.HONESTY)
        with self.assertRaisesRegex(ValueError, "dimension-specific evidence"):
            self.sample(
                context, 1, CalibrationOutcome.DELIBERATE_MISREPRESENTATION,
                basis=EvidenceBasis.BELIEF_AND_INTENT_RECORD,
                evidence_ids=("belief-only",),
            )

    def test_competence_requires_explicit_eligible_access(self):
        context = self.context()
        with self.assertRaisesRegex(ValueError, "eligible access"):
            self.sample(context, 1, access=AccessEligibility.UNKNOWN)

    def test_sample_must_fall_inside_fixed_utc_cohort(self):
        context = self.context()
        with self.assertRaisesRegex(ValueError, "inside its context period"):
            self.sample(context, 1, observed_at=context.period_end)

    def test_sampling_frame_must_be_declared_before_observation(self):
        context = self.context()
        sample = self.sample(context, 1)
        frame = self.frame(context, 1, declared_at=sample.observed_at + timedelta(minutes=1))
        self.add_events([sample])
        with self.assertRaisesRegex(ValueError, "declared before observations"):
            calibrate_source_reliability(self.world, context, frame, [sample])

    def test_thirty_representative_independent_correct_samples_are_calibrated(self):
        context = self.context()
        samples = [self.sample(context, i) for i in range(30)]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.status, CalibrationStatus.CALIBRATED)
        self.assertEqual(result.independent_sample_count, 30)
        self.assertEqual(result.success_count, 30)
        self.assertEqual(result.failure_count, 0)
        self.assertIsNotNone(result.lower_bound)
        self.assertLessEqual(result.interval_width, 0.20)

    def test_fewer_than_thirty_known_independent_samples_are_insufficient(self):
        context = self.context()
        samples = [self.sample(context, i) for i in range(29)]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.status, CalibrationStatus.INSUFFICIENT)
        self.assertEqual(result.success_count, 29)

    def test_wide_wilson_interval_remains_insufficient_at_thirty_samples(self):
        context = self.context()
        samples = [
            self.sample(context, i, CalibrationOutcome.CORRECT if i < 15 else CalibrationOutcome.INCORRECT)
            for i in range(30)
        ]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.status, CalibrationStatus.INSUFFICIENT)
        self.assertGreater(result.interval_width, 0.20)

    def test_dependent_samples_in_one_cluster_count_once(self):
        context = self.context()
        samples = [
            self.sample(context, 1, cluster="shared-root", dependency=DependencyStatus.DEPENDENT),
            self.sample(context, 2, cluster="shared-root", dependency=DependencyStatus.DEPENDENT),
        ]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.independent_sample_count, 1)
        self.assertEqual(result.success_count, 1)
        self.assertEqual(result.raw_sample_count, 2)

    def test_conflicting_outcomes_in_one_dependency_cluster_become_unknown(self):
        context = self.context()
        samples = [
            self.sample(context, 1, CalibrationOutcome.CORRECT,
                        cluster="shared-root", dependency=DependencyStatus.DEPENDENT),
            self.sample(context, 2, CalibrationOutcome.INCORRECT,
                        cluster="shared-root", dependency=DependencyStatus.DEPENDENT),
        ]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.independent_sample_count, 1)
        self.assertEqual(result.unknown_outcome_count, 1)
        self.assertEqual(result.status, CalibrationStatus.UNAVAILABLE)

    def test_unknown_dependency_does_not_increase_independent_sample_count(self):
        context = self.context()
        sample = self.sample(context, 1, cluster=None, dependency=DependencyStatus.UNKNOWN)
        frame = self.frame(context, 1)
        self.add_events([sample])
        result = calibrate_source_reliability(self.world, context, frame, [sample])
        self.assertEqual(result.independent_sample_count, 0)
        self.assertEqual(result.unknown_dependency_cluster_count, 1)
        self.assertEqual(result.status, CalibrationStatus.UNAVAILABLE)

    def test_biased_sampling_frame_is_descriptive_only(self):
        context = self.context()
        samples = [self.sample(context, i) for i in range(30)]
        frame = self.frame(context, len(samples), SamplingMethod.COMPLAINT_ONLY, population=100)
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.status, CalibrationStatus.DESCRIPTIVE_ONLY)
        self.assertIsNone(result.estimate)
        self.assertEqual(result.success_count, 30)

    def test_nonresponse_prevents_calibrated_status(self):
        context = self.context()
        samples = [self.sample(context, i) for i in range(30)]
        frame = self.frame(context, len(samples), SamplingMethod.RANDOM,
                           population=100, non_response=1)
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.status, CalibrationStatus.DESCRIPTIVE_ONLY)
        self.assertIsNone(result.estimate)

    def test_contexts_cannot_be_pooled(self):
        context = self.context()
        other = self.context(domain="different-domain")
        sample = self.sample(other, 1)
        frame = self.frame(context, 1)
        self.add_events([sample])
        with self.assertRaisesRegex(ValueError, "context mismatch"):
            calibrate_source_reliability(self.world, context, frame, [sample])

    def test_repeated_episode_cannot_inflate_sample_count(self):
        context = self.context()
        samples = [
            self.sample(context, 1, episode="same-episode"),
            self.sample(context, 2, episode="same-episode"),
        ]
        frame = self.frame(context, 2)
        self.add_events(samples)
        with self.assertRaisesRegex(ValueError, "repeated source episode"):
            calibrate_source_reliability(self.world, context, frame, samples)

    def test_honesty_without_belief_and_intent_records_is_unavailable(self):
        context = self.context(ReliabilityDimension.HONESTY)
        sample = self.sample(context, 1, CalibrationOutcome.UNKNOWN)
        frame = self.frame(context, 1)
        result = calibrate_source_reliability(self.world, context, frame, [sample])
        self.assertEqual(result.status, CalibrationStatus.UNAVAILABLE)
        self.assertIsNone(result.estimate)

    def test_access_is_categorical_and_never_scored(self):
        context = self.context(ReliabilityDimension.ACCESS)
        samples = [
            self.sample(context, 1, CalibrationOutcome.ELIGIBLE),
            self.sample(context, 2, CalibrationOutcome.INELIGIBLE),
        ]
        frame = self.frame(context, 2)
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(result.status, CalibrationStatus.CATEGORICAL_ONLY)
        self.assertIsNone(result.estimate)
        self.assertIsNone(result.lower_bound)
        self.assertEqual(result.outcome_counts[CalibrationOutcome.ELIGIBLE.value], 1)
        self.assertEqual(result.outcome_counts[CalibrationOutcome.INELIGIBLE.value], 1)

    def test_missing_evidence_event_is_rejected(self):
        context = self.context()
        sample = self.sample(context, 1)
        frame = self.frame(context, 1)
        with self.assertRaisesRegex(ValueError, "missing evidence event IDs"):
            calibrate_source_reliability(self.world, context, frame, [sample])

    def test_calibration_result_rejects_inconsistent_counts_and_intervals(self):
        context = self.context()
        with self.assertRaisesRegex(ValueError, "exceed independent sample count"):
            ReliabilityCalibrationResult(
                context, CalibrationStatus.CALIBRATED, 1, 1, 2, 0, 0, 0, {},
                1.0, 0.8, 1.0, 0.2, True,
            )
        with self.assertRaisesRegex(ValueError, "lower bound exceeds upper bound"):
            ReliabilityCalibrationResult(
                context, CalibrationStatus.INSUFFICIENT, 30, 30, 15, 15, 0, 0,
                {CalibrationOutcome.CORRECT.value: 15, CalibrationOutcome.INCORRECT.value: 15},
                0.5, 0.8, 0.2, 0.6, True,
            )

    def test_calibration_result_outcome_counts_are_immutable(self):
        context = self.context()
        samples = [self.sample(context, i) for i in range(30)]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        with self.assertRaises(TypeError):
            result.outcome_counts[CalibrationOutcome.CORRECT.value] = 0

    def test_calibration_is_read_only_and_result_serialization_is_detached(self):
        context = self.context()
        samples = [self.sample(context, i) for i in range(30)]
        frame = self.frame(context, len(samples))
        self.add_events(samples)
        before = tuple(self.world.events)
        result = calibrate_source_reliability(self.world, context, frame, samples)
        self.assertEqual(tuple(self.world.events), before)
        detached = result.to_dict()
        detached["outcome_counts"][CalibrationOutcome.CORRECT.value] = 999
        self.assertEqual(result.outcome_counts[CalibrationOutcome.CORRECT.value], 30)
        self.assertEqual(result.status, CalibrationStatus.CALIBRATED)


    def test_unregistered_source_person_is_rejected(self):
        context = self.context()
        sample = self.sample(context, 1)
        frame = self.frame(context, 1)
        self.add_events([sample])
        world_without_source = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        world_without_source.events.extend(self.world.events)
        with self.assertRaisesRegex(ValueError, "source person is not registered"):
            calibrate_source_reliability(world_without_source, context, frame, [sample])


if __name__ == "__main__":
    unittest.main()


class SimulationSidecarProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sidecar_path = Path(__file__).resolve().parents[3] / "production" / "godot" / "tools" / "simulation_sidecar.py"
        spec = importlib.util.spec_from_file_location("life_simulation_sidecar", sidecar_path)
        cls.sidecar = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.sidecar)

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.token = "test-sidecar-token-with-enough-entropy"
        app = self.sidecar.BridgeApplication(
            data_dir=self.temp_dir.name,
            token=self.token,
        )
        self.server = self.sidecar.BridgeTCPServer(("127.0.0.1", 0), app)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp_dir.cleanup()

    def request(self, method, params=None, token=None):
        request = {
            "id": "test-1",
            "method": method,
            "params": params or {},
            "token": self.token if token is None else token,
        }
        with socket.create_connection(("127.0.0.1", self.port), timeout=2) as connection:
            stream = connection.makefile("rwb")
            stream.write(json.dumps(request).encode("utf-8") + b"\n")
            stream.flush()
            return json.loads(stream.readline().decode("utf-8"))

    def test_handshake_reports_contract_and_bounded_methods(self):
        response = self.request("hello")
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["protocol_version"], 1)
        self.assertEqual(response["result"]["contract_version"], 1)
        self.assertIn("dispatch_command", response["result"]["methods"])
        self.assertIn("save_slot", response["result"]["methods"])

    def test_requests_require_the_session_token(self):
        response = self.request("read_clock", token="wrong-token")
        self.assertFalse(response["ok"])
        self.assertEqual(response["error"]["code"], "unauthorized")

    def test_clock_advancement_uses_integer_kernel_minutes(self):
        before = self.request("read_clock")["result"]
        advanced = self.request("advance_world", {"minutes": 30})
        after = self.request("read_clock")["result"]
        self.assertTrue(advanced["ok"])
        self.assertEqual(advanced["result"]["advanced_minutes"], 30)
        self.assertNotEqual(before, after)
        rejected = self.request("advance_world", {"minutes": 1.5})
        self.assertFalse(rejected["ok"])
        self.assertEqual(rejected["error"]["code"], "domain_error")

    def test_nearby_reads_are_detached_and_bounded(self):
        response = self.request("read_nearby", {
            "actor_id": "resident-ada",
            "location_id": "node-residence-a",
            "limit": 1,
        })
        self.assertTrue(response["ok"])
        self.assertEqual(len(response["result"]["entities"]), 1)
        self.assertIn("next_cursor", response["result"])

    def test_command_receipts_are_idempotent_over_the_transport(self):
        request = {
            "command_id": "sidecar-command-1",
            "actor_id": "resident-ada",
            "action": "unsupported_action",
            "target_id": None,
            "arguments": {},
        }
        first = self.request("dispatch_command", request)
        second = self.request("dispatch_command", request)
        self.assertTrue(first["ok"])
        self.assertEqual(first["result"]["status"], "rejected")
        self.assertFalse(first["result"]["replayed"])
        self.assertTrue(second["result"]["replayed"])

    def test_save_load_uses_kernel_owned_persistence(self):
        self.request("advance_world", {"minutes": 45})
        expected_clock = self.request("read_clock")["result"]
        saved = self.request("save_slot", {"slot_id": "bridge-smoke"})
        self.assertTrue(saved["ok"])
        self.request("advance_world", {"minutes": 60})
        loaded = self.request("load_slot", {"slot_id": "bridge-smoke"})
        self.assertTrue(loaded["ok"])
        self.assertEqual(self.request("read_clock")["result"], expected_clock)
        self.assertEqual(self.request("list_slots")["result"][0]["slot_id"], "bridge-smoke")

    def test_server_refuses_non_loopback_bind(self):
        app = self.sidecar.BridgeApplication(
            data_dir=self.temp_dir.name,
            token=self.token,
        )
        with self.assertRaisesRegex(ValueError, "127.0.0.1 only"):
            self.sidecar.BridgeTCPServer(("0.0.0.0", 0), app)
        with self.assertRaisesRegex(ValueError, "127.0.0.1 only"):
            self.sidecar.BridgeTCPServer(("localhost", 0), app)

    def test_invalid_json_is_rejected_and_connection_remains_usable(self):
        with socket.create_connection(("127.0.0.1", self.port), timeout=2) as connection:
            stream = connection.makefile("rwb")
            stream.write(b"{not-json" + bytes([10]))
            stream.flush()
            invalid = json.loads(stream.readline().decode("utf-8"))
            self.assertFalse(invalid["ok"])
            self.assertEqual(invalid["error"]["code"], "invalid_json")
            request = {
                "id": "test-after-invalid",
                "method": "read_clock",
                "params": {},
                "token": self.token,
            }
            stream.write(json.dumps(request).encode("utf-8") + bytes([10]))
            stream.flush()
            valid = json.loads(stream.readline().decode("utf-8"))
            self.assertTrue(valid["ok"])

    def test_request_line_limit_is_enforced(self):
        with socket.create_connection(("127.0.0.1", self.port), timeout=2) as connection:
            connection.sendall(b"x" * (self.sidecar.MAX_REQUEST_BYTES + 1))
            response = json.loads(connection.makefile("rb").readline().decode("utf-8"))
        self.assertFalse(response["ok"])
        self.assertEqual(response["error"]["code"], "request_too_large")

    def test_authenticated_shutdown_stops_the_server_loop(self):
        response = self.request("shutdown")
        self.assertTrue(response["ok"])
        self.assertTrue(response["result"]["stopping"])
        self.thread.join(timeout=2)
        self.assertFalse(self.thread.is_alive())
