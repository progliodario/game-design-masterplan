"""Deterministic sample district scenario used by integration tests and demos."""
from datetime import datetime, timezone
from .kernel import World, Person, Building, Job

def build_demo_world() -> World:
    world = World(datetime(2026, 5, 4, 7, 0, tzinfo=timezone.utc))
    world.add_person(Person("resident-ada", "Ada", money_cents=125000,
        schedule=[{"time":"08:00","activity":"commute"},{"time":"22:00","activity":"sleep"}],
        skills={"customer_service":35,"work_experience":4}))
    world.add_person(Person("resident-luca", "Luca", money_cents=83000,
        schedule=[{"time":"09:00","activity":"work"},{"time":"23:00","activity":"sleep"}],
        skills={"repair":55}))
    world.add_person(Person("resident-marta", "Marta", money_cents=210000,
        schedule=[{"time":"08:30","activity":"study"},{"time":"21:30","activity":"sleep"}]))
    world.add_building(Building("building-residence-a","Via delle Betulle 12","residential",capacity=2))
    world.add_building(Building("building-residence-b","Piazza del Mercato 4","residential",capacity=2))
    world.add_building(Building("building-market","Market","retail",capacity=12))
    world.add_building(Building("building-workshop","Workshop","workplace",capacity=8))
    world.assign_home("resident-ada","building-residence-a")
    world.assign_home("resident-luca","building-residence-a")
    world.assign_home("resident-marta","building-residence-b")
    world.add_job(Job("job-market-clerk","Market assistant","Market",1250,"customer_service",20))
    world.add_job(Job("job-workshop-technician","Workshop technician","Workshop",1850,"repair",35))
    world.hire("resident-ada","job-market-clerk")
    world.hire("resident-luca","job-workshop-technician")
    world.set_relationship("resident-ada","resident-luca","trust",62)
    world.set_relationship("resident-luca","resident-ada","trust",48)
    return world
