"""Deterministic sample district scenario used by integration tests and demos."""
from datetime import datetime, timezone
from .kernel import World, Person, Building, Job, RouteNode, RouteEdge, WeatherState, Product, Business, Service, StorageContainer, UtilityAccount, Appliance, Vehicle, TransitLine

def build_demo_world() -> World:
    world = World(datetime(2026, 5, 4, 7, 0, tzinfo=timezone.utc))
    world.set_weather(WeatherState("default","clear",18.0,0.0,8.0,15000))
    world.schedule_weather_change("default",datetime(2026,5,4,13,0,tzinfo=timezone.utc),
        WeatherState("default","rain",16.0,4.0,22.0,8000))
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
    world.add_storage_container(StorageContainer("container-marta-pantry","Marta pantry","building-residence-b","resident-marta",50000,access_level="private"))
    world.assign_home("resident-ada","building-residence-a")
    world.assign_home("resident-luca","building-residence-a")
    world.assign_home("resident-marta","building-residence-b")
    world.create_lease("building-residence-b","resident-marta","resident-ada",30000,50000)
    world.create_household("household-ada-luca","Ada and Luca","building-residence-a",["resident-ada","resident-luca"],"resident-ada")
    world.create_household("household-marta","Marta household","building-residence-b",["resident-marta"],"resident-marta")
    world.contribute_to_household("resident-marta","household-marta",50000)
    world.add_business(Business("business-utilities","City Utilities","utilities",cash_cents=100000))
    world.add_utility_account(UtilityAccount("meter-marta-electricity","building-residence-b","electricity","business:business-utilities","household:household-marta",30))
    world.record_utility_usage("meter-marta-electricity",8000)
    world.add_appliance(Appliance("appliance-marta-fridge","Refrigerator","building-residence-b","resident-marta",{"electricity":1200},True))
    world.add_route_node(RouteNode("node-residence-a", "Residence A", "residential", building_id="building-residence-a"))
    world.add_route_node(RouteNode("node-residence-b", "Residence B", "residential", building_id="building-residence-b"))
    world.add_route_node(RouteNode("node-market", "Market", "commercial", building_id="building-market"))
    world.add_route_node(RouteNode("node-workshop", "Workshop", "workplace", building_id="building-workshop"))
    world.add_route_edge(RouteEdge("route-a-market", "node-residence-a", "node-market", 420, 6, ["walk", "bike", "car"], traffic_by_hour_permille={"8":1500,"17":1800}))
    world.add_route_edge(RouteEdge("route-market-workshop", "node-market", "node-workshop", 680, 9, ["walk", "bike"]))
    world.add_route_edge(RouteEdge("route-b-market", "node-residence-b", "node-market", 350, 5, ["walk", "car"], traffic_by_hour_permille={"8":1300,"17":1600}))
    world.people["resident-ada"].location_id = "node-residence-a"
    world.people["resident-luca"].location_id = "node-residence-a"
    world.people["resident-marta"].location_id = "node-residence-b"
    world.add_vehicle(Vehicle("vehicle-ada","Compact Car","car","resident-ada","node-residence-a",50000,30000,75))
    world.add_product(Product("product-groceries","Groceries","food","item",250,{"hunger":20,"thirst":5},500))
    world.add_product(Product("product-water","Bottled water","food","bottle",100,{"thirst":30},500))
    world.add_product(Product("product-apple","Fresh apple","food","piece",180,{"hunger":12},180))
    world.add_product(Product("product-repair-kit","Repair kit","tools","kit",1200,{},1000))
    world.add_business(Business("business-market","Market","retail",cash_cents=500000,
        inventory={"product-groceries":80,"product-water":120,"product-apple":45},prices={"product-groceries":300,"product-water":150,"product-apple":180},daily_operating_cost_cents=2500))
    world.add_business(Business("business-workshop","Workshop","repair",cash_cents=750000,
        inventory={"product-repair-kit":20},prices={"product-repair-kit":1500},daily_operating_cost_cents=4000))
    world.add_business(Business("business-transit","City Transit","transport",cash_cents=100000))
    world.add_transit_line(TransitLine("line-district-bus","District Bus","bus",
        ["node-residence-b","node-market","node-workshop"],[5,7],15,7*60,21*60,
        list(range(7)),150,"business:business-transit"))
    for weekday in range(7):
        world.set_business_hours("business-market",weekday,[("07:00","20:00")])
        world.set_business_hours("business-workshop",weekday,[("08:00","18:00")])
    world.add_service(Service("service-bike-repair","Bicycle repair","repair",60,"repair",35,{"product-repair-kit":1}))
    world.offer_service("business-workshop","service-bike-repair",4500)
    world.add_job(Job("job-market-clerk","Market assistant","Market",1250,"customer_service",20,business_id="business-market"))
    world.add_job(Job("job-workshop-technician","Workshop technician","Workshop",1850,"repair",35,business_id="business-workshop"))
    world.hire("resident-ada","job-market-clerk")
    world.hire("resident-luca","job-workshop-technician")
    world.set_relationship("resident-ada","resident-luca","trust",62)
    world.set_relationship("resident-luca","resident-ada","trust",48)
    return world
