"""Engine-independent reference kernel; not a playable game."""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta, timezone
from typing import Any
import json
import heapq
import math
import re

NEEDS=("hunger","thirst","hygiene","energy","stress","social")
RELATIONSHIP_DIMENSIONS=("trust","respect","familiarity","affection","romance","rivalry")
SOCIAL_ACTIONS={
    "greet":{"threshold":0,"actor":{"familiarity":2},"target":{"familiarity":1,"trust":1},"social":3,"stress":0},
    "small_talk":{"threshold":15,"actor":{"familiarity":4,"trust":1},"target":{"familiarity":3,"trust":1},"social":8,"stress":-2},
    "compliment":{"threshold":0,"actor":{"affection":3,"respect":1},"target":{"affection":1,"respect":1},"social":4,"stress":-1},
    "offer_help":{"threshold":0,"actor":{"trust":4,"respect":2},"target":{"trust":5,"respect":2},"social":5,"stress":-2},
    "argue":{"threshold":0,"actor":{"trust":-5,"affection":-3},"target":{"trust":-7,"affection":-4},"social":0,"stress":8},
    "apologize":{"threshold":20,"actor":{"trust":3,"affection":2},"target":{"trust":2},"social":3,"stress":-3},
    "ask_favor":{"threshold":45,"actor":{"trust":1},"target":{"trust":1},"social":2,"stress":0},
    "invite":{"threshold":25,"actor":{"familiarity":2,"affection":1},"target":{"familiarity":1},"social":4,"stress":-1},
    "decline":{"threshold":0,"actor":{"trust":-1},"target":{"trust":-1},"social":0,"stress":1},
}

@dataclass(frozen=True)
class Event:
    event_id:str
    kind:str
    timestamp:str
    cause:str
    participants:tuple[str,...]
    payload:dict[str,Any]=field(default_factory=dict)

def _detached_json_copy(value,field_name):
    """Return a JSON-detached value or a stable domain validation error."""
    try:
        return json.loads(json.dumps(value,ensure_ascii=False,allow_nan=False))
    except (TypeError,ValueError,OverflowError):
        raise ValueError(f"{field_name} must contain only JSON-compatible values") from None

def _validate_schedule_clock(value,field_name):
    if not isinstance(value,str):
        raise ValueError(f"{field_name} must use HH:MM")
    try:
        parsed=datetime.strptime(value,"%H:%M")
    except ValueError:
        raise ValueError(f"{field_name} must use HH:MM") from None
    if parsed.strftime("%H:%M")!=value:
        raise ValueError(f"{field_name} must use zero-padded HH:MM")

def _validate_person_schedule(schedule):
    if not isinstance(schedule,list):
        raise ValueError("person schedule must be a list")
    supported_modes={"walk","bike","car","transit"}
    for index,item in enumerate(schedule):
        if not isinstance(item,dict):
            raise ValueError(f"schedule entry {index} must be an object")
        if any(not isinstance(key,str) for key in item):
            raise ValueError(f"schedule entry {index} keys must be strings")
        if "time" not in item and "arrival_time" not in item:
            raise ValueError(f"schedule entry {index} requires time or arrival_time")
        if "time" in item:
            _validate_schedule_clock(item["time"],f"schedule entry {index} time")
        if "arrival_time" in item:
            _validate_schedule_clock(item["arrival_time"],f"schedule entry {index} arrival_time")
        arrival=item.get("arrival_time")
        destination=item.get("destination_id")
        if "destination_id" in item and (not isinstance(destination,str) or not destination.strip()):
            raise ValueError(f"schedule entry {index} destination_id must be a non-empty string")
        if arrival is not None and destination is None:
            raise ValueError(f"schedule entry {index} arrival_time requires a destination_id")
        if "travel_mode" in item and (not isinstance(item["travel_mode"],str) or item["travel_mode"] not in supported_modes):
            raise ValueError(f"schedule entry {index} has an unsupported travel_mode")
        if item.get("travel_mode")=="transit" and destination is None:
            raise ValueError(f"schedule entry {index} transit travel requires a destination_id")
        if "activity" in item and (not isinstance(item["activity"],str) or not item["activity"].strip()):
            raise ValueError(f"schedule entry {index} activity must be a non-empty string")
        if "work_task_id" in item:
            if not isinstance(item["work_task_id"],str) or not item["work_task_id"].strip():
                raise ValueError(f"schedule entry {index} work_task_id must be a non-empty string")
            if arrival is None:
                raise ValueError(f"schedule entry {index} work_task_id requires arrival_time")

@dataclass
class Person:
    person_id:str
    name:str
    money_cents:int=0
    energy:int=100
    schedule:list[dict[str,Any]]=field(default_factory=list)
    memories:list[str]=field(default_factory=list)
    needs:dict[str,int]=field(default_factory=lambda:{"hunger":10,"thirst":10,"hygiene":10,"energy":0,"stress":10,"social":20})
    home_id:str|None=None
    job_id:str|None=None
    skills:dict[str,int]=field(default_factory=dict)
    completed_schedule_keys:list[str]=field(default_factory=list)
    permissions:list[str]=field(default_factory=list)
    location_id:str|None=None
    active_journey:dict[str,Any]|None=None
    inventory:dict[str,int]=field(default_factory=dict)
    carry_capacity_grams:int=20000
    household_id:str|None=None
    current_activity:dict[str,Any]|None=None
    birth_date:str="2000-01-01"
    life_stage:str="adult"
    active_vehicle_id:str|None=None
    def __post_init__(self):
        if (not isinstance(self.person_id,str) or not self.person_id.strip()
                or not isinstance(self.money_cents,int) or isinstance(self.money_cents,bool) or self.money_cents<0):
            raise ValueError("invalid person identity or balance")
        _validate_person_schedule(self.schedule)
        date.fromisoformat(self.birth_date)
        if self.life_stage not in ("infant","child","teen","adult","elder"): raise ValueError("invalid life stage")
        if not isinstance(self.needs,dict) or any(not isinstance(key,str) or key not in NEEDS for key in self.needs):
            raise ValueError("person needs must contain only known need names")
        if not isinstance(self.energy,int) or isinstance(self.energy,bool) or not 0<=self.energy<=100:
            raise ValueError("person energy must be an integer in range 0..100")
        if any(not isinstance(value,int) or isinstance(value,bool) or not 0<=value<=100 for value in self.needs.values()):
            raise ValueError("needs must be integer values in range 0..100")
        for key in NEEDS: self.needs.setdefault(key,0)
        if self.needs["energy"]==0 and self.energy!=100: self.needs["energy"]=100-self.energy
        if not isinstance(self.carry_capacity_grams,int) or isinstance(self.carry_capacity_grams,bool) or self.carry_capacity_grams<=0: raise ValueError("person carry capacity must be a positive integer")
        if any(not isinstance(q,int) or isinstance(q,bool) or q<0 for q in self.inventory.values()): raise ValueError("person inventory quantities must be non-negative integers")
        self.energy=100-self.needs["energy"]

@dataclass
class Building:
    building_id:str
    name:str
    building_type:str
    capacity:int=1
    occupants:list[str]=field(default_factory=list)
    condition:int=100
    def __post_init__(self):
        if (not isinstance(self.building_id,str) or not self.building_id.strip()
                or not isinstance(self.name,str) or not self.name.strip()
                or not isinstance(self.building_type,str) or not self.building_type.strip()
                or not isinstance(self.capacity,int) or isinstance(self.capacity,bool) or self.capacity<1
                or not isinstance(self.condition,int) or isinstance(self.condition,bool) or not 0<=self.condition<=100):
            raise ValueError("invalid building")
        if (not isinstance(self.occupants,list)
                or any(not isinstance(pid,str) or not pid.strip() for pid in self.occupants)
                or len(set(self.occupants))!=len(self.occupants)
                or len(self.occupants)>self.capacity):
            raise ValueError("building occupants must be unique person IDs within capacity")

@dataclass
class StorageContainer:
    container_id:str
    name:str
    building_id:str
    owner_id:str
    capacity_grams:int
    inventory:dict[str,int]=field(default_factory=dict)
    access_level:str="private"
    granted_person_ids:list[str]=field(default_factory=list)
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.container_id,self.name,self.building_id,self.owner_id)):
            raise ValueError("storage container identifiers are required")
        if not isinstance(self.capacity_grams,int) or isinstance(self.capacity_grams,bool) or self.capacity_grams<=0:
            raise ValueError("storage capacity must be positive grams")
        if not isinstance(self.access_level,str) or self.access_level not in ("public","private","restricted"):
            raise ValueError("invalid storage access level")
        if not isinstance(self.inventory,dict) or any(not isinstance(pid,str) or not pid.strip() or not isinstance(q,int) or isinstance(q,bool) or q<0 for pid,q in self.inventory.items()):
            raise ValueError("storage inventory must contain non-negative integer quantities keyed by product IDs")
        if (not isinstance(self.granted_person_ids,list)
                or any(not isinstance(pid,str) or not pid.strip() for pid in self.granted_person_ids)
                or len(set(self.granted_person_ids))!=len(self.granted_person_ids)):
            raise ValueError("storage grants must contain unique person IDs")

@dataclass
class Lease:
    lease_id:str
    building_id:str
    tenant_id:str
    landlord_account:str
    monthly_rent_cents:int
    deposit_cents:int
    start_date:str
    last_settled_month:str
    status:str="active"
    arrears_cents:int=0
    unpaid_periods:int=0
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.lease_id,self.building_id,self.tenant_id,self.landlord_account)):
            raise ValueError("lease identifiers are required")
        if (not isinstance(self.monthly_rent_cents,int) or isinstance(self.monthly_rent_cents,bool) or self.monthly_rent_cents<=0
                or any(not isinstance(value,int) or isinstance(value,bool) or value<0 for value in (self.deposit_cents,self.arrears_cents,self.unpaid_periods))):
            raise ValueError("invalid lease financial values")
        if not isinstance(self.status,str) or self.status not in ("active","arrears","defaulted","terminated"):
            raise ValueError("invalid lease status")
        if not isinstance(self.start_date,str):
            raise ValueError("invalid lease start date")
        try:
            parsed_start=date.fromisoformat(self.start_date)
        except ValueError:
            raise ValueError("invalid lease start date") from None
        if parsed_start.isoformat()!=self.start_date:
            raise ValueError("invalid lease start date")
        if not isinstance(self.last_settled_month,str):
            raise ValueError("invalid lease settlement month")
        try:
            parsed_month=datetime.strptime(self.last_settled_month,"%Y-%m")
        except ValueError:
            raise ValueError("invalid lease settlement month") from None
        if parsed_month.strftime("%Y-%m")!=self.last_settled_month:
            raise ValueError("invalid lease settlement month")

@dataclass
class UtilityAccount:
    account_id:str
    building_id:str
    utility_type:str
    provider_account:str
    responsible_account:str
    rate_cents_per_unit:int
    usage_milliunits:int=0
    arrears_cents:int=0
    unpaid_periods:int=0
    status:str="active"
    last_billed_month:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.account_id,self.building_id,self.utility_type,self.provider_account,self.responsible_account)):
            raise ValueError("utility account identifiers are required")
        if not isinstance(self.rate_cents_per_unit,int) or isinstance(self.rate_cents_per_unit,bool) or self.rate_cents_per_unit<=0:
            raise ValueError("utility rate must be positive integer cents per unit")
        if any(not isinstance(x,int) or isinstance(x,bool) or x<0 for x in (self.usage_milliunits,self.arrears_cents,self.unpaid_periods)):
            raise ValueError("utility usage, arrears and missed periods must be non-negative integers")
        if not isinstance(self.status,str) or self.status not in ("active","arrears","disconnected"):
            raise ValueError("invalid utility account status")
        if self.last_billed_month is not None:
            if not isinstance(self.last_billed_month,str): raise ValueError("invalid utility billing month")
            try: month=datetime.strptime(self.last_billed_month,"%Y-%m")
            except ValueError: raise ValueError("invalid utility billing month") from None
            if month.strftime("%Y-%m")!=self.last_billed_month: raise ValueError("invalid utility billing month")

@dataclass
class Appliance:
    appliance_id:str
    name:str
    building_id:str
    owner_id:str
    utility_usage_milliunits_per_hour:dict[str,int]
    is_on:bool=False
    usage_remainders:dict[str,int]=field(default_factory=dict)
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.appliance_id,self.name,self.building_id,self.owner_id)):
            raise ValueError("appliance identifiers are required")
        if not isinstance(self.is_on,bool): raise ValueError("appliance state must be boolean")
        if (not isinstance(self.utility_usage_milliunits_per_hour,dict) or not self.utility_usage_milliunits_per_hour
                or any(not isinstance(utility,str) or not utility.strip() or not isinstance(rate,int) or isinstance(rate,bool) or rate<=0 for utility,rate in self.utility_usage_milliunits_per_hour.items())):
            raise ValueError("appliance utility consumption rates must be positive integers")
        if (not isinstance(self.usage_remainders,dict)
                or any(not isinstance(utility,str) or utility not in self.utility_usage_milliunits_per_hour or not isinstance(value,int) or isinstance(value,bool) or not 0<=value<60 for utility,value in self.usage_remainders.items())):
            raise ValueError("invalid appliance consumption remainder")

@dataclass
class Household:
    household_id:str
    name:str
    building_id:str
    organizer_id:str
    member_ids:list[str]
    shared_money_cents:int=0
    created_at:str=""
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.household_id,self.name,self.building_id,self.organizer_id)):
            raise ValueError("household identifiers are required")
        if (not isinstance(self.member_ids,list) or not self.member_ids
                or any(not isinstance(pid,str) or not pid.strip() for pid in self.member_ids)
                or len(set(self.member_ids))!=len(self.member_ids) or self.organizer_id not in self.member_ids):
            raise ValueError("household requires unique members and an organizer who is a member")
        if not isinstance(self.shared_money_cents,int) or isinstance(self.shared_money_cents,bool) or self.shared_money_cents<0:
            raise ValueError("household shared funds must be non-negative integer cents")
        if not isinstance(self.created_at,str):
            raise ValueError("household creation timestamp must be a string")
        if self.created_at:
            try: created=datetime.fromisoformat(self.created_at)
            except ValueError: raise ValueError("invalid household creation timestamp") from None
            if created.tzinfo is None: raise ValueError("household creation timestamp must be timezone-aware")

@dataclass
class FamilyLink:
    link_id:str
    source_person_id:str
    target_person_id:str
    relation_type:str
    created_at:str
    active:bool=True
    def __post_init__(self):
        allowed={"parent","guardian","adoptive_parent","step_parent","sibling","partner","spouse","chosen_family","caregiver","dependent","extended_relative"}
        if any(not isinstance(value,str) or not value.strip() for value in (self.link_id,self.source_person_id,self.target_person_id)):
            raise ValueError("invalid family link")
        if self.source_person_id==self.target_person_id or not isinstance(self.relation_type,str) or self.relation_type not in allowed:
            raise ValueError("invalid family link")
        if not isinstance(self.created_at,str): raise ValueError("family link timestamp must be timezone-aware")
        try: created=datetime.fromisoformat(self.created_at)
        except ValueError: raise ValueError("family link timestamp must be timezone-aware") from None
        if created.tzinfo is None: raise ValueError("family link timestamp must be timezone-aware")
        if not isinstance(self.active,bool): raise ValueError("family link active flag must be boolean")

@dataclass
class ConsentRequest:
    request_id:str
    requester_id:str
    recipient_id:str
    interaction_type:str
    channel:str
    created_at:str
    expires_at:str
    status:str="pending"
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.request_id,self.requester_id,self.recipient_id)):
            raise ValueError("invalid consent request participants")
        if self.requester_id==self.recipient_id:
            raise ValueError("invalid consent request participants")
        if not isinstance(self.interaction_type,str) or self.interaction_type not in ("affection","kiss","intimate_contact"):
            raise ValueError("unsupported consent interaction or channel")
        if not isinstance(self.channel,str) or self.channel not in ("in_person","phone","online"):
            raise ValueError("unsupported consent interaction or channel")
        if not isinstance(self.created_at,str) or not isinstance(self.expires_at,str):
            raise ValueError("consent request timestamps must be ordered and timezone-aware")
        try: created=datetime.fromisoformat(self.created_at); expires=datetime.fromisoformat(self.expires_at)
        except ValueError: raise ValueError("consent request timestamps must be ordered and timezone-aware") from None
        if created.tzinfo is None or expires.tzinfo is None or expires<=created:
            raise ValueError("consent request timestamps must be ordered and timezone-aware")
        if not isinstance(self.status,str) or self.status not in ("pending","accepted","declined","withdrawn","completed","expired"):
            raise ValueError("invalid consent request status")

@dataclass
class Job:
    job_id:str
    title:str
    employer:str
    wage_cents_per_hour:int
    required_skill:str|None=None
    minimum_skill:int=0
    active_workers:list[str]=field(default_factory=list)
    business_id:str|None=None
    def __post_init__(self):
        if (not isinstance(self.job_id,str) or not self.job_id.strip()
                or not isinstance(self.title,str) or not self.title.strip()
                or not isinstance(self.employer,str) or not self.employer.strip()
                or not isinstance(self.wage_cents_per_hour,int) or isinstance(self.wage_cents_per_hour,bool) or self.wage_cents_per_hour<0
                or not isinstance(self.minimum_skill,int) or isinstance(self.minimum_skill,bool) or not 0<=self.minimum_skill<=100):
            raise ValueError("invalid job")
        if self.required_skill is not None and (not isinstance(self.required_skill,str) or not self.required_skill.strip()):
            raise ValueError("invalid required skill")
        if self.business_id is not None and (not isinstance(self.business_id,str) or not self.business_id.strip()):
            raise ValueError("invalid business ID")
        if (not isinstance(self.active_workers,list)
                or any(not isinstance(pid,str) or not pid.strip() for pid in self.active_workers)
                or len(set(self.active_workers))!=len(self.active_workers)):
            raise ValueError("active job workers must be unique person IDs")
        if (not isinstance(self.active_workers,list)
                or any(not isinstance(pid,str) or not pid.strip() for pid in self.active_workers)
                or len(set(self.active_workers))!=len(self.active_workers)):
            raise ValueError("active job workers must be unique person IDs")

@dataclass
class Product:
    product_id:str
    name:str
    category:str
    unit:str="unit"
    base_price_cents:int=0
    need_relief:dict[str,int]=field(default_factory=dict)
    weight_grams:int=0
    def __post_init__(self):
        if (not isinstance(self.product_id,str) or not self.product_id.strip()
                or not isinstance(self.name,str) or not self.name.strip()
                or not isinstance(self.category,str) or not self.category.strip()
                or not isinstance(self.unit,str) or not self.unit.strip()
                or not isinstance(self.base_price_cents,int) or isinstance(self.base_price_cents,bool) or self.base_price_cents<0):
            raise ValueError("invalid product definition")
        if not isinstance(self.need_relief,dict):
            raise ValueError("product need relief must be a mapping")
        if not isinstance(self.weight_grams,int) or isinstance(self.weight_grams,bool) or self.weight_grams<0: raise ValueError("product weight must be non-negative grams")
        if any(need not in NEEDS or not isinstance(amount,int) or isinstance(amount,bool) or not 0<=amount<=100 for need,amount in self.need_relief.items()):
            raise ValueError("product need relief must use known needs and values in range 0..100")

@dataclass
class Business:
    business_id:str
    name:str
    sector:str
    owner_id:str|None=None
    cash_cents:int=0
    inventory:dict[str,int]=field(default_factory=dict)
    prices:dict[str,int]=field(default_factory=dict)
    daily_operating_cost_cents:int=0
    reputation:int=50
    status:str="active"
    last_settlement_date:str|None=None
    opening_hours:dict[str,list[list[str]]]=field(default_factory=dict)
    service_prices:dict[str,int]=field(default_factory=dict)
    service_capacity:int=1
    service_queue_capacity:int=20
    reorder_policies:dict[str,dict[str,Any]]=field(default_factory=dict)
    def __post_init__(self):
        if (not isinstance(self.business_id,str) or not self.business_id.strip()
                or not isinstance(self.name,str) or not self.name.strip()
                or not isinstance(self.sector,str) or not self.sector.strip()
                or not isinstance(self.cash_cents,int) or isinstance(self.cash_cents,bool) or self.cash_cents<0):
            raise ValueError("invalid business identity or capital")
        if self.owner_id is not None and (not isinstance(self.owner_id,str) or not self.owner_id.strip()):
            raise ValueError("invalid business owner")
        if (not isinstance(self.service_capacity,int) or isinstance(self.service_capacity,bool) or self.service_capacity<1
                or not isinstance(self.service_queue_capacity,int) or isinstance(self.service_queue_capacity,bool) or self.service_queue_capacity<1):
            raise ValueError("business service capacities must be positive integers")
        if (not isinstance(self.daily_operating_cost_cents,int) or isinstance(self.daily_operating_cost_cents,bool) or self.daily_operating_cost_cents<0
                or not isinstance(self.reputation,int) or isinstance(self.reputation,bool) or not 0<=self.reputation<=100):
            raise ValueError("invalid business operating cost or reputation")
        if not isinstance(self.status,str) or self.status not in ("active","suspended","insolvent","closed"):
            raise ValueError("invalid business status")
        for field_name,mapping in (("inventory",self.inventory),("prices",self.prices),("service prices",self.service_prices),
                                   ("opening hours",self.opening_hours),("reorder policies",self.reorder_policies)):
            if not isinstance(mapping,dict): raise ValueError(f"business {field_name} must be a mapping")
        if any(not isinstance(pid,str) or not pid.strip() or not isinstance(q,int) or isinstance(q,bool) or q<0 for pid,q in self.inventory.items()):
            raise ValueError("inventory quantities must be non-negative integers keyed by product IDs")
        if any(not isinstance(pid,str) or not pid.strip() or not isinstance(v,int) or isinstance(v,bool) or v<=0 for pid,v in self.prices.items()):
            raise ValueError("business prices must be positive integer cents keyed by product IDs")
        if any(not isinstance(sid,str) or not sid.strip() or not isinstance(v,int) or isinstance(v,bool) or v<=0 for sid,v in self.service_prices.items()):
            raise ValueError("service prices must be positive integer cents keyed by service IDs")
        if self.last_settlement_date is not None:
            if not isinstance(self.last_settlement_date,str): raise ValueError("business settlement date must be an ISO date")
            try: settled=date.fromisoformat(self.last_settlement_date)
            except ValueError: raise ValueError("business settlement date must be an ISO date") from None
            if settled.isoformat()!=self.last_settlement_date: raise ValueError("business settlement date must be an ISO date")
        for weekday,intervals in self.opening_hours.items():
            if not isinstance(weekday,(str,int)) or isinstance(weekday,bool) or str(weekday) not in ("0","1","2","3","4","5","6") or not isinstance(intervals,list):
                raise ValueError("invalid business opening-hours weekday")
            for interval in intervals:
                if not isinstance(interval,list) or len(interval)!=2: raise ValueError("invalid business opening interval")
                for clock_value in interval:
                    if not isinstance(clock_value,str): raise ValueError("business opening hours must use HH:MM")
                    try: parsed=datetime.strptime(clock_value,"%H:%M")
                    except ValueError: raise ValueError("business opening hours must use HH:MM") from None
                    if parsed.strftime("%H:%M")!=clock_value: raise ValueError("business opening hours must use zero-padded HH:MM")
                if interval[0]==interval[1]: raise ValueError("business opening interval cannot have zero duration")
        for product_id,policy in self.reorder_policies.items():
            if not isinstance(product_id,str) or not product_id.strip() or not isinstance(policy,dict):
                raise ValueError("business reorder policies must be mappings keyed by product IDs")
            values=(policy.get("reorder_point"),policy.get("target_stock"),policy.get("unit_cost_cents"),policy.get("delivery_minutes"))
            if any(not isinstance(value,int) or isinstance(value,bool) for value in values):
                raise ValueError("business reorder policy values must be integers")
            reorder_point,target_stock,unit_cost,delivery=values
            supplier=policy.get("supplier_account")
            if reorder_point<0 or target_stock<=reorder_point or unit_cost<=0 or delivery<=0 or not isinstance(supplier,str) or not supplier.strip():
                raise ValueError("invalid business reorder policy")

@dataclass
class Service:
    service_id:str
    name:str
    category:str
    duration_minutes:int
    required_skill:str|None=None
    minimum_skill:int=0
    materials:dict[str,int]=field(default_factory=dict)
    def __post_init__(self):
        if (not isinstance(self.service_id,str) or not self.service_id.strip()
                or not isinstance(self.name,str) or not self.name.strip()
                or not isinstance(self.category,str) or not self.category.strip()
                or not isinstance(self.duration_minutes,int) or isinstance(self.duration_minutes,bool) or self.duration_minutes<=0):
            raise ValueError("invalid service definition")
        if self.required_skill is not None and (not isinstance(self.required_skill,str) or not self.required_skill.strip()):
            raise ValueError("invalid service required skill")
        if not isinstance(self.minimum_skill,int) or isinstance(self.minimum_skill,bool) or not 0<=self.minimum_skill<=100:
            raise ValueError("invalid service skill threshold")
        if not isinstance(self.materials,dict):
            raise ValueError("service materials must be a mapping")
        if any(not isinstance(material,str) or not material.strip() or not isinstance(q,int) or isinstance(q,bool) or q<=0 for material,q in self.materials.items()):
            raise ValueError("service material quantities must be positive integers with non-empty product IDs")

@dataclass
class ServiceOrder:
    order_id:str
    service_id:str
    business_id:str
    customer_id:str
    price_cents:int
    status:str="queued"
    created_at:str=""
    assigned_worker_id:str|None=None
    elapsed_minutes:int=0
    payment_transaction_id:str|None=None
    refund_transaction_id:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.order_id,self.service_id,self.business_id,self.customer_id)):
            raise ValueError("service order identifiers are required")
        if (not isinstance(self.price_cents,int) or isinstance(self.price_cents,bool) or self.price_cents<=0
                or not isinstance(self.elapsed_minutes,int) or isinstance(self.elapsed_minutes,bool) or self.elapsed_minutes<0):
            raise ValueError("invalid service order amount or progress")
        if not isinstance(self.status,str) or self.status not in ("queued","in_progress","completed","cancelled"):
            raise ValueError("invalid service order status")
        for field_name,value in (("assigned worker",self.assigned_worker_id),("payment transaction",self.payment_transaction_id),("refund transaction",self.refund_transaction_id)):
            if value is not None and (not isinstance(value,str) or not value.strip()):
                raise ValueError(f"invalid service order {field_name} ID")
        if not isinstance(self.created_at,str):
            raise ValueError("service order creation timestamp must be a string")
        if self.created_at:
            try: created=datetime.fromisoformat(self.created_at)
            except ValueError: raise ValueError("service order creation timestamp must be timezone-aware") from None
            if created.tzinfo is None: raise ValueError("service order creation timestamp must be timezone-aware")
        if self.status=="in_progress" and self.assigned_worker_id is None:
            raise ValueError("active service order requires an assigned worker")
        if self.status=="completed" and self.assigned_worker_id is None:
            raise ValueError("completed service order requires an assigned worker")
        if self.status=="cancelled" and self.refund_transaction_id is None:
            raise ValueError("cancelled service order requires a refund transaction")

@dataclass
class Interactable:
    target_id:str
    name:str
    target_type:str
    access_level:str="public"
    owner_id:str|None=None
    state:dict[str,Any]=field(default_factory=dict)
    security_level:int=0
    location_id:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.target_id,self.name,self.target_type)):
            raise ValueError("interactable identifiers are required")
        if not isinstance(self.access_level,str) or self.access_level not in ("public","private","restricted"):
            raise ValueError("invalid interactable access level")
        for field_name,value in (("owner",self.owner_id),("location",self.location_id)):
            if value is not None and (not isinstance(value,str) or not value.strip()):
                raise ValueError(f"interactable {field_name} ID is invalid")
        if not isinstance(self.state,dict) or any(not isinstance(key,str) or not key for key in self.state):
            raise ValueError("interactable state must be a string-keyed dictionary")
        if not isinstance(self.security_level,int) or isinstance(self.security_level,bool) or not 0<=self.security_level<=100:
            raise ValueError("security level must be an integer from 0 to 100")

@dataclass
class LegalIncident:
    incident_id:str
    person_id:str
    target_id:str
    incident_type:str
    severity:int
    fine_cents:int
    witness_ids:list[str]
    timestamp:str
    status:str="open"
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.incident_id,self.person_id,self.target_id)):
            raise ValueError("legal incident identifiers are required")
        if not isinstance(self.incident_type,str) or self.incident_type not in ("trespass","unauthorized_entry"):
            raise ValueError("invalid legal incident type or severity")
        if not isinstance(self.severity,int) or isinstance(self.severity,bool) or self.severity not in (1,2):
            raise ValueError("invalid legal incident type or severity")
        if not isinstance(self.fine_cents,int) or isinstance(self.fine_cents,bool) or self.fine_cents<=0:
            raise ValueError("legal fine must be positive integer cents")
        if (not isinstance(self.witness_ids,list)
                or any(not isinstance(value,str) or not value.strip() for value in self.witness_ids)
                or len(set(self.witness_ids))!=len(self.witness_ids)):
            raise ValueError("legal incident witnesses must be unique non-empty person IDs")
        if not isinstance(self.timestamp,str):
            raise ValueError("legal incident timestamp must be timezone-aware")
        try:
            instant=datetime.fromisoformat(self.timestamp)
        except ValueError:
            raise ValueError("legal incident timestamp must be timezone-aware") from None
        if instant.tzinfo is None:
            raise ValueError("legal incident timestamp must be timezone-aware")
        if not isinstance(self.status,str) or self.status not in ("open","paid","dismissed"):
            raise ValueError("invalid legal incident status")

@dataclass
class Vehicle:
    vehicle_id:str
    name:str
    vehicle_type:str
    owner_account:str
    location_id:str
    fuel_capacity_ml:int
    fuel_ml:int
    fuel_consumption_ml_per_km:int
    condition:int=100
    passenger_capacity:int=4
    permitted_driver_ids:list[str]=field(default_factory=list)
    fuel_type:str="petrol"
    odometer_m:int=0
    wear_remainder_m:int=0
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.vehicle_id,self.name,self.owner_account,self.location_id)):
            raise ValueError("vehicle identifiers are required")
        if not isinstance(self.vehicle_type,str) or self.vehicle_type not in ("car","motorcycle","van","truck"):
            raise ValueError("unsupported motor vehicle type")
        if not isinstance(self.fuel_type,str) or self.fuel_type not in ("petrol","diesel"):
            raise ValueError("unsupported fuel type")
        if (not isinstance(self.permitted_driver_ids,list)
                or any(not isinstance(pid,str) or not pid.strip() for pid in self.permitted_driver_ids)
                or len(set(self.permitted_driver_ids))!=len(self.permitted_driver_ids)):
            raise ValueError("permitted vehicle drivers must be unique person IDs")
        if not isinstance(self.fuel_capacity_ml,int) or isinstance(self.fuel_capacity_ml,bool) or self.fuel_capacity_ml<=0:
            raise ValueError("vehicle fuel capacity must be positive")
        if not isinstance(self.fuel_ml,int) or isinstance(self.fuel_ml,bool) or not 0<=self.fuel_ml<=self.fuel_capacity_ml:
            raise ValueError("vehicle fuel must be within tank capacity")
        if not isinstance(self.fuel_consumption_ml_per_km,int) or isinstance(self.fuel_consumption_ml_per_km,bool) or self.fuel_consumption_ml_per_km<=0:
            raise ValueError("vehicle fuel consumption must be positive")
        if not isinstance(self.condition,int) or isinstance(self.condition,bool) or not 0<=self.condition<=100:
            raise ValueError("vehicle condition must be from 0 to 100")
        if not isinstance(self.passenger_capacity,int) or isinstance(self.passenger_capacity,bool) or self.passenger_capacity<1:
            raise ValueError("vehicle passenger capacity must be positive")
        if not isinstance(self.odometer_m,int) or isinstance(self.odometer_m,bool) or self.odometer_m<0:
            raise ValueError("vehicle odometer must be non-negative")
        if not isinstance(self.wear_remainder_m,int) or isinstance(self.wear_remainder_m,bool) or not 0<=self.wear_remainder_m<100000:
            raise ValueError("vehicle wear remainder is invalid")

@dataclass
class TransitLine:
    line_id:str
    name:str
    mode:str
    stop_ids:list[str]
    segment_minutes:list[int]
    headway_minutes:int
    first_departure_minute:int
    last_departure_minute:int
    service_weekdays:list[int]
    fare_cents:int
    operator_account:str
    bidirectional:bool=True
    closed:bool=False
    closure_reason:str|None=None
    closed_until:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.line_id,self.name,self.operator_account)):
            raise ValueError("transit line identifiers are required")
        if not isinstance(self.mode,str) or self.mode not in ("bus","tram","metro","train","ferry"):
            raise ValueError("unsupported public transport mode")
        if (not isinstance(self.stop_ids,list) or len(self.stop_ids)<2
                or any(not isinstance(stop,str) or not stop.strip() for stop in self.stop_ids)
                or len(set(self.stop_ids))!=len(self.stop_ids)):
            raise ValueError("transit line requires unique stops")
        if (not isinstance(self.segment_minutes,list) or len(self.segment_minutes)!=len(self.stop_ids)-1
                or any(not isinstance(x,int) or isinstance(x,bool) or x<=0 for x in self.segment_minutes)):
            raise ValueError("transit segment times must be positive integers")
        if not isinstance(self.headway_minutes,int) or isinstance(self.headway_minutes,bool) or self.headway_minutes<=0:
            raise ValueError("transit headway must be positive minutes")
        if not isinstance(self.first_departure_minute,int) or isinstance(self.first_departure_minute,bool) or not 0<=self.first_departure_minute<1440:
            raise ValueError("first departure must be a minute of day")
        if not isinstance(self.last_departure_minute,int) or isinstance(self.last_departure_minute,bool) or not self.first_departure_minute<=self.last_departure_minute<1440:
            raise ValueError("last departure must follow first departure within the day")
        if (not isinstance(self.service_weekdays,list) or not self.service_weekdays
                or any(not isinstance(x,int) or isinstance(x,bool) or not 0<=x<=6 for x in self.service_weekdays)
                or len(set(self.service_weekdays))!=len(self.service_weekdays)):
            raise ValueError("service weekdays must be unique values from 0 to 6")
        if not isinstance(self.fare_cents,int) or isinstance(self.fare_cents,bool) or self.fare_cents<0:
            raise ValueError("transit fare cannot be negative")
        if not isinstance(self.bidirectional,bool) or not isinstance(self.closed,bool):
            raise ValueError("transit line flags must be boolean")
        if self.closure_reason is not None and (not isinstance(self.closure_reason,str) or not self.closure_reason.strip()):
            raise ValueError("transit line closure reason is invalid")
        if self.closed_until is not None:
            if not isinstance(self.closed_until,str): raise ValueError("transit line reopening time must be timezone-aware")
            try: reopening=datetime.fromisoformat(self.closed_until)
            except ValueError: raise ValueError("transit line reopening time must be timezone-aware") from None
            if reopening.tzinfo is None: raise ValueError("transit line reopening time must be timezone-aware")
        if self.closed and not self.closure_reason:
            raise ValueError("closed transit line requires a closure reason")
        if not self.closed and (self.closure_reason is not None or self.closed_until is not None):
            raise ValueError("open transit line cannot retain closure metadata")


@dataclass
class TransitPass:
    pass_id:str
    owner_id:str
    modes:list[str]
    valid_from:str
    expires_at:str
    price_cents:int
    seller_account:str
    def __post_init__(self):
        supported={"bus","tram","metro","train","ferry"}
        if any(not isinstance(value,str) or not value.strip() for value in (self.pass_id,self.owner_id,self.seller_account)):
            raise ValueError("transit pass identifiers are required")
        if (not isinstance(self.modes,list) or not self.modes
                or any(not isinstance(mode,str) or mode not in supported for mode in self.modes)
                or len(set(self.modes))!=len(self.modes)):
            raise ValueError("transit pass requires unique supported modes")
        if not isinstance(self.price_cents,int) or isinstance(self.price_cents,bool) or self.price_cents<=0:
            raise ValueError("transit pass price must be positive cents")
        if not isinstance(self.valid_from,str) or not isinstance(self.expires_at,str):
            raise ValueError("transit pass validity must be a positive timezone-aware interval")
        try: starts=datetime.fromisoformat(self.valid_from); expires=datetime.fromisoformat(self.expires_at)
        except ValueError: raise ValueError("transit pass validity must be a positive timezone-aware interval") from None
        if starts.tzinfo is None or expires.tzinfo is None or expires<=starts:
            raise ValueError("transit pass validity must be a positive timezone-aware interval")

@dataclass
class RouteNode:
    node_id:str
    name:str
    node_type:str="waypoint"
    region_id:str="default"
    building_id:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.node_id,self.name,self.node_type,self.region_id)):
            raise ValueError("route node identifiers and labels are required")
        if self.building_id is not None and (not isinstance(self.building_id,str) or not self.building_id.strip()):
            raise ValueError("route node building ID is invalid")

@dataclass
class RouteEdge:
    edge_id:str
    start_id:str
    end_id:str
    distance_m:int
    travel_minutes:int
    modes:list[str]=field(default_factory=lambda:["walk"])
    bidirectional:bool=True
    closed:bool=False
    closure_reason:str|None=None
    closed_until:str|None=None
    traffic_by_hour_permille:dict[str,int]=field(default_factory=dict)
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.edge_id,self.start_id,self.end_id)):
            raise ValueError("invalid route edge identifiers")
        if (not isinstance(self.distance_m,int) or isinstance(self.distance_m,bool) or self.distance_m<0
                or not isinstance(self.travel_minutes,int) or isinstance(self.travel_minutes,bool) or self.travel_minutes<0):
            raise ValueError("route distance and travel time must be non-negative integers")
        if (not isinstance(self.modes,list) or not self.modes
                or any(not isinstance(mode,str) or not mode.strip() for mode in self.modes)
                or len(set(self.modes))!=len(self.modes)):
            raise ValueError("route edge requires unique non-empty transport modes")
        if not isinstance(self.bidirectional,bool) or not isinstance(self.closed,bool):
            raise ValueError("route direction and closure flags must be boolean")
        if self.closure_reason is not None and (not isinstance(self.closure_reason,str) or not self.closure_reason.strip()):
            raise ValueError("route closure reason is invalid")
        if self.closed_until is not None:
            if not isinstance(self.closed_until,str): raise ValueError("route reopening time must be timezone-aware")
            try: instant=datetime.fromisoformat(self.closed_until)
            except ValueError: raise ValueError("route reopening time must be timezone-aware") from None
            if instant.tzinfo is None: raise ValueError("route reopening time must be timezone-aware")
        if not isinstance(self.traffic_by_hour_permille,dict):
            raise ValueError("traffic profile must be a mapping")
        for hour,factor in self.traffic_by_hour_permille.items():
            if not isinstance(hour,str) or not hour.isdigit() or not 0<=int(hour)<=23:
                raise ValueError("traffic profile hours must be strings from 0 to 23")
            if not isinstance(factor,int) or isinstance(factor,bool) or not 100<=factor<=5000:
                raise ValueError("traffic factors must be integer permille values from 100 to 5000")

@dataclass
class WeatherState:
    region_id:str
    condition:str="clear"
    temperature_c:float=18.0
    precipitation_mm_per_hour:float=0.0
    wind_kph:float=5.0
    visibility_m:int=10000
    updated_at:str=""
    def __post_init__(self):
        if not isinstance(self.region_id,str) or not self.region_id.strip() or not isinstance(self.condition,str) or self.condition not in ("clear","cloudy","rain","snow","storm","fog"):
            raise ValueError("invalid weather region or condition")
        for field_name,value,lower,upper in (("temperature",self.temperature_c,-80,60),("precipitation",self.precipitation_mm_per_hour,0,200),("wind",self.wind_kph,0,300)):
            if not isinstance(value,(int,float)) or isinstance(value,bool) or not lower<=value<=upper:
                raise ValueError(f"weather {field_name} outside supported range")
        if not isinstance(self.visibility_m,int) or isinstance(self.visibility_m,bool) or not 0<=self.visibility_m<=100000:
            raise ValueError("weather visibility outside supported range")
        if not isinstance(self.updated_at,str): raise ValueError("weather update timestamp must be a string")
        if self.updated_at:
            try: updated=datetime.fromisoformat(self.updated_at)
            except ValueError: raise ValueError("weather update timestamp is invalid") from None
            if updated.tzinfo is None: raise ValueError("weather update timestamp must be timezone-aware")

@dataclass
class WeatherForecast:
    region_id:str
    effective_at:str
    state:WeatherState
    def __post_init__(self):
        if not isinstance(self.region_id,str) or not self.region_id.strip() or not isinstance(self.state,WeatherState):
            raise ValueError("invalid weather forecast region or state")
        self.state.__post_init__()
        if not isinstance(self.effective_at,str):
            raise ValueError("invalid weather forecast timestamp")
        try: instant=datetime.fromisoformat(self.effective_at)
        except ValueError: raise ValueError("invalid weather forecast timestamp") from None
        if instant.tzinfo is None or self.state.region_id!=self.region_id:
            raise ValueError("invalid weather forecast region or timestamp")

@dataclass
class WorkTask:
    task_id:str
    person_id:str
    job_id:str
    planned_minutes:int
    wage_cents_per_hour:int
    status:str="offered"
    elapsed_minutes:int=0
    created_at:str=""
    updated_at:str=""
    payment_transaction_id:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.task_id,self.person_id,self.job_id)):
            raise ValueError("work task identifiers are required")
        if (not isinstance(self.planned_minutes,int) or isinstance(self.planned_minutes,bool) or self.planned_minutes<=0
                or not isinstance(self.wage_cents_per_hour,int) or isinstance(self.wage_cents_per_hour,bool) or self.wage_cents_per_hour<=0
                or not isinstance(self.elapsed_minutes,int) or isinstance(self.elapsed_minutes,bool)
                or not 0<=self.elapsed_minutes<=self.planned_minutes):
            raise ValueError("invalid work task duration, wage or progress")
        if not isinstance(self.status,str) or self.status not in ("offered","accepted","preparing","in_progress","paused","submitted","completed","failed","cancelled"):
            raise ValueError("invalid work task status")
        for field_name,value in (("created",self.created_at),("updated",self.updated_at)):
            if not isinstance(value,str):
                raise ValueError(f"work task {field_name} timestamp must be a string")
            if value:
                try:
                    instant=datetime.fromisoformat(value)
                except ValueError:
                    raise ValueError(f"work task {field_name} timestamp is invalid") from None
                if instant.tzinfo is None:
                    raise ValueError(f"work task {field_name} timestamp must be timezone-aware")
        if self.payment_transaction_id is not None and (not isinstance(self.payment_transaction_id,str) or not self.payment_transaction_id.strip()):
            raise ValueError("invalid work task payment transaction ID")

@dataclass
class RestockOrder:
    order_id:str
    business_id:str
    product_id:str
    quantity:int
    unit_cost_cents:int
    supplier_account:str
    ordered_at:str
    delivery_at:str
    status:str="in_transit"
    payment_transaction_id:str|None=None
    def __post_init__(self):
        if any(not isinstance(value,str) or not value.strip() for value in (self.order_id,self.business_id,self.product_id,self.supplier_account)):
            raise ValueError("restock order identifiers are required")
        if (not isinstance(self.quantity,int) or isinstance(self.quantity,bool) or self.quantity<=0
                or not isinstance(self.unit_cost_cents,int) or isinstance(self.unit_cost_cents,bool) or self.unit_cost_cents<=0):
            raise ValueError("invalid restock order quantity or cost")
        if not isinstance(self.status,str) or self.status not in ("in_transit","delivered","cancelled"):
            raise ValueError("invalid restock order status")
        if self.payment_transaction_id is not None and (not isinstance(self.payment_transaction_id,str) or not self.payment_transaction_id.strip()):
            raise ValueError("invalid restock payment transaction ID")
        if not isinstance(self.ordered_at,str) or not isinstance(self.delivery_at,str):
            raise ValueError("restock order timestamps must be strings")
        try:
            ordered=datetime.fromisoformat(self.ordered_at); delivery=datetime.fromisoformat(self.delivery_at)
        except ValueError:
            raise ValueError("restock order requires valid timezone-aware timestamps") from None
        if ordered.tzinfo is None or delivery.tzinfo is None or delivery<=ordered:
            raise ValueError("restock order requires a future timezone-aware delivery")

@dataclass(frozen=True)
class Transaction:
    transaction_id:str
    payer_id:str
    payee_id:str
    amount_cents:int
    reason:str
    timestamp:str

class World:
    SCHEMA_VERSION=28
    def __init__(self,start:datetime|None=None):
        self.clock=start or datetime(2026,1,1,tzinfo=timezone.utc)
        if self.clock.tzinfo is None: raise ValueError("world clock must be timezone-aware")
        self.people:dict[str,Person]={}; self.buildings:dict[str,Building]={}; self.containers:dict[str,StorageContainer]={}; self.leases:dict[str,Lease]={}; self.households:dict[str,Household]={}; self.family_links:dict[str,FamilyLink]={}; self.consent_requests:dict[str,ConsentRequest]={}; self.legal_incidents:dict[str,LegalIncident]={}; self.vehicles:dict[str,Vehicle]={}; self.utility_accounts:dict[str,UtilityAccount]={}; self.appliances:dict[str,Appliance]={}; self.jobs:dict[str,Job]={}; self.products:dict[str,Product]={}; self.businesses:dict[str,Business]={}; self.services:dict[str,Service]={}; self.service_orders:dict[str,ServiceOrder]={}; self.restock_orders:dict[str,RestockOrder]={}; self.treasury_cents=0; self.interactables:dict[str,Interactable]={}; self.route_nodes:dict[str,RouteNode]={}; self.route_edges:dict[str,RouteEdge]={}; self.transit_lines:dict[str,TransitLine]={}; self.transit_passes:dict[str,TransitPass]={}; self.weather:dict[str,WeatherState]={}; self.weather_forecasts:list[WeatherForecast]=[]
        self.events:list[Event]=[]; self.transactions:list[Transaction]=[]; self.work_tasks:dict[str,WorkTask]={}
        self.relationships:dict[tuple[str,str,str],int]={}
        self._event_counter=0; self._transaction_counter=0; self._work_task_counter=0; self._service_order_counter=0; self._restock_order_counter=0; self._lease_counter=0; self._family_link_counter=0; self._consent_counter=0; self._legal_incident_counter=0
    def _person(self,pid):
        if pid not in self.people: raise ValueError(f"unknown person: {pid}")
        return self.people[pid]
    def emit(self,kind,cause,participants=(),payload=None):
        missing=[pid for pid in participants if pid not in self.people]
        if missing: raise ValueError(f"unknown participants: {missing}")
        self._event_counter+=1
        e=Event(f"evt-{self._event_counter:06d}",kind,self.clock.isoformat(),cause,tuple(participants),payload or {})
        self.events.append(e)
        for pid in participants: self.people[pid].memories.append(e.event_id)
        return e
    def share_memory(self,sender_id,recipient_id,source_event_id,channel="in_person",retelling=None):
        """Communicate source evidence and optionally attach the sender's account."""
        sender=self._person(sender_id); recipient=self._person(recipient_id)
        if sender_id==recipient_id: raise ValueError("memory sharing requires two different people")
        if not isinstance(source_event_id,str) or not source_event_id.strip():
            raise ValueError("source_event_id must be a non-empty string")
        if channel!="in_person": raise ValueError("memory sharing currently requires the in_person channel")
        if sender.location_id is None or sender.location_id!=recipient.location_id:
            raise ValueError("in-person memory sharing requires both people at the same location")
        source=next((event for event in self.events if event.event_id==source_event_id),None)
        if source is None: raise ValueError("unknown source event")
        if source_event_id not in sender.memories:
            raise ValueError("sender does not have the source event in memory")
        if source_event_id in recipient.memories:
            raise ValueError("recipient already has the source event in memory")
        source_payload=_detached_json_copy(source.payload,"source event payload")
        if source.kind=="npc.memory_shared":
            lineage=source.payload.get("lineage_event_ids")
            if lineage is None:
                root=source.payload.get("source_event_id")
                if not isinstance(root,str) or not root.strip():
                    raise ValueError("shared memory has invalid root source lineage")
                lineage=[root,source.event_id]
            elif (not isinstance(lineage,list) or not lineage
                  or any(not isinstance(item,str) or not item.strip() for item in lineage)
                  or len(lineage)!=len(set(lineage))):
                raise ValueError("shared memory has invalid source lineage")
            else:
                lineage=list(lineage)+[source.event_id]
            root=source.payload.get("root_source_event_id",lineage[0])
            if root!=lineage[0]:
                raise ValueError("shared memory root does not match its source lineage")
            history=source.payload.get("retelling_history",[])
            if not isinstance(history,list) or len(history)>8:
                raise ValueError("shared memory has invalid retelling history")
            history=_detached_json_copy(history,"retelling history")
            for item in history:
                if (not isinstance(item,dict) or set(item)!={"reporter_id","source_event_id","mode","content"}
                    or not isinstance(item["reporter_id"],str) or not item["reporter_id"].strip()
                    or not isinstance(item["source_event_id"],str) or not item["source_event_id"].strip()
                    or item["mode"] not in ("paraphrase","summary","uncertain")
                    or not isinstance(item["content"],dict)
                    or len(json.dumps(item["content"],ensure_ascii=False,allow_nan=False).encode("utf-8"))>16384):
                    raise ValueError("shared memory has malformed retelling history")
        else:
            root=source.event_id
            lineage=[source.event_id]
            history=[]
        if len(lineage)>8:
            raise ValueError("memory sharing exceeds maximum transmission depth")
        if retelling is not None:
            if not isinstance(retelling,dict) or set(retelling)!={"mode","content"}:
                raise ValueError("retelling must contain only mode and content")
            mode=retelling["mode"]
            if mode not in ("paraphrase","summary","uncertain"):
                raise ValueError("retelling mode must be paraphrase, summary or uncertain")
            if not isinstance(retelling["content"],dict):
                raise ValueError("retelling content must be a JSON object")
            content=_detached_json_copy(retelling["content"],"retelling content")
            if len(json.dumps(content,ensure_ascii=False,allow_nan=False).encode("utf-8"))>16384:
                raise ValueError("retelling content exceeds 16384 UTF-8 bytes")
            if len(history)>=8:
                raise ValueError("memory sharing exceeds maximum retelling history")
            history.append({"reporter_id":sender_id,"source_event_id":source.event_id,
                            "mode":mode,"content":content})
        return self.emit(
            "npc.memory_shared","in_person_memory_sharing",(sender_id,recipient_id),
            {"sender_id":sender_id,"recipient_id":recipient_id,"channel":channel,
             "source_event_id":source.event_id,"source_kind":source.kind,
             "source_timestamp":source.timestamp,"source_cause":source.cause,
             "source_participants":list(source.participants),
             "source_payload":source_payload,"root_source_event_id":root,
             "lineage_event_ids":lineage,"transmission_depth":len(lineage),
             "retelling_history":history},
        )
    def share_memory_many(self,sender_id,recipient_ids,source_event_id,channel="in_person",retelling=None):
        """Fan out one owned source to a bounded, prevalidated recipient set."""
        sender=self._person(sender_id)
        if not isinstance(recipient_ids,list) or not 2<=len(recipient_ids)<=8:
            raise ValueError("recipient_ids must contain between 2 and 8 person IDs")
        if any(not isinstance(pid,str) or not pid.strip() for pid in recipient_ids):
            raise ValueError("recipient_ids must contain non-empty person IDs")
        if len(recipient_ids)!=len(set(recipient_ids)):
            raise ValueError("recipient_ids must not contain duplicates")
        if sender_id in recipient_ids:
            raise ValueError("sender cannot be a memory-sharing recipient")
        if not isinstance(source_event_id,str) or not source_event_id.strip():
            raise ValueError("source_event_id must be a non-empty string")
        if channel!="in_person":
            raise ValueError("memory sharing currently requires the in_person channel")
        if sender.location_id is None:
            raise ValueError("in-person memory sharing requires a concrete sender location")
        source=next((event for event in self.events if event.event_id==source_event_id),None)
        if source is None:
            raise ValueError("unknown source event")
        if source_event_id not in sender.memories:
            raise ValueError("sender does not have the source event in memory")
        # Validate every recipient before the first append so one invalid target
        # cannot leave a partially delivered fan-out in the authoritative log.
        for recipient_id in recipient_ids:
            recipient=self._person(recipient_id)
            if recipient.location_id!=sender.location_id:
                raise ValueError("in-person memory sharing requires all recipients at the sender location")
            if source_event_id in recipient.memories:
                raise ValueError("recipient already has the source event in memory")
        return [
            self.share_memory(sender_id,recipient_id,source_event_id,channel,retelling)
            for recipient_id in recipient_ids
        ]
    def infer_memory(self,observer_id,source_event_ids,inference_type):
        """Record an explicit, evidence-linked hypothesis without asserting truth."""
        observer=self._person(observer_id)
        if not isinstance(source_event_ids,list) or not 2<=len(source_event_ids)<=8:
            raise ValueError("source_event_ids must contain between 2 and 8 event IDs")
        if any(not isinstance(event_id,str) or not event_id.strip() for event_id in source_event_ids):
            raise ValueError("source_event_ids must contain non-empty strings")
        if len(source_event_ids)!=len(set(source_event_ids)):
            raise ValueError("source_event_ids must not contain duplicates")
        if not isinstance(inference_type,str) or re.fullmatch(r"[a-z][a-z0-9_]{0,63}",inference_type) is None:
            raise ValueError("inference_type must be a lowercase stable label")
        event_by_id={event.event_id:event for event in self.events}
        evidence=[]
        for event_id in source_event_ids:
            source=event_by_id.get(event_id)
            if source is None:
                raise ValueError(f"unknown source event: {event_id}")
            if event_id not in observer.memories:
                raise ValueError(f"observer does not have source event in memory: {event_id}")
            evidence.append({
                "event_id":source.event_id,"kind":source.kind,"timestamp":source.timestamp,
                "cause":source.cause,"participants":list(source.participants),
                "payload":_detached_json_copy(source.payload,"source event payload"),
            })
        return self.emit(
            "npc.memory_inferred","explicit_evidence_inference",(observer_id,),
            {"observer_id":observer_id,"inference_type":inference_type,
             "source_event_ids":list(source_event_ids),"source_evidence":evidence,
             "epistemic_status":"hypothesis"},
        )

    def contest_memory(self,observer_id,hypothesis_event_id,counter_event_ids):
        """Record counter-evidence without deciding which account is true."""
        observer=self._person(observer_id)
        if not isinstance(hypothesis_event_id,str) or not hypothesis_event_id.strip():
            raise ValueError("hypothesis_event_id must be a non-empty event ID")
        if not isinstance(counter_event_ids,list) or not 1<=len(counter_event_ids)<=8:
            raise ValueError("counter_event_ids must contain between 1 and 8 event IDs")
        if any(not isinstance(event_id,str) or not event_id.strip() for event_id in counter_event_ids):
            raise ValueError("counter_event_ids must contain non-empty strings")
        if len(counter_event_ids)!=len(set(counter_event_ids)):
            raise ValueError("counter_event_ids must not contain duplicates")
        event_by_id={event.event_id:event for event in self.events}
        hypothesis=event_by_id.get(hypothesis_event_id)
        if hypothesis is None:
            raise ValueError("unknown hypothesis event")
        if hypothesis_event_id not in observer.memories:
            raise ValueError("observer does not have the hypothesis in memory")
        if hypothesis.kind!="npc.memory_inferred" or hypothesis.payload.get("epistemic_status")!="hypothesis":
            raise ValueError("source event is not an unresolved inference hypothesis")
        counter_evidence=[]
        for event_id in counter_event_ids:
            if event_id==hypothesis_event_id:
                raise ValueError("counter-evidence cannot cite the hypothesis itself")
            source=event_by_id.get(event_id)
            if source is None:
                raise ValueError(f"unknown counter-evidence event: {event_id}")
            if event_id not in observer.memories:
                raise ValueError(f"observer does not have counter-evidence in memory: {event_id}")
            counter_evidence.append({
                "event_id":source.event_id,"kind":source.kind,"timestamp":source.timestamp,
                "cause":source.cause,"participants":list(source.participants),
                "payload":_detached_json_copy(source.payload,"counter-evidence payload"),
            })
        hypothesis_evidence={
            "event_id":hypothesis.event_id,"kind":hypothesis.kind,
            "timestamp":hypothesis.timestamp,"cause":hypothesis.cause,
            "participants":list(hypothesis.participants),
            "payload":_detached_json_copy(hypothesis.payload,"hypothesis payload"),
        }
        return self.emit(
            "npc.memory_contested","explicit_counter_evidence",(observer_id,),
            {"observer_id":observer_id,"hypothesis_event_id":hypothesis_event_id,
             "hypothesis_evidence":hypothesis_evidence,
             "counter_event_ids":list(counter_event_ids),
             "counter_evidence":counter_evidence,
             "epistemic_status":"contested","resolution_status":"unresolved"},
        )

    def observe_event(self,observer_id,source_event_id):
        """Record direct, co-located witnessing of an event at its current world tick."""
        observer=self._person(observer_id)
        if not isinstance(source_event_id,str) or not source_event_id.strip():
            raise ValueError("source_event_id must be a non-empty string")
        source=next((event for event in self.events if event.event_id==source_event_id),None)
        if source is None: raise ValueError("unknown source event")
        if observer_id in source.participants:
            raise ValueError("event participant cannot separately observe the same event")
        if not source.participants:
            raise ValueError("direct observation requires at least one present event participant")
        if source.timestamp!=self.clock.isoformat():
            raise ValueError("direct observation must occur at the source event's current world tick")
        if observer.location_id is None:
            raise ValueError("observer must have a concrete location")
        participants=[self._person(pid) for pid in source.participants]
        if any(person.location_id!=observer.location_id for person in participants):
            raise ValueError("observer must be co-located with every event participant")
        if source_event_id in observer.memories:
            raise ValueError("observer already has this source event in memory")
        payload=_detached_json_copy(source.payload,"source event payload")
        return self.emit(
            "npc.memory_observed","direct_co_located_observation",(observer_id,),
            {"observer_id":observer_id,"source_event_id":source.event_id,
             "source_kind":source.kind,"source_timestamp":source.timestamp,
             "source_cause":source.cause,"source_participants":list(source.participants),
             "source_payload":payload,"observation_mode":"co_located_same_tick"},
        )
    def register_presence(self,person_id,location_id):
        """Record an engine-reported coarse presence at a known route node."""
        person=self._person(person_id)
        if not isinstance(location_id,str) or location_id not in self.route_nodes:
            raise ValueError("presence location must reference a known route node")
        if person.active_journey is not None:
            raise ValueError("cannot register manual presence during an active journey")
        previous=person.location_id
        if previous==location_id:
            return {"person_id":person_id,"previous_location_id":previous,
                    "location_id":location_id,"changed":False}
        person.location_id=location_id
        self.emit("person.location_changed","engine_presence_report",(person_id,),
                  {"from_location_id":previous,"to_location_id":location_id})
        return {"person_id":person_id,"previous_location_id":previous,
                "location_id":location_id,"changed":True}

    def add_person(self,p):
        if not isinstance(p,Person): raise ValueError("person object required")
        _validate_person_schedule(p.schedule)
        if p.person_id in self.people: raise ValueError(f"duplicate person ID: {p.person_id}")
        born=date.fromisoformat(p.birth_date); today=self.clock.date()
        age=today.year-born.year-((today.month,today.day)<(born.month,born.day))
        if age<0: raise ValueError("person birth date is in the future")
        p.life_stage=self.life_stage_for_age(age)
        self.people[p.person_id]=p; self.emit("person.created","character_creation",(p.person_id,),{"name":p.name})
    def add_building(self,b):
        if not isinstance(b,Building): raise ValueError("invalid building")
        b.__post_init__()
        if b.building_id in self.buildings: raise ValueError("duplicate building ID")
        if any(pid not in self.people for pid in b.occupants): raise ValueError("building occupants reference unknown people")
        self.buildings[b.building_id]=b; self.emit("building.created","world_initialization",(),{"building_id":b.building_id})
    def assign_home(self,pid,bid):
        p=self._person(pid)
        if bid not in self.buildings: raise ValueError("unknown building")
        b=self.buildings[bid]
        b.__post_init__()
        if p.home_id==bid: return
        if len(b.occupants)>=b.capacity: raise ValueError("no residential capacity")
        if p.home_id and pid in self.buildings[p.home_id].occupants: self.buildings[p.home_id].occupants.remove(pid)
        b.occupants.append(pid); p.home_id=bid
        self.emit("housing.home_assigned","residential_agreement",(pid,),{"building_id":bid})
    def add_interactable(self,target):
        if not isinstance(target,Interactable): raise ValueError("invalid interactable")
        target.__post_init__()
        if target.target_id in self.interactables: raise ValueError("duplicate interactable ID")
        if target.owner_id and target.owner_id not in self.people: raise ValueError("unknown interactable owner")
        if target.location_id and target.location_id not in self.route_nodes: raise ValueError("unknown interactable location")
        self.interactables[target.target_id]=target
        self.emit("world.interactable_added","world_initialization",(),{"target_id":target.target_id})
    def add_vehicle(self,vehicle):
        if not isinstance(vehicle,Vehicle): raise ValueError("invalid or duplicate vehicle")
        vehicle.__post_init__()
        if vehicle.vehicle_id in self.vehicles: raise ValueError("invalid or duplicate vehicle")
        if vehicle.location_id not in self.route_nodes: raise ValueError("vehicle requires a valid route location")
        self._account_balance(vehicle.owner_account)
        if any(pid not in self.people for pid in vehicle.permitted_driver_ids): raise ValueError("unknown permitted vehicle driver")
        self.vehicles[vehicle.vehicle_id]=vehicle
        self.emit("transport.vehicle_added","vehicle_registration",tuple(vehicle.permitted_driver_ids),{"vehicle_id":vehicle.vehicle_id,"owner_account":vehicle.owner_account,"location_id":vehicle.location_id})
        return vehicle
    def _can_drive_vehicle(self,person_id,vehicle):
        if person_id in vehicle.permitted_driver_ids or vehicle.owner_account==person_id: return True
        if vehicle.owner_account.startswith("household:"):
            household_id=vehicle.owner_account.split(":",1)[1]
            household=self.households.get(household_id)
            return bool(household and person_id in household.member_ids)
        return False
    def drive_vehicle(self,person_id,vehicle_id,destination_id):
        person=self._person(person_id)
        if vehicle_id not in self.vehicles: raise ValueError("unknown vehicle")
        vehicle=self.vehicles[vehicle_id]
        vehicle.__post_init__()
        if not self._can_drive_vehicle(person_id,vehicle): raise ValueError("person is not authorized to drive this vehicle")
        if vehicle.condition<=0: raise ValueError("vehicle is not operational")
        if person.location_id is None or person.location_id!=vehicle.location_id: raise ValueError("person must be at the vehicle location")
        route=self.find_route(vehicle.location_id,destination_id,"car")
        fuel_needed=math.ceil(route["distance_m"]/1000*vehicle.fuel_consumption_ml_per_km)
        if vehicle.fuel_ml<fuel_needed: raise ValueError("insufficient vehicle fuel")
        origin=vehicle.location_id
        vehicle.fuel_ml-=fuel_needed
        person.active_vehicle_id=vehicle_id
        try:
            self.advance(route["minutes"])
        finally:
            person.active_vehicle_id=None
        person.location_id=destination_id; vehicle.location_id=destination_id
        vehicle.odometer_m+=route["distance_m"]
        wear,vehicle.wear_remainder_m=divmod(vehicle.wear_remainder_m+route["distance_m"],100000)
        vehicle.condition=max(0,vehicle.condition-wear)
        self.emit("transport.vehicle_journey_completed","vehicle_route_travel",(person_id,),
                  {"vehicle_id":vehicle_id,"from":origin,"to":destination_id,"distance_m":route["distance_m"],
                   "minutes":route["minutes"],"fuel_used_ml":fuel_needed,"fuel_remaining_ml":vehicle.fuel_ml,"odometer_m":vehicle.odometer_m,"condition":vehicle.condition})
        return {**route,"fuel_used_ml":fuel_needed,"fuel_remaining_ml":vehicle.fuel_ml}
    def refuel_vehicle(self,person_id,vehicle_id,fuel_ml,provider_account,price_cents_per_litre):
        self._person(person_id)
        if vehicle_id not in self.vehicles: raise ValueError("unknown vehicle")
        vehicle=self.vehicles[vehicle_id]
        vehicle.__post_init__()
        if not self._can_drive_vehicle(person_id,vehicle): raise ValueError("person is not authorized to refuel this vehicle")
        if not isinstance(fuel_ml,int) or isinstance(fuel_ml,bool) or fuel_ml<=0 or vehicle.fuel_ml+fuel_ml>vehicle.fuel_capacity_ml:
            raise ValueError("refuel amount exceeds tank capacity or is invalid")
        if not isinstance(price_cents_per_litre,int) or isinstance(price_cents_per_litre,bool) or price_cents_per_litre<=0:
            raise ValueError("fuel price must be positive cents per litre")
        cost=math.ceil(fuel_ml*price_cents_per_litre/1000)
        tx=self.transfer(person_id,provider_account,cost,f"vehicle-refuel:{vehicle_id}")
        vehicle.fuel_ml+=fuel_ml
        self.emit("transport.vehicle_refueled","fuel_purchase",(person_id,),{"vehicle_id":vehicle_id,"fuel_ml":fuel_ml,"cost_cents":cost,"transaction_id":tx.transaction_id})
        return tx
    def repair_vehicle(self,person_id,vehicle_id,condition_points,provider_account,price_cents_per_point):
        self._person(person_id)
        if vehicle_id not in self.vehicles: raise ValueError("unknown vehicle")
        vehicle=self.vehicles[vehicle_id]
        vehicle.__post_init__()
        if not self._can_drive_vehicle(person_id,vehicle): raise ValueError("person is not authorized to repair this vehicle")
        if not isinstance(condition_points,int) or isinstance(condition_points,bool) or condition_points<=0 or vehicle.condition+condition_points>100:
            raise ValueError("repair amount must restore condition by 1-100 points without exceeding 100")
        if not isinstance(price_cents_per_point,int) or isinstance(price_cents_per_point,bool) or price_cents_per_point<=0:
            raise ValueError("repair price must be positive cents per condition point")
        cost=condition_points*price_cents_per_point
        tx=self.transfer(person_id,provider_account,cost,f"vehicle-repair:{vehicle_id}")
        vehicle.condition+=condition_points
        self.emit("transport.vehicle_repaired","vehicle_maintenance",(person_id,),{"vehicle_id":vehicle_id,"condition_points":condition_points,"condition":vehicle.condition,"cost_cents":cost,"transaction_id":tx.transaction_id})
        return tx
    def attempt_access(self,person_id,target_id,action="open"):
        person=self._person(person_id)
        if target_id not in self.interactables: raise ValueError("unknown interactable")
        target=self.interactables[target_id]
        if target.location_id and person.location_id!=target.location_id:
            raise ValueError("person must be at the interactable location")
        succeeded=self.interact(person_id,target_id,action)
        if succeeded: return {"success":True,"detected":False,"incident_id":None,"fine_cents":0}
        location=target.location_id or person.location_id
        witnesses=sorted(p.person_id for p in self.people.values() if p.person_id!=person_id and location is not None and p.location_id==location)
        detection_score=min(100,target.security_level+25*len(witnesses))
        detected=detection_score>=50
        if not detected:
            self.emit("access.attempt_unnoticed","unauthorized_access_attempt",(person_id,),{"target_id":target_id,"action":action,"detection_score":detection_score})
            return {"success":False,"detected":False,"incident_id":None,"fine_cents":0}
        severity=2 if target.access_level=="restricted" else 1
        fine=500+target.security_level*10+(500 if severity==2 else 0)
        self._legal_incident_counter+=1
        incident=LegalIncident(f"legal-incident-{self._legal_incident_counter:06d}",person_id,target_id,
            "unauthorized_entry" if severity==2 else "trespass",severity,fine,witnesses,self.clock.isoformat())
        self.legal_incidents[incident.incident_id]=incident
        self.emit("legal.incident_created","detected_unauthorized_access",(person_id,*witnesses),
                  {"incident_id":incident.incident_id,"target_id":target_id,"incident_type":incident.incident_type,
                   "severity":severity,"fine_cents":fine,"witness_ids":witnesses})
        self._adjust_need(person_id,"stress",5,"legal_incident")
        return {"success":False,"detected":True,"incident_id":incident.incident_id,"fine_cents":fine}
    def pay_legal_fine(self,person_id,incident_id):
        self._person(person_id)
        if incident_id not in self.legal_incidents: raise ValueError("unknown legal incident")
        incident=self.legal_incidents[incident_id]
        incident.__post_init__()
        if incident.person_id!=person_id or incident.status!="open": raise ValueError("incident is not payable by this person")
        tx=self.transfer(person_id,"treasury",incident.fine_cents,f"legal-fine:{incident_id}")
        incident.status="paid"
        self.emit("legal.fine_paid","legal_consequence",(person_id,),{"incident_id":incident_id,"fine_cents":incident.fine_cents,"transaction_id":tx.transaction_id})
        return tx
    def grant_access(self,pid,target_id):
        p=self._person(pid)
        if target_id not in self.interactables: raise ValueError("unknown interactable")
        if target_id not in p.permissions: p.permissions.append(target_id)
        self.emit("access.permission_granted","owner_or_authority_action",(pid,),{"target_id":target_id})
    def interact(self,pid,target_id,action):
        p=self._person(pid)
        if target_id not in self.interactables: raise ValueError("unknown interactable")
        target=self.interactables[target_id]
        target.__post_init__()
        if action not in ("inspect","use","open","close","activate","deactivate"):
            raise ValueError("unsupported interaction verb")
        permitted=(target.access_level=="public" or target.owner_id==pid or target_id in p.permissions)
        if not permitted:
            self.emit("interaction.denied","access_policy",(pid,),{"target_id":target_id,"action":action,"access_level":target.access_level})
            return False
        if action=="open": target.state["open"]=True
        elif action=="close": target.state["open"]=False
        elif action=="activate": target.state["active"]=True
        elif action=="deactivate": target.state["active"]=False
        target.state["last_action"]=action
        target.state["last_actor"]=pid
        self.emit("interaction.completed","contextual_interaction",(pid,),{"target_id":target_id,"action":action})
        return True
    def add_route_node(self,node):
        if not isinstance(node,RouteNode): raise ValueError("invalid route node")
        node.__post_init__()
        if node.node_id in self.route_nodes: raise ValueError("duplicate route node")
        self.route_nodes[node.node_id]=node
        self.emit("transport.node_added","world_initialization",(),{"node_id":node.node_id})
    def add_route_edge(self,edge):
        if not isinstance(edge,RouteEdge): raise ValueError("invalid route edge")
        edge.__post_init__()
        if edge.edge_id in self.route_edges: raise ValueError("duplicate route edge")
        if edge.start_id not in self.route_nodes or edge.end_id not in self.route_nodes: raise ValueError("route edge endpoint missing")
        self.route_edges[edge.edge_id]=edge
        self.emit("transport.edge_added","world_initialization",(),{"edge_id":edge.edge_id})
    def set_weather(self,state):
        if not isinstance(state,WeatherState): raise ValueError("weather state object required")
        state.__post_init__()
        self.weather[state.region_id]=state
        state.updated_at=self.clock.isoformat()
        self.emit("environment.weather_changed","weather_system",(),{"region_id":state.region_id,
            "condition":state.condition,"temperature_c":state.temperature_c,
            "precipitation_mm_per_hour":state.precipitation_mm_per_hour,
            "wind_kph":state.wind_kph,"visibility_m":state.visibility_m})
        return state
    def schedule_weather_change(self,region_id,effective_at,state):
        if not isinstance(state,WeatherState) or state.region_id!=region_id:
            raise ValueError("forecast state must match its region")
        instant=datetime.fromisoformat(effective_at) if isinstance(effective_at,str) else effective_at
        if not isinstance(instant,datetime) or instant.tzinfo is None or instant<=self.clock:
            raise ValueError("weather change must have a future timezone-aware timestamp")
        forecast=WeatherForecast(region_id,instant.isoformat(),state)
        forecast.__post_init__()
        if any(x.region_id==region_id and x.effective_at==forecast.effective_at for x in self.weather_forecasts):
            raise ValueError("duplicate weather forecast for region and time")
        self.weather_forecasts.append(forecast)
        self.weather_forecasts.sort(key=lambda x:(datetime.fromisoformat(x.effective_at),x.region_id))
        self.emit("environment.weather_forecast_added","weather_forecast",( ),{"region_id":region_id,"effective_at":forecast.effective_at,"condition":state.condition})
        return forecast
    def _process_weather_forecasts(self):
        for forecast in self.weather_forecasts: forecast.__post_init__()
        due=[]
        while self.weather_forecasts and datetime.fromisoformat(self.weather_forecasts[0].effective_at)<=self.clock:
            due.append(self.weather_forecasts.pop(0))
        for forecast in due: self.set_weather(forecast.state)
        return due
    def _weather_factor(self,edge,mode):
        factors=[]
        for node_id in (edge.start_id,edge.end_id):
            weather=self.weather.get(self.route_nodes[node_id].region_id)
            if weather is None: continue
            weather.__post_init__()
            factor={"clear":1.0,"cloudy":1.01,"rain":1.0,"snow":1.25,"storm":1.35,"fog":1.05}[weather.condition]
            if weather.condition=="rain":
                factor+=min(0.35,weather.precipitation_mm_per_hour*(0.012 if mode=="walk" else 0.022 if mode=="bike" else 0.008))
            if weather.condition=="snow": factor+=min(0.35,weather.precipitation_mm_per_hour*0.025)
            if weather.condition=="storm": factor+=min(0.25,weather.precipitation_mm_per_hour*0.01)
            threshold=20 if mode in ("walk","bike") else 35
            divisor=180 if mode=="bike" else 300 if mode=="walk" else 500
            factor+=min(0.25,max(0.0,weather.wind_kph-threshold)/divisor)
            if weather.visibility_m<500: factor+=0.30 if mode=="car" else 0.18 if mode=="bike" else 0.08
            elif weather.visibility_m<2000: factor+=0.15 if mode=="car" else 0.10 if mode=="bike" else 0.04
            if weather.temperature_c<=-5 or weather.temperature_c>=38:
                factor+=0.05 if mode in ("walk","bike") else 0.02
            factors.append(factor)
        return max(factors,default=1.0)
    def _effective_edge_minutes(self,edge,mode):
        if edge.travel_minutes==0: return 0
        traffic_factor=edge.traffic_by_hour_permille.get(str(self.clock.hour),1000)/1000 if mode=="car" else 1.0
        return max(1,math.ceil(edge.travel_minutes*self._weather_factor(edge,mode)*traffic_factor))
    def close_route(self,edge_id,reason,duration_minutes=None):
        if edge_id not in self.route_edges: raise ValueError("unknown route edge")
        if not isinstance(reason,str) or not reason.strip(): raise ValueError("route closure requires a reason")
        if duration_minutes is not None and (not isinstance(duration_minutes,int) or isinstance(duration_minutes,bool) or duration_minutes<=0):
            raise ValueError("closure duration must be a positive number of minutes")
        edge=self.route_edges[edge_id]
        edge.closed=True; edge.closure_reason=reason.strip()
        edge.closed_until=(self.clock+timedelta(minutes=duration_minutes)).isoformat() if duration_minutes is not None else None
        self.emit("transport.route_closed","road_closure",(),{"edge_id":edge_id,"reason":edge.closure_reason,"closed_until":edge.closed_until})
        return edge
    def reopen_route(self,edge_id,reason="closure_cleared"):
        if edge_id not in self.route_edges: raise ValueError("unknown route edge")
        edge=self.route_edges[edge_id]
        if not edge.closed: return False
        previous=edge.closure_reason
        edge.closed=False; edge.closure_reason=None; edge.closed_until=None
        self.emit("transport.route_reopened","road_closure_resolved",(),{"edge_id":edge_id,"previous_reason":previous,"reason":reason})
        return True
    def _process_route_closures(self):
        for edge in sorted(self.route_edges.values(),key=lambda x:x.edge_id):
            if edge.closed and edge.closed_until and self.clock>=datetime.fromisoformat(edge.closed_until):
                self.reopen_route(edge.edge_id,"scheduled_reopening")
    def add_transit_line(self,line):
        if not isinstance(line,TransitLine): raise ValueError("invalid or duplicate transit line")
        line.__post_init__()
        if line.line_id in self.transit_lines: raise ValueError("invalid or duplicate transit line")
        if any(stop not in self.route_nodes for stop in line.stop_ids): raise ValueError("transit line references unknown stop")
        self._account_balance(line.operator_account)
        self.transit_lines[line.line_id]=line
        self.emit("transport.transit_line_added","transit_network_initialization",(),{"line_id":line.line_id,"mode":line.mode,"stops":line.stop_ids})
        return line
    def buy_transit_pass(self,person_id,pass_id,duration_minutes,modes,price_cents,seller_account):
        person=self._person(person_id)
        if not isinstance(pass_id,str) or not pass_id.strip() or pass_id in self.transit_passes:
            raise ValueError("transit pass ID must be non-empty and unique")
        if not isinstance(duration_minutes,int) or isinstance(duration_minutes,bool) or duration_minutes<=0:
            raise ValueError("transit pass duration must be positive minutes")
        if not isinstance(modes,(list,tuple,set)):
            raise ValueError("transit pass modes must be a collection")
        supported_modes={"bus","tram","metro","train","ferry"}
        if not modes or any(not isinstance(mode,str) or mode not in supported_modes for mode in modes):
            raise ValueError("transit pass requires supported public transport modes")
        normalized_modes=sorted(set(modes))
        if not isinstance(price_cents,int) or isinstance(price_cents,bool) or price_cents<=0:
            raise ValueError("transit pass price must be positive cents")
        self._account_balance(seller_account)
        valid_from=self.clock
        expires_at=valid_from+timedelta(minutes=duration_minutes)
        fare_pass=TransitPass(pass_id,person_id,normalized_modes,valid_from.isoformat(),expires_at.isoformat(),price_cents,seller_account)
        tx=self.transfer(person_id,seller_account,price_cents,f"transit-pass:{pass_id}")
        self.transit_passes[pass_id]=fare_pass
        self.emit("transport.transit_pass_purchased","transit_pass_purchase",(person_id,),{"pass_id":pass_id,"modes":normalized_modes,"valid_from":fare_pass.valid_from,"expires_at":fare_pass.expires_at,"price_cents":price_cents,"transaction_id":tx.transaction_id})
        return {"pass_id":pass_id,"modes":normalized_modes,"valid_from":fare_pass.valid_from,"expires_at":fare_pass.expires_at,"price_cents":price_cents,"transaction_id":tx.transaction_id}
    def _valid_transit_pass(self,person_id,mode,at_time,operator_account):
        matches=[]
        for fare_pass in self.transit_passes.values():
            if (fare_pass.owner_id!=person_id or mode not in fare_pass.modes
                    or fare_pass.seller_account!=operator_account): continue
            starts=datetime.fromisoformat(fare_pass.valid_from); expires=datetime.fromisoformat(fare_pass.expires_at)
            if starts<=at_time<expires: matches.append(fare_pass)
        return min(matches,key=lambda item:(datetime.fromisoformat(item.expires_at),item.pass_id)) if matches else None
    def close_transit_line(self,line_id,reason,duration_minutes=None):
        if line_id not in self.transit_lines: raise ValueError("unknown transit line")
        self.transit_lines[line_id].__post_init__()
        if not isinstance(reason,str) or not reason.strip(): raise ValueError("transit closure requires a reason")
        if duration_minutes is not None and (not isinstance(duration_minutes,int) or isinstance(duration_minutes,bool) or duration_minutes<=0):
            raise ValueError("transit closure duration must be positive minutes")
        line=self.transit_lines[line_id]
        line.closed=True; line.closure_reason=reason.strip()
        line.closed_until=(self.clock+timedelta(minutes=duration_minutes)).isoformat() if duration_minutes is not None else None
        self.emit("transport.transit_line_closed","transit_service_disruption",(),{"line_id":line_id,"reason":line.closure_reason,"closed_until":line.closed_until})
        return line
    def reopen_transit_line(self,line_id,reason="service_restored"):
        if line_id not in self.transit_lines: raise ValueError("unknown transit line")
        line=self.transit_lines[line_id]
        line.__post_init__()
        if not line.closed: return False
        previous=line.closure_reason
        line.closed=False; line.closure_reason=None; line.closed_until=None
        self.emit("transport.transit_line_reopened","transit_service_restored",(),{"line_id":line_id,"previous_reason":previous,"reason":reason})
        return True
    def _process_transit_line_closures(self):
        for line in sorted(self.transit_lines.values(),key=lambda x:x.line_id):
            line.__post_init__()
            if line.closed and line.closed_until and self.clock>=datetime.fromisoformat(line.closed_until):
                self.reopen_transit_line(line.line_id,"scheduled_service_restoration")
    def _next_transit_departure(self,line,origin_index,direction,after=None):
        if direction==1:
            offset=sum(line.segment_minutes[:origin_index])
        else:
            offset=sum(line.segment_minutes[origin_index:])
        now=after or self.clock
        for day_offset in range(8):
            service_date=now.date()+timedelta(days=day_offset)
            if service_date.weekday() not in line.service_weekdays: continue
            terminal_minute=line.first_departure_minute
            while terminal_minute<=line.last_departure_minute:
                departure=datetime.combine(service_date,datetime.min.time(),tzinfo=now.tzinfo)+timedelta(minutes=terminal_minute+offset)
                if departure>=now: return departure
                terminal_minute+=line.headway_minutes
        return None
    def plan_transit_journey(self,person_id,destination_id,line_id=None,transfer_minutes=3):
        person=self._person(person_id)
        if person.location_id is None: raise ValueError("person has no starting location")
        if person.location_id==destination_id: raise ValueError("person is already at the destination")
        if destination_id not in self.route_nodes: raise ValueError("unknown transit destination")
        if not isinstance(transfer_minutes,int) or isinstance(transfer_minutes,bool) or transfer_minutes<0:
            raise ValueError("transfer time must be a non-negative integer")
        if line_id is not None and line_id not in self.transit_lines: raise ValueError("unknown transit line")
        lines=([self.transit_lines[line_id]] if line_id is not None else sorted(self.transit_lines.values(),key=lambda x:x.line_id))
        for line in lines: line.__post_init__()
        for fare_pass in self.transit_passes.values(): fare_pass.__post_init__()
        lines=[line for line in lines if not line.closed]
        stop_ids=sorted({stop for line in lines for stop in line.stop_ids})
        start_state=(person.location_id,None,0)
        best={start_state:(self.clock,0)}
        previous={}
        counter=0
        queue=[(self.clock,0,counter,start_state)]
        # First-mile walking creates candidate boarding states at reachable stops.
        for stop_id in stop_ids:
            if stop_id==person.location_id: continue
            try: access_route=self.find_route(person.location_id,stop_id,"walk")
            except ValueError: continue
            if access_route["minutes"]<=0 or destination_id in access_route["nodes"]: continue
            access_arrival=self.clock+timedelta(minutes=access_route["minutes"])
            access_state=(stop_id,None,0)
            candidate=(access_arrival,0)
            if candidate<best.get(access_state,(datetime.max.replace(tzinfo=self.clock.tzinfo),10**18)):
                best[access_state]=candidate
                previous[access_state]=(start_state,{"leg_type":"walk","mode":"walk","from":person.location_id,"to":stop_id,
                    "walk_minutes":access_route["minutes"],"wait_minutes":0,"ride_minutes":0,"fare_cents":0,
                    "route_nodes":access_route["nodes"]})
                counter+=1
                heapq.heappush(queue,(access_arrival,0,counter,access_state))
        destination_state=None
        destination_egress=None
        destination_cost=None
        while queue:
            arrival_so_far,fare_so_far,_,state=heapq.heappop(queue)
            if best.get(state)!=(arrival_so_far,fare_so_far): continue
            if destination_cost is not None and arrival_so_far>destination_cost[0]: break
            stop_id,last_line_id,last_direction=state
            # A passenger may walk from any reached transit stop to the final destination.
            if last_line_id is not None:
                try: egress_route=self.find_route(stop_id,destination_id,"walk")
                except ValueError: egress_route=None
                if egress_route is not None:
                    final_arrival=arrival_so_far+timedelta(minutes=egress_route["minutes"])
                    candidate=(final_arrival,fare_so_far)
                    if destination_cost is None or candidate<destination_cost:
                        destination_cost=candidate
                        destination_state=state
                        destination_egress=({"leg_type":"walk","mode":"walk","from":stop_id,"to":destination_id,
                            "walk_minutes":egress_route["minutes"],"wait_minutes":0,"ride_minutes":0,"fare_cents":0,
                            "route_nodes":egress_route["nodes"]} if egress_route["minutes"] else None)
            for line in lines:
                if stop_id not in line.stop_ids: continue
                stop_index=line.stop_ids.index(stop_id)
                for direction in (1,-1):
                    next_index=stop_index+direction
                    if next_index<0 or next_index>=len(line.stop_ids): continue
                    if direction==-1 and not line.bidirectional: continue
                    continuing=(last_line_id==line.line_id and last_direction==direction)
                    ready_at=arrival_so_far if continuing else arrival_so_far+timedelta(minutes=transfer_minutes if last_line_id is not None else 0)
                    departure=ready_at if continuing else self._next_transit_departure(line,stop_index,direction,ready_at)
                    if departure is None: continue
                    segment_index=min(stop_index,next_index)
                    ride_minutes=line.segment_minutes[segment_index]
                    next_arrival=departure+timedelta(minutes=ride_minutes)
                    wait_minutes=max(0,math.ceil((departure-arrival_so_far).total_seconds()/60))
                    fare_pass=None if continuing else self._valid_transit_pass(person_id,line.mode,departure,line.operator_account)
                    boarding_fare=0 if continuing or fare_pass is not None else line.fare_cents
                    leg={"leg_type":"transit","line_id":line.line_id,"mode":line.mode,"from":stop_id,"to":line.stop_ids[next_index],
                         "departure_at":departure.isoformat(),"arrival_at":next_arrival.isoformat(),
                         "wait_minutes":wait_minutes,"transfer_minutes":transfer_minutes if last_line_id is not None and not continuing else 0,
                         "ride_minutes":ride_minutes,"walk_minutes":0,"fare_cents":boarding_fare,
                         "fare_pass_id":fare_pass.pass_id if fare_pass is not None else None,
                         "operator_account":line.operator_account,"direction":direction}
                    next_state=(line.stop_ids[next_index],line.line_id,direction)
                    next_fare=fare_so_far+boarding_fare
                    candidate=(next_arrival,next_fare)
                    if candidate<best.get(next_state,(datetime.max.replace(tzinfo=self.clock.tzinfo),10**18)):
                        best[next_state]=candidate
                        previous[next_state]=(state,leg)
                        counter+=1
                        heapq.heappush(queue,(next_arrival,next_fare,counter,next_state))
        if destination_state is None: raise ValueError("no public transport connection available for this journey")
        legs=[]
        cursor=destination_state
        while cursor!=start_state:
            prior,leg=previous[cursor]
            legs.append(leg)
            cursor=prior
        legs.reverse()
        if destination_egress is not None: legs.append(destination_egress)
        transit_legs=[leg for leg in legs if leg["leg_type"]=="transit"]
        wait_total=sum(leg["wait_minutes"] for leg in transit_legs)
        ride_total=sum(leg["ride_minutes"] for leg in transit_legs)
        walk_total=sum(leg["walk_minutes"] for leg in legs)
        fare_total=sum(leg["fare_cents"] for leg in transit_legs)
        line_ids=[]
        for leg in transit_legs:
            if not line_ids or line_ids[-1]!=leg["line_id"]: line_ids.append(leg["line_id"])
        modes=list(dict.fromkeys(leg["mode"] for leg in transit_legs))
        first_departure=transit_legs[0]["departure_at"]
        final_arrival=(destination_cost[0]).isoformat()
        pass_ids=list(dict.fromkeys(leg["fare_pass_id"] for leg in transit_legs if leg.get("fare_pass_id")))
        return {"from":person.location_id,"to":destination_id,"legs":legs,"line_ids":line_ids,"pass_ids":pass_ids,
            "line_id":line_ids[0] if len(line_ids)==1 else None,
            "mode":modes[0] if len(modes)==1 else "mixed",
            "departure_at":first_departure,"arrival_at":final_arrival,
            "wait_minutes":wait_total,"ride_minutes":ride_total,"walk_minutes":walk_total,
            "total_minutes":wait_total+ride_total+walk_total,
            "fare_cents":fare_total,"transfer_count":max(0,len(line_ids)-1)}
    def travel_public_transport(self,person_id,destination_id,line_id=None,transfer_minutes=3):
        plan=self.plan_transit_journey(person_id,destination_id,line_id,transfer_minutes)
        person=self._person(person_id)
        if person.money_cents<plan["fare_cents"]: raise ValueError("insufficient funds for complete transit journey")
        transactions=[]
        for index,leg in enumerate(plan["legs"]):
            if leg["leg_type"]=="transit" and leg["fare_cents"]:
                tx=self.transfer(person_id,leg["operator_account"],leg["fare_cents"],
                    f"transit:{person_id}:{leg['line_id']}:{index}:{self.clock.isoformat()}")
                transactions.append(tx)
        origin=person.location_id
        self.advance(plan["total_minutes"])
        person.location_id=destination_id
        self.emit("transport.transit_journey_completed","scheduled_public_transport",(person_id,),
            {"line_ids":plan["line_ids"],"from":origin,"to":destination_id,
             "wait_minutes":plan["wait_minutes"],"ride_minutes":plan["ride_minutes"],
             "walk_minutes":plan["walk_minutes"],"transfer_count":plan["transfer_count"],
             "fare_cents":plan["fare_cents"],"pass_ids":plan["pass_ids"],"transaction_ids":[tx.transaction_id for tx in transactions]})
        return {**plan,"transaction_ids":[tx.transaction_id for tx in transactions],
            "transaction_id":transactions[0].transaction_id if len(transactions)==1 else None}
    def find_route(self,start_id,end_id,mode="walk"):
        for node in self.route_nodes.values(): node.__post_init__()
        for edge in self.route_edges.values():
            edge.__post_init__()
            if edge.start_id not in self.route_nodes or edge.end_id not in self.route_nodes:
                raise ValueError("route edge endpoint missing")
        if start_id not in self.route_nodes or end_id not in self.route_nodes: raise ValueError("unknown route endpoint")
        if start_id==end_id: return {"nodes":[start_id],"distance_m":0,"minutes":0}
        graph={node:[] for node in self.route_nodes}
        for edge in self.route_edges.values():
            if not edge.closed and mode in edge.modes:
                graph[edge.start_id].append((edge.end_id,edge))
                if edge.bidirectional: graph[edge.end_id].append((edge.start_id,edge))
        queue=[(0,start_id,0)]; best={start_id:0}; previous={}
        while queue:
            cost,node,_=heapq.heappop(queue)
            if cost!=best.get(node): continue
            if node==end_id: break
            for neighbour,edge in sorted(graph[node],key=lambda item:item[0]):
                edge_minutes=self._effective_edge_minutes(edge,mode)
                new_cost=cost+edge_minutes
                if new_cost<best.get(neighbour,float("inf")):
                    best[neighbour]=new_cost; previous[neighbour]=(node,edge)
                    heapq.heappush(queue,(new_cost,neighbour,len(previous)))
        if end_id not in best: raise ValueError(f"no route for mode {mode}")
        nodes=[end_id]; distance=0; cursor=end_id
        while cursor!=start_id:
            prior,edge=previous[cursor]; distance+=edge.distance_m; cursor=prior; nodes.append(cursor)
        nodes.reverse()
        return {"nodes":nodes,"distance_m":distance,"minutes":best[end_id]}
    def travel(self,pid,destination_id,mode="walk"):
        p=self._person(pid)
        if p.location_id is None: raise ValueError("person has no starting location")
        route=self.find_route(p.location_id,destination_id,mode)
        origin=p.location_id
        self.advance(route["minutes"]); p.location_id=destination_id
        self.emit("transport.journey_completed","route_travel",(pid,),{"from":origin,"to":destination_id,"mode":mode,"minutes":route["minutes"],"distance_m":route["distance_m"]})
        return route
    def add_job(self,j):
        if not isinstance(j,Job): raise ValueError("invalid job")
        j.__post_init__()
        if j.job_id in self.jobs: raise ValueError("duplicate job ID")
        if any(pid not in self.people for pid in j.active_workers): raise ValueError("job references unknown active worker")
        if j.business_id and j.business_id not in self.businesses: raise ValueError("unknown employer business")
        self.jobs[j.job_id]=j; self.emit("employment.position_created","business_staffing",(),{"job_id":j.job_id})
    def add_product(self,product):
        if not isinstance(product,Product) or product.product_id in self.products: raise ValueError("invalid or duplicate product")
        self.products[product.product_id]=product
        self.emit("economy.product_added","catalog_management",(),{"product_id":product.product_id,"category":product.category})
        return product
    def add_business(self,business):
        if not isinstance(business,Business): raise ValueError("invalid or duplicate business")
        business.__post_init__()
        if business.business_id in self.businesses: raise ValueError("invalid or duplicate business")
        if business.owner_id and business.owner_id not in self.people: raise ValueError("unknown business owner")
        if any(pid not in self.products for pid in business.inventory) or any(pid not in self.products for pid in business.prices):
            raise ValueError("business references unknown product")
        self.businesses[business.business_id]=business
        participants=(business.owner_id,) if business.owner_id else ()
        self.emit("business.created","business_establishment",participants,{"business_id":business.business_id,"sector":business.sector,"initial_capital_cents":business.cash_cents})
        return business
    def _business(self,business_id):
        if business_id not in self.businesses: raise ValueError(f"unknown business: {business_id}")
        business=self.businesses[business_id]
        business.__post_init__()
        return business
    def set_business_price(self,business_id,product_id,price_cents):
        business=self._business(business_id)
        if business.status!="active": raise ValueError("business is not active")
        if product_id not in self.products or not isinstance(price_cents,int) or isinstance(price_cents,bool) or price_cents<=0:
            raise ValueError("invalid product or price")
        old=business.prices.get(product_id); business.prices[product_id]=price_cents
        self.emit("business.price_changed","pricing_decision",(),{"business_id":business_id,"product_id":product_id,"from":old,"to":price_cents})
    def set_business_hours(self,business_id,weekday,intervals):
        business=self._business(business_id)
        if not isinstance(weekday,int) or isinstance(weekday,bool) or not 0<=weekday<=6: raise ValueError("weekday must be in range 0..6")
        normalized=[]
        for interval in intervals:
            if not isinstance(interval,(list,tuple)) or len(interval)!=2: raise ValueError("each opening interval needs a start and end")
            start,end=interval
            try:
                datetime.strptime(start,"%H:%M"); datetime.strptime(end,"%H:%M")
            except (TypeError,ValueError): raise ValueError("opening times must use HH:MM")
            if start==end: raise ValueError("opening interval cannot have zero duration")
            normalized.append([start,end])
        business.opening_hours[str(weekday)]=normalized
        self.emit("business.opening_hours_changed","business_schedule_update",(),{"business_id":business_id,"weekday":weekday,"intervals":normalized})
    def is_business_open(self,business_id,at=None):
        business=self._business(business_id); instant=at or self.clock
        if business.status!="active": return False
        if not business.opening_hours: return True
        day=instant.weekday(); current=instant.strftime("%H:%M")
        today=business.opening_hours.get(str(day),business.opening_hours.get(day,[]))
        previous=business.opening_hours.get(str((day-1)%7),business.opening_hours.get((day-1)%7,[]))
        for start,end in today:
            if start<end and start<=current<end: return True
            if start>end and current>=start: return True
        for start,end in previous:
            if start>end and current<end: return True
        return False
    def invest_in_business(self,owner_id,business_id,amount_cents):
        business=self._business(business_id)
        if business.owner_id!=owner_id: raise ValueError("only the registered owner can invest through this action")
        return self.transfer(owner_id,f"business:{business_id}",amount_cents,f"owner-investment:{business_id}")
    def withdraw_business_funds(self,owner_id,business_id,amount_cents):
        business=self._business(business_id)
        if business.owner_id!=owner_id: raise ValueError("only the registered owner can withdraw through this action")
        return self.transfer(f"business:{business_id}",owner_id,amount_cents,f"owner-withdrawal:{business_id}")
    def set_reorder_policy(self,business_id,product_id,reorder_point,target_stock,unit_cost_cents,delivery_minutes,supplier_account="treasury"):
        business=self._business(business_id)
        if product_id not in self.products: raise ValueError("unknown reorder product")
        if not all(isinstance(x,int) and not isinstance(x,bool) for x in (reorder_point,target_stock,unit_cost_cents,delivery_minutes)):
            raise ValueError("reorder policy values must be integers")
        if reorder_point<0 or target_stock<=reorder_point or unit_cost_cents<=0 or delivery_minutes<=0:
            raise ValueError("invalid reorder threshold, target, unit cost or delivery time")
        self._account_balance(supplier_account)
        business.reorder_policies[product_id]={"reorder_point":reorder_point,"target_stock":target_stock,
            "unit_cost_cents":unit_cost_cents,"delivery_minutes":delivery_minutes,"supplier_account":supplier_account}
        self.emit("business.reorder_policy_changed","inventory_policy_update",(),{"business_id":business_id,"product_id":product_id,"reorder_point":reorder_point,"target_stock":target_stock,"delivery_minutes":delivery_minutes})
    def _maybe_auto_restock(self,business,product_id):
        policy=business.reorder_policies.get(product_id)
        if not policy or business.status!="active": return None
        stock=business.inventory.get(product_id,0)
        if stock>policy["reorder_point"]: return None
        if any(x.business_id==business.business_id and x.product_id==product_id and x.status=="in_transit" for x in self.restock_orders.values()):
            return None
        quantity=policy["target_stock"]-stock
        if quantity<=0: return None
        total=quantity*policy["unit_cost_cents"]
        if business.cash_cents<total:
            self.emit("business.auto_restock_failed","insufficient_restock_capital",(),{"business_id":business.business_id,"product_id":product_id,"required_cents":total,"available_cents":business.cash_cents})
            return None
        tx=self.transfer(f"business:{business.business_id}",policy["supplier_account"],total,f"automatic-restock:{business.business_id}:{product_id}")
        self._restock_order_counter+=1
        order=RestockOrder(f"restock-{self._restock_order_counter:06d}",business.business_id,product_id,quantity,
            policy["unit_cost_cents"],policy["supplier_account"],self.clock.isoformat(),
            (self.clock+timedelta(minutes=policy["delivery_minutes"])).isoformat(),
            payment_transaction_id=tx.transaction_id)
        self.restock_orders[order.order_id]=order
        self.emit("business.restock_order_placed","automatic_inventory_replenishment",(),{"order_id":order.order_id,"business_id":business.business_id,"product_id":product_id,"quantity":quantity,"delivery_at":order.delivery_at,"transaction_id":tx.transaction_id})
        return order
    def _process_restock_deliveries(self):
        delivered=[]
        for order in sorted(self.restock_orders.values(),key=lambda x:(x.delivery_at,x.order_id)):
            order.__post_init__()
            if order.status!="in_transit" or datetime.fromisoformat(order.delivery_at)>self.clock: continue
            business=self._business(order.business_id)
            business.inventory[order.product_id]=business.inventory.get(order.product_id,0)+order.quantity
            order.status="delivered"
            self.emit("business.restock_delivered","supplier_delivery",(),{"order_id":order.order_id,"business_id":order.business_id,"product_id":order.product_id,"quantity":order.quantity})
            delivered.append(order)
        return delivered
    def restock_business(self,business_id,product_id,quantity,unit_cost_cents,supplier_account="treasury"):
        business=self._business(business_id)
        if business.status!="active": raise ValueError("business is not active")
        if product_id not in self.products: raise ValueError("unknown product")
        if not isinstance(quantity,int) or isinstance(quantity,bool) or quantity<=0 or not isinstance(unit_cost_cents,int) or isinstance(unit_cost_cents,bool) or unit_cost_cents<=0:
            raise ValueError("restock quantity and unit cost must be positive integers")
        tx=self.transfer(f"business:{business_id}",supplier_account,quantity*unit_cost_cents,f"stock-restock:{business_id}:{product_id}")
        business.inventory[product_id]=business.inventory.get(product_id,0)+quantity
        self.emit("business.stock_received","supplier_delivery",(),{"business_id":business_id,"product_id":product_id,"quantity":quantity,"unit_cost_cents":unit_cost_cents,"transaction_id":tx.transaction_id})
        return tx
    def sell_product(self,business_id,customer_id,product_id,quantity=1):
        business=self._business(business_id); customer=self._person(customer_id)
        if not self.is_business_open(business_id): raise ValueError("business is closed")
        if product_id not in self.products: raise ValueError("unknown product")
        if not isinstance(quantity,int) or isinstance(quantity,bool) or quantity<=0: raise ValueError("sale quantity must be a positive integer")
        available=business.inventory.get(product_id,0)
        if available<quantity: raise ValueError("insufficient stock")
        if self.inventory_weight_grams(customer_id)+quantity*self.products[product_id].weight_grams>customer.carry_capacity_grams:
            raise ValueError("customer carry capacity would be exceeded")
        if product_id not in business.prices: raise ValueError("product has no selling price")
        total=business.prices[product_id]*quantity
        tx=self.transfer(customer_id,f"business:{business_id}",total,f"retail-sale:{business_id}:{product_id}:{quantity}")
        business.inventory[product_id]=available-quantity
        customer.inventory[product_id]=customer.inventory.get(product_id,0)+quantity
        self.emit("business.sale_completed","customer_purchase",(customer_id,),{"business_id":business_id,"product_id":product_id,"quantity":quantity,"total_cents":total,"transaction_id":tx.transaction_id})
        self._maybe_auto_restock(business,product_id)
        return tx
    def add_storage_container(self,container):
        if not isinstance(container,StorageContainer): raise ValueError("invalid or duplicate storage container")
        container.__post_init__()
        if container.container_id in self.containers:
            raise ValueError("invalid or duplicate storage container")
        if container.building_id not in self.buildings or container.owner_id not in self.people:
            raise ValueError("storage container requires an existing building and owner")
        if any(pid not in self.people for pid in container.granted_person_ids):
            raise ValueError("storage grant references unknown person")
        if any(pid not in self.products for pid in container.inventory):
            raise ValueError("storage inventory references unknown product")
        weight=sum(q*self.products[pid].weight_grams for pid,q in container.inventory.items())
        if weight>container.capacity_grams: raise ValueError("initial storage contents exceed capacity")
        self.containers[container.container_id]=container
        self.emit("storage.container_created","container_placed",(container.owner_id,),
                  {"container_id":container.container_id,"building_id":container.building_id,"capacity_grams":container.capacity_grams})
        return container
    def _container(self,container_id):
        if container_id not in self.containers: raise ValueError(f"unknown storage container: {container_id}")
        container=self.containers[container_id]
        container.__post_init__()
        return container
    def _check_container_access(self,container,person_id):
        self._person(person_id)
        allowed=(person_id==container.owner_id or container.access_level=="public" or
                 (container.access_level=="restricted" and person_id in container.granted_person_ids))
        if not allowed: raise ValueError("person does not have access to this container")
    def _check_container_location(self,container,person_id):
        person=self._person(person_id)
        node=self.route_nodes.get(person.location_id) if person.location_id is not None else None
        if node is None or node.building_id != container.building_id:
            raise ValueError("person must be at the container building")
    def container_weight_grams(self,container_id):
        container=self._container(container_id)
        return sum(q*self.products[pid].weight_grams for pid,q in container.inventory.items())
    def set_container_access(self,owner_id,container_id,access_level):
        container=self._container(container_id)
        if container.owner_id!=owner_id: raise ValueError("only the container owner can change access")
        if access_level not in ("public","private","restricted"): raise ValueError("invalid storage access level")
        old=container.access_level; container.access_level=access_level
        self.emit("storage.access_changed","container_access_decision",(owner_id,),{"container_id":container_id,"from":old,"to":access_level})
    def grant_container_access(self,owner_id,container_id,person_id):
        container=self._container(container_id)
        if container.owner_id!=owner_id: raise ValueError("only the container owner can grant access")
        self._person(person_id)
        if person_id not in container.granted_person_ids: container.granted_person_ids.append(person_id)
        self.emit("storage.access_granted","container_access_grant",(owner_id,person_id),{"container_id":container_id})
    def revoke_container_access(self,owner_id,container_id,person_id):
        container=self._container(container_id)
        if container.owner_id!=owner_id: raise ValueError("only the container owner can revoke access")
        if person_id in container.granted_person_ids: container.granted_person_ids.remove(person_id)
        self.emit("storage.access_revoked","container_access_revocation",(owner_id,person_id),{"container_id":container_id})
    def store_product(self,person_id,container_id,product_id,quantity=1):
        person=self._person(person_id); container=self._container(container_id)
        self._check_container_access(container,person_id)
        self._check_container_location(container,person_id)
        if product_id not in self.products: raise ValueError("unknown product")
        if not isinstance(quantity,int) or isinstance(quantity,bool) or quantity<=0: raise ValueError("storage quantity must be positive")
        if person.inventory.get(product_id,0)<quantity: raise ValueError("person does not own enough of this product")
        new_weight=self.container_weight_grams(container_id)+quantity*self.products[product_id].weight_grams
        if new_weight>container.capacity_grams: raise ValueError("storage container capacity would be exceeded")
        person.inventory[product_id]-=quantity
        container.inventory[product_id]=container.inventory.get(product_id,0)+quantity
        self.emit("storage.product_stored","personal_storage",(person_id,),{"container_id":container_id,"product_id":product_id,"quantity":quantity})
        return container.inventory[product_id]
    def take_product(self,person_id,container_id,product_id,quantity=1):
        person=self._person(person_id); container=self._container(container_id)
        self._check_container_access(container,person_id)
        self._check_container_location(container,person_id)
        if product_id not in self.products: raise ValueError("unknown product")
        if not isinstance(quantity,int) or isinstance(quantity,bool) or quantity<=0: raise ValueError("storage quantity must be positive")
        if container.inventory.get(product_id,0)<quantity: raise ValueError("container does not hold enough of this product")
        new_weight=self.inventory_weight_grams(person_id)+quantity*self.products[product_id].weight_grams
        if new_weight>person.carry_capacity_grams: raise ValueError("person carry capacity would be exceeded")
        container.inventory[product_id]-=quantity
        person.inventory[product_id]=person.inventory.get(product_id,0)+quantity
        self.emit("storage.product_retrieved","personal_storage",(person_id,),{"container_id":container_id,"product_id":product_id,"quantity":quantity})
        return person.inventory[product_id]
    def inventory_weight_grams(self,person_id):
        person=self._person(person_id)
        return sum(quantity*self.products[product_id].weight_grams for product_id,quantity in person.inventory.items())
    def transfer_product(self,sender_id,receiver_id,product_id,quantity=1):
        sender=self._person(sender_id); receiver=self._person(receiver_id)
        if sender_id==receiver_id: raise ValueError("sender and receiver must be different people")
        if product_id not in self.products: raise ValueError("unknown product")
        if not isinstance(quantity,int) or isinstance(quantity,bool) or quantity<=0: raise ValueError("transfer quantity must be a positive integer")
        if sender.inventory.get(product_id,0)<quantity: raise ValueError("sender does not own enough of this product")
        weight=self.inventory_weight_grams(receiver_id)+quantity*self.products[product_id].weight_grams
        if weight>receiver.carry_capacity_grams: raise ValueError("receiver carry capacity would be exceeded")
        sender.inventory[product_id]-=quantity
        receiver.inventory[product_id]=receiver.inventory.get(product_id,0)+quantity
        self.emit("inventory.product_transferred","person_to_person_item_transfer",(sender_id,receiver_id),
                  {"product_id":product_id,"quantity":quantity,"weight_grams":quantity*self.products[product_id].weight_grams})
        return receiver.inventory[product_id]
    def consume_product(self,person_id,product_id,quantity=1):
        person=self._person(person_id)
        if product_id not in self.products: raise ValueError("unknown product")
        if not isinstance(quantity,int) or isinstance(quantity,bool) or quantity<=0: raise ValueError("consumption quantity must be a positive integer")
        available=person.inventory.get(product_id,0)
        if available<quantity: raise ValueError("person does not have enough of this product")
        person.inventory[product_id]=available-quantity
        product=self.products[product_id]
        for need,relief in product.need_relief.items():
            if relief: self.satisfy_need(person_id,need,relief*quantity,"product_consumed")
        self.emit("inventory.product_consumed","item_consumption",(person_id,),
                  {"product_id":product_id,"quantity":quantity,"remaining":person.inventory[product_id],
                   "need_relief":product.need_relief})
        return person.inventory[product_id]
    def set_business_status(self,business_id,status,reason="owner_or_management_decision"):
        business=self._business(business_id)
        if status not in ("active","suspended","insolvent","closed"): raise ValueError("invalid business status")
        if business.status=="closed" and status!="closed": raise ValueError("closed businesses cannot be reopened in place")
        if status=="active" and business.cash_cents<business.daily_operating_cost_cents: raise ValueError("business lacks funds to resume operations")
        old=business.status; business.status=status
        self.emit("business.status_changed","business_status_decision",(),{"business_id":business_id,"from":old,"to":status,"reason":reason})
        return business
    def _utility_account_for(self,building_id,utility_type):
        for account in self.utility_accounts.values(): account.__post_init__()
        matches=[x for x in self.utility_accounts.values() if x.building_id==building_id and x.utility_type==utility_type]
        if len(matches)!=1: raise ValueError("building needs exactly one matching utility meter")
        return matches[0]
    def add_appliance(self,appliance):
        if not isinstance(appliance,Appliance): raise ValueError("invalid or duplicate appliance")
        appliance.__post_init__()
        if appliance.appliance_id in self.appliances:
            raise ValueError("invalid or duplicate appliance")
        if appliance.building_id not in self.buildings or appliance.owner_id not in self.people:
            raise ValueError("appliance requires an existing building and owner")
        for utility_type in appliance.utility_usage_milliunits_per_hour:
            account=self._utility_account_for(appliance.building_id,utility_type)
            if appliance.is_on and account.status=="disconnected": raise ValueError("appliance utility is disconnected")
        self.appliances[appliance.appliance_id]=appliance
        self.emit("household.appliance_added","appliance_placement",(appliance.owner_id,),
                  {"appliance_id":appliance.appliance_id,"building_id":appliance.building_id,"is_on":appliance.is_on})
        return appliance
    def set_appliance_state(self,appliance_id,is_on):
        if appliance_id not in self.appliances: raise ValueError("unknown appliance")
        if not isinstance(is_on,bool): raise ValueError("appliance state must be boolean")
        appliance=self.appliances[appliance_id]
        appliance.__post_init__()
        if is_on:
            for utility_type in appliance.utility_usage_milliunits_per_hour:
                if self._utility_account_for(appliance.building_id,utility_type).status=="disconnected":
                    raise ValueError("appliance utility is disconnected")
        old=appliance.is_on; appliance.is_on=is_on
        self.emit("household.appliance_state_changed","appliance_control",(appliance.owner_id,),
                  {"appliance_id":appliance_id,"from":old,"to":is_on})
    def _tick_appliances(self):
        for appliance in sorted(self.appliances.values(),key=lambda x:x.appliance_id):
            appliance.__post_init__()
            if not appliance.is_on: continue
            for utility_type,rate in appliance.utility_usage_milliunits_per_hour.items():
                account=self._utility_account_for(appliance.building_id,utility_type)
                if account.status=="disconnected": continue
                accumulated=appliance.usage_remainders.get(utility_type,0)+rate
                consumed,remainder=divmod(accumulated,60)
                appliance.usage_remainders[utility_type]=remainder
                account.usage_milliunits+=consumed
    def create_household(self,household_id,name,building_id,member_ids,organizer_id):
        if household_id in self.households: raise ValueError("duplicate household ID")
        if building_id not in self.buildings or self.buildings[building_id].building_type!="residential":
            raise ValueError("households require an existing residential building")
        if not member_ids or len(set(member_ids))!=len(member_ids) or organizer_id not in member_ids:
            raise ValueError("household membership or organizer is invalid")
        for person_id in member_ids:
            person=self._person(person_id)
            if person.household_id: raise ValueError("person already belongs to a household")
            if person.home_id and person.home_id!=building_id: raise ValueError("household member lives in a different building")
        building=self.buildings[building_id]
        new_occupants=sum(1 for pid in member_ids if self.people[pid].home_id is None)
        if len(building.occupants)+new_occupants>building.capacity: raise ValueError("residential capacity exceeded")
        for person_id in member_ids:
            if self.people[person_id].home_id is None: self.assign_home(person_id,building_id)
        household=Household(household_id,name,building_id,organizer_id,list(member_ids),created_at=self.clock.isoformat())
        self.households[household_id]=household
        for person_id in member_ids: self.people[person_id].household_id=household_id
        self.emit("household.created","household_formation",tuple(member_ids),{"household_id":household_id,"building_id":building_id,"organizer_id":organizer_id})
        return household
    def add_household_member(self,actor_id,household_id,person_id):
        if household_id not in self.households: raise ValueError("unknown household")
        household=self.households[household_id]
        household.__post_init__()
        if household.organizer_id!=actor_id: raise ValueError("only the household organizer can add members")
        person=self._person(person_id)
        if person.household_id: raise ValueError("person already belongs to a household")
        if person.home_id and person.home_id!=household.building_id: raise ValueError("person lives in a different building")
        building=self.buildings[household.building_id]
        if person.home_id is None and len(building.occupants)>=building.capacity: raise ValueError("residential capacity exceeded")
        if person.home_id is None: self.assign_home(person_id,household.building_id)
        household.member_ids.append(person_id); person.household_id=household_id
        self.emit("household.member_added","household_membership_change",(actor_id,person_id),{"household_id":household_id})
    def remove_household_member(self,actor_id,household_id,person_id):
        if household_id not in self.households: raise ValueError("unknown household")
        household=self.households[household_id]
        household.__post_init__()
        if household.organizer_id!=actor_id: raise ValueError("only the household organizer can remove members")
        if person_id==household.organizer_id: raise ValueError("transfer organizer role before removing the organizer")
        if person_id not in household.member_ids: raise ValueError("person is not a household member")
        household.member_ids.remove(person_id); self.people[person_id].household_id=None
        self.emit("household.member_removed","household_membership_change",(actor_id,person_id),{"household_id":household_id})
    def set_household_organizer(self,actor_id,household_id,new_organizer_id):
        if household_id not in self.households: raise ValueError("unknown household")
        household=self.households[household_id]
        household.__post_init__()
        if household.organizer_id!=actor_id or new_organizer_id not in household.member_ids:
            raise ValueError("only the current organizer can transfer the role to a member")
        old=household.organizer_id; household.organizer_id=new_organizer_id
        self.emit("household.organizer_changed","household_governance",(old,new_organizer_id),{"household_id":household_id})
    def contribute_to_household(self,person_id,household_id,amount_cents):
        if household_id in self.households: self.households[household_id].__post_init__()
        if household_id not in self.households or person_id not in self.households[household_id].member_ids:
            raise ValueError("only household members can contribute")
        return self.transfer(person_id,f"household:{household_id}",amount_cents,f"household-contribution:{household_id}")
    def withdraw_from_household(self,actor_id,household_id,amount_cents):
        if household_id in self.households: self.households[household_id].__post_init__()
        if household_id not in self.households or self.households[household_id].organizer_id!=actor_id:
            raise ValueError("only the household organizer can withdraw shared funds")
        return self.transfer(f"household:{household_id}",actor_id,amount_cents,f"household-withdrawal:{household_id}")
    def pay_household_expense(self,member_id,household_id,payee_account,amount_cents,reason="shared_household_expense"):
        if household_id in self.households: self.households[household_id].__post_init__()
        if household_id not in self.households or member_id not in self.households[household_id].member_ids:
            raise ValueError("only household members can authorize shared expenses")
        return self.transfer(f"household:{household_id}",payee_account,amount_cents,reason)
    def add_utility_account(self,account):
        if not isinstance(account,UtilityAccount): raise ValueError("invalid or duplicate utility account")
        account.__post_init__()
        if account.account_id in self.utility_accounts:
            raise ValueError("invalid or duplicate utility account")
        if account.building_id not in self.buildings: raise ValueError("utility account requires an existing building")
        self._account_balance(account.provider_account); self._account_balance(account.responsible_account)
        if account.last_billed_month is None: account.last_billed_month=self.clock.strftime("%Y-%m")
        self.utility_accounts[account.account_id]=account
        self.emit("housing.utility_account_created","utility_service_activation",(),{"account_id":account.account_id,"building_id":account.building_id,"utility_type":account.utility_type})
        return account
    def record_utility_usage(self,account_id,usage_milliunits):
        if account_id not in self.utility_accounts: raise ValueError("unknown utility account")
        account=self.utility_accounts[account_id]
        account.__post_init__()
        if account.status=="disconnected": raise ValueError("utility service is disconnected")
        if not isinstance(usage_milliunits,int) or isinstance(usage_milliunits,bool) or usage_milliunits<=0:
            raise ValueError("utility usage must be a positive integer in milliunits")
        account.usage_milliunits+=usage_milliunits
        self.emit("housing.utility_usage_recorded","meter_reading",(),{"account_id":account_id,"usage_milliunits":usage_milliunits,"total_usage_milliunits":account.usage_milliunits})
        return account.usage_milliunits
    def settle_utility_bills(self):
        settled=[]; month=self.clock.strftime("%Y-%m")
        for account in sorted(self.utility_accounts.values(),key=lambda x:x.account_id):
            account.__post_init__()
            if account.status=="disconnected" or account.last_billed_month==month: continue
            account.last_billed_month=month
            current_bill=account.usage_milliunits*account.rate_cents_per_unit//1000
            account.usage_milliunits=0
            due=account.arrears_cents+current_bill
            if due==0:
                account.status="active"
                continue
            if self._account_balance(account.responsible_account)>=due:
                tx=self.transfer(account.responsible_account,account.provider_account,due,f"utility-bill:{account.account_id}:{month}")
                account.arrears_cents=0; account.unpaid_periods=0; account.status="active"
                self.emit("housing.utility_bill_paid","monthly_utility_settlement",(),{"account_id":account.account_id,"month":month,"amount_cents":due,"transaction_id":tx.transaction_id})
                settled.append(tx)
            else:
                account.arrears_cents=due; account.unpaid_periods+=1
                account.status="disconnected" if account.unpaid_periods>=3 else "arrears"
                self.emit("housing.utility_bill_missed","utility_payment_default",(),{"account_id":account.account_id,"month":month,"amount_due_cents":due,"arrears_cents":account.arrears_cents,"unpaid_periods":account.unpaid_periods,"status":account.status})
        return settled
    def pay_utility_arrears(self,account_id,amount_cents,payer_account=None):
        if account_id not in self.utility_accounts: raise ValueError("unknown utility account")
        account=self.utility_accounts[account_id]; account.__post_init__()
        payer=payer_account or account.responsible_account
        if not isinstance(amount_cents,int) or isinstance(amount_cents,bool) or amount_cents<=0 or amount_cents>account.arrears_cents:
            raise ValueError("invalid utility arrears payment")
        tx=self.transfer(payer,account.provider_account,amount_cents,f"utility-arrears:{account_id}")
        account.arrears_cents-=amount_cents
        if account.arrears_cents==0:
            account.status="active"; account.unpaid_periods=0
            self.emit("housing.utility_reconnected","utility_arrears_cleared",(),{"account_id":account_id})
        else:
            account.status="arrears"
            self.emit("housing.utility_arrears_reduced","utility_arrears_payment",(),{"account_id":account_id,"remaining_cents":account.arrears_cents})
        return tx
    def create_lease(self,building_id,tenant_id,landlord_account,monthly_rent_cents,deposit_cents=0):
        tenant=self._person(tenant_id)
        if building_id not in self.buildings: raise ValueError("unknown rental building")
        building=self.buildings[building_id]
        if building.building_type!="residential": raise ValueError("leases require a residential building")
        if tenant.home_id and tenant.home_id!=building_id: raise ValueError("tenant already has a different home")
        if any(x.tenant_id==tenant_id and x.status!="terminated" for x in self.leases.values()):
            raise ValueError("tenant already has an active lease")
        if not isinstance(monthly_rent_cents,int) or isinstance(monthly_rent_cents,bool) or monthly_rent_cents<=0:
            raise ValueError("monthly rent must be positive integer cents")
        if not isinstance(deposit_cents,int) or isinstance(deposit_cents,bool) or deposit_cents<0:
            raise ValueError("deposit must be non-negative integer cents")
        self._account_balance(landlord_account)
        if landlord_account==tenant_id: raise ValueError("tenant cannot be their own landlord account")
        if tenant.home_id is None and len(building.occupants)>=building.capacity: raise ValueError("no residential capacity")
        if deposit_cents: self.transfer(tenant_id,landlord_account,deposit_cents,f"lease-deposit:{building_id}")
        if tenant.home_id is None: self.assign_home(tenant_id,building_id)
        self._lease_counter+=1
        lease=Lease(f"lease-{self._lease_counter:06d}",building_id,tenant_id,landlord_account,
                    monthly_rent_cents,deposit_cents,self.clock.date().isoformat(),self.clock.strftime("%Y-%m"))
        self.leases[lease.lease_id]=lease
        self.emit("housing.lease_created","rental_agreement",(tenant_id,),
                  {"lease_id":lease.lease_id,"building_id":building_id,"landlord_account":landlord_account,
                   "monthly_rent_cents":monthly_rent_cents,"deposit_cents":deposit_cents})
        return lease
    def settle_monthly_rent(self):
        settled=[]; month=self.clock.strftime("%Y-%m")
        for lease in sorted(self.leases.values(),key=lambda x:x.lease_id):
            lease.__post_init__()
            if lease.status in ("defaulted","terminated") or lease.last_settled_month==month: continue
            lease.last_settled_month=month
            tenant=self.people[lease.tenant_id]
            if tenant.money_cents>=lease.monthly_rent_cents:
                tx=self.transfer(lease.tenant_id,lease.landlord_account,lease.monthly_rent_cents,f"monthly-rent:{lease.lease_id}:{month}")
                if lease.arrears_cents==0: lease.status="active"
                self.emit("housing.rent_paid","monthly_rent_settlement",(lease.tenant_id,),
                          {"lease_id":lease.lease_id,"month":month,"amount_cents":lease.monthly_rent_cents,"transaction_id":tx.transaction_id})
                settled.append(tx)
            else:
                lease.arrears_cents+=lease.monthly_rent_cents
                lease.unpaid_periods+=1
                lease.status="defaulted" if lease.unpaid_periods>=3 else "arrears"
                self.emit("housing.rent_missed","rent_payment_default",(lease.tenant_id,),
                          {"lease_id":lease.lease_id,"month":month,"required_cents":lease.monthly_rent_cents,
                           "available_cents":tenant.money_cents,"arrears_cents":lease.arrears_cents,
                           "unpaid_periods":lease.unpaid_periods,"status":lease.status})
        return settled
    def pay_lease_arrears(self,lease_id,amount_cents):
        if lease_id not in self.leases: raise ValueError("unknown lease")
        lease=self.leases[lease_id]
        if lease.status=="terminated" or not isinstance(amount_cents,int) or isinstance(amount_cents,bool) or amount_cents<=0 or amount_cents>lease.arrears_cents:
            raise ValueError("invalid lease arrears payment")
        tx=self.transfer(lease.tenant_id,lease.landlord_account,amount_cents,f"lease-arrears:{lease_id}")
        lease.arrears_cents-=amount_cents
        if lease.arrears_cents==0:
            lease.status="active"; lease.unpaid_periods=0
            self.emit("housing.arrears_cleared","rent_arrears_repaid",(lease.tenant_id,),{"lease_id":lease_id})
        else:
            lease.status="arrears"
            self.emit("housing.arrears_reduced","rent_arrears_repayment",(lease.tenant_id,),{"lease_id":lease_id,"remaining_cents":lease.arrears_cents})
        return tx
    def settle_business_day(self):
        settled=[]; day=self.clock.date().isoformat()
        for business in sorted(self.businesses.values(),key=lambda x:x.business_id):
            business.__post_init__()
            if business.last_settlement_date==day: continue
            business.last_settlement_date=day
            if business.status!="active" or business.daily_operating_cost_cents==0: continue
            cost=business.daily_operating_cost_cents
            if business.cash_cents<cost:
                old=business.status; business.status="insolvent"
                self.emit("business.insolvent","operating_cost_default",(),{"business_id":business.business_id,"required_cents":cost,"available_cents":business.cash_cents,"from":old})
                continue
            tx=self.transfer(f"business:{business.business_id}","treasury",cost,f"daily-operating-cost:{business.business_id}:{day}")
            self.emit("business.daily_cost_paid","daily_business_settlement",(),{"business_id":business.business_id,"amount_cents":cost,"transaction_id":tx.transaction_id})
            settled.append(tx)
        return settled
    def add_service(self,service):
        if not isinstance(service,Service):
            raise ValueError("invalid or duplicate service")
        service.__post_init__()
        if service.service_id in self.services:
            raise ValueError("invalid or duplicate service")
        if any(pid not in self.products for pid in service.materials):
            raise ValueError("service references unknown material")
        self.services[service.service_id]=service
        self.emit("economy.service_added","service_catalog_management",(),{"service_id":service.service_id,"category":service.category})
        return service
    def offer_service(self,business_id,service_id,price_cents):
        business=self._business(business_id)
        if business.status!="active": raise ValueError("business is not active")
        if service_id not in self.services or not isinstance(price_cents,int) or isinstance(price_cents,bool) or price_cents<=0:
            raise ValueError("invalid service or price")
        business.service_prices[service_id]=price_cents
        self.emit("business.service_offered","service_catalogue_update",(),{"business_id":business_id,"service_id":service_id,"price_cents":price_cents})
    def book_service(self,business_id,customer_id,service_id):
        business=self._business(business_id); self._person(customer_id)
        if not self.is_business_open(business_id): raise ValueError("business is closed")
        if service_id not in business.service_prices or service_id not in self.services:
            raise ValueError("service is not offered by this business")
        queued=sum(1 for order in self.service_orders.values() if order.business_id==business_id and order.status in ("queued","in_progress"))
        if queued>=business.service_queue_capacity: raise ValueError("business service queue is full")
        price=business.service_prices[service_id]
        tx=self.transfer(customer_id,f"business:{business_id}",price,f"service-booking:{business_id}:{service_id}")
        self._service_order_counter+=1
        order=ServiceOrder(f"service-order-{self._service_order_counter:06d}",service_id,business_id,customer_id,price,
                           created_at=self.clock.isoformat(),payment_transaction_id=tx.transaction_id)
        self.service_orders[order.order_id]=order
        self.emit("business.service_booked","customer_service_booking",(customer_id,),
                  {"order_id":order.order_id,"business_id":business_id,"service_id":service_id,"price_cents":price})
        return order
    def _service_order(self,order_id):
        if order_id not in self.service_orders: raise ValueError(f"unknown service order: {order_id}")
        order=self.service_orders[order_id]
        order.__post_init__()
        return order
    def assign_service_order(self,order_id,worker_id):
        order=self._service_order(order_id); worker=self._person(worker_id)
        self.services[order.service_id].__post_init__()
        if order.status!="queued": raise ValueError("only queued service orders can be assigned")
        business=self._business(order.business_id); service=self.services[order.service_id]
        if business.status!="active": raise ValueError("service provider is not active")
        if not self.is_business_open(order.business_id): raise ValueError("business is closed")
        active_orders=[x for x in self.service_orders.values() if x.business_id==business.business_id and x.status=="in_progress"]
        if len(active_orders)>=business.service_capacity: raise ValueError("business has no free service capacity")
        if any(x.assigned_worker_id==worker_id for x in active_orders): raise ValueError("worker is already assigned to an active service")
        job=self.jobs.get(worker.job_id) if worker.job_id else None
        if job is None or job.business_id!=business.business_id:
            raise ValueError("worker is not employed by this service provider")
        if service.required_skill and worker.skills.get(service.required_skill,0)<service.minimum_skill:
            raise ValueError("worker lacks the required service qualification")
        for product_id,quantity in service.materials.items():
            if business.inventory.get(product_id,0)<quantity:
                raise ValueError("insufficient service materials")
        for product_id,quantity in service.materials.items():
            business.inventory[product_id]-=quantity
        order.assigned_worker_id=worker_id; order.status="in_progress"
        self.emit("business.service_started","service_work_started",(worker_id,order.customer_id),
                  {"order_id":order_id,"business_id":business.business_id,"service_id":service.service_id})
        return order
    def service_queue(self,business_id):
        self._business(business_id)
        return sorted((x for x in self.service_orders.values() if x.business_id==business_id and x.status=="queued"),
                      key=lambda x:(x.created_at,x.order_id))
    def assign_next_service_order(self,business_id):
        business=self._business(business_id)
        if not self.is_business_open(business_id): return None
        active=[x for x in self.service_orders.values() if x.business_id==business_id and x.status=="in_progress"]
        if len(active)>=business.service_capacity: return None
        queue=self.service_queue(business_id)
        if not queue: return None
        order=queue[0]; service=self.services[order.service_id]
        for worker in sorted(self.people.values(),key=lambda x:x.person_id):
            job=self.jobs.get(worker.job_id) if worker.job_id else None
            if job is None or job.business_id!=business_id: continue
            if any(x.assigned_worker_id==worker.person_id for x in active): continue
            if service.required_skill and worker.skills.get(service.required_skill,0)<service.minimum_skill: continue
            if any(business.inventory.get(pid,0)<quantity for pid,quantity in service.materials.items()): return None
            return self.assign_service_order(order.order_id,worker.person_id)
        return None
    def advance_service_order(self,order_id,minutes):
        order=self._service_order(order_id); service=self.services[order.service_id]
        service.__post_init__()
        if order.status!="in_progress": raise ValueError("only active service orders can progress")
        if not isinstance(minutes,int) or isinstance(minutes,bool) or minutes<=0 or order.elapsed_minutes+minutes>service.duration_minutes:
            raise ValueError("service progress must be positive and cannot exceed its duration")
        self.advance(minutes)
        order.elapsed_minutes+=minutes
        if order.elapsed_minutes==service.duration_minutes:
            order.status="completed"
            self.emit("business.service_completed","service_delivered",(order.assigned_worker_id,order.customer_id),
                      {"order_id":order_id,"business_id":order.business_id,"service_id":order.service_id,
                       "elapsed_minutes":order.elapsed_minutes,"payment_transaction_id":order.payment_transaction_id})
        else:
            self.emit("business.service_progressed","service_work_performed",(order.assigned_worker_id,order.customer_id),
                      {"order_id":order_id,"minutes":minutes,"elapsed_minutes":order.elapsed_minutes,
                       "duration_minutes":service.duration_minutes})
        return order
    def cancel_service_order(self,order_id,reason="customer_or_business_cancellation"):
        order=self._service_order(order_id)
        if order.status!="queued": raise ValueError("only queued service orders can be cancelled")
        if order.refund_transaction_id: raise ValueError("service order has already been refunded")
        tx=self.transfer(f"business:{order.business_id}",order.customer_id,order.price_cents,f"service-refund:{order_id}")
        order.refund_transaction_id=tx.transaction_id; order.status="cancelled"
        self.emit("business.service_cancelled","service_booking_cancelled",(order.customer_id,),
                  {"order_id":order_id,"reason":reason,"refund_transaction_id":tx.transaction_id})
        return tx
    def hire(self,pid,jid):
        p=self._person(pid)
        if jid not in self.jobs: raise ValueError("unknown job")
        j=self.jobs[jid]
        j.__post_init__()
        if j.business_id and j.business_id not in self.businesses: raise ValueError("unknown employer business")
        if j.business_id and self.businesses[j.business_id].status!="active": raise ValueError("employer business is unavailable")
        if j.required_skill and p.skills.get(j.required_skill,0)<j.minimum_skill: raise ValueError("qualification not met")
        if p.job_id and p.job_id in self.jobs and pid in self.jobs[p.job_id].active_workers: self.jobs[p.job_id].active_workers.remove(pid)
        p.job_id=jid
        if pid not in j.active_workers: j.active_workers.append(pid)
        self.emit("employment.hired","employment_agreement",(pid,),{"job_id":jid})
    def set_need(self,pid,need,value,cause="player_or_npc_action"):
        p=self._person(pid)
        if need not in NEEDS or not isinstance(value,int) or isinstance(value,bool) or not 0<=value<=100:
            raise ValueError("invalid need or value")
        old=p.needs[need]; p.needs[need]=value
        if need=="energy": p.energy=100-value
        if old!=value: self.emit("needs.changed",cause,(pid,),{"need":need,"from":old,"to":value})
    def adjust_needs(self,pid,changes,cause="player_activity"):
        """Atomically apply signed deltas to one person's existing need model."""
        person=self._person(pid)
        if not isinstance(changes,dict) or not changes:
            raise ValueError("changes must be a non-empty object")
        for need,delta in changes.items():
            if need not in NEEDS or not isinstance(delta,int) or isinstance(delta,bool):
                raise ValueError("each need change must use a known need and integer delta")
        updated={}
        for need,delta in changes.items():
            value=max(0,min(100,person.needs[need]+delta))
            self.set_need(pid,need,value,cause)
            updated[need]=value
        return updated

    def satisfy_need(self,pid,need,amount,cause="need_satisfied"):
        if not isinstance(amount,int) or isinstance(amount,bool) or amount<0:
            raise ValueError("amount must be a non-negative integer")
        p=self._person(pid)
        if need not in NEEDS: raise ValueError("unknown need")
        self.set_need(pid,need,max(0,p.needs[need]-amount),cause)
    def age_years(self,person_id):
        person=self._person(person_id); born=date.fromisoformat(person.birth_date); today=self.clock.date()
        return today.year-born.year-((today.month,today.day)<(born.month,born.day))
    @staticmethod
    def life_stage_for_age(age):
        if age<0: raise ValueError("age cannot be negative")
        if age<2: return "infant"
        if age<13: return "child"
        if age<18: return "teen"
        if age<65: return "adult"
        return "elder"
    def _update_life_stages(self):
        for person in sorted(self.people.values(),key=lambda x:x.person_id):
            age=self.age_years(person.person_id)
            if age<0: raise ValueError("person birth date is in the future")
            stage=self.life_stage_for_age(age)
            if stage!=person.life_stage:
                old=person.life_stage; person.life_stage=stage
                self.emit("life_stage.changed","birthday_or_aging",(person.person_id,),{"from":old,"to":stage,"age_years":age})
    def add_family_link(self,source_person_id,target_person_id,relation_type):
        source=self._person(source_person_id); target=self._person(target_person_id)
        if source_person_id==target_person_id: raise ValueError("family link requires two people")
        allowed={"parent","guardian","adoptive_parent","step_parent","sibling","partner","spouse","chosen_family","caregiver","dependent","extended_relative"}
        if relation_type not in allowed: raise ValueError("unsupported family relation type")
        source_age=self.age_years(source_person_id); target_age=self.age_years(target_person_id)
        if source_age<0 or target_age<0: raise ValueError("birth date cannot be in the future")
        if relation_type in ("partner","spouse") and (source_age<18 or target_age<18):
            raise ValueError("partner and spouse links require both people to be adults")
        if relation_type in ("parent","adoptive_parent","step_parent") and source_age<target_age+16:
            raise ValueError("parent link requires an age difference of at least 16 years")
        if relation_type=="guardian" and source_age<18: raise ValueError("guardian must be an adult")
        self._family_link_counter+=1
        link=FamilyLink(f"family-link-{self._family_link_counter:06d}",source_person_id,target_person_id,relation_type,self.clock.isoformat())
        self.family_links[link.link_id]=link
        self.emit("family.link_created","family_relationship_change",(source_person_id,target_person_id),
                  {"link_id":link.link_id,"relation_type":relation_type})
        return link
    def remove_family_link(self,actor_person_id,link_id):
        self._person(actor_person_id)
        if link_id not in self.family_links: raise ValueError("unknown family link")
        link=self.family_links[link_id]
        link.__post_init__()
        if actor_person_id not in (link.source_person_id,link.target_person_id): raise ValueError("only a participant can end this family link")
        if not link.active: return False
        link.active=False
        self.emit("family.link_ended","family_relationship_change",(link.source_person_id,link.target_person_id),
                  {"link_id":link_id,"relation_type":link.relation_type})
        return True
    def get_family_links(self,person_id,active_only=True):
        self._person(person_id)
        for link in self.family_links.values(): link.__post_init__()
        return [link for link in self.family_links.values() if person_id in (link.source_person_id,link.target_person_id) and (link.active or not active_only)]
    def request_consent(self,requester_id,recipient_id,interaction_type="affection",channel="in_person"):
        requester=self._person(requester_id); recipient=self._person(recipient_id)
        if requester_id==recipient_id: raise ValueError("consent request requires two different people")
        if self.age_years(requester_id)<18 or self.age_years(recipient_id)<18:
            raise ValueError("consent-based intimate interactions are restricted to adults")
        if interaction_type not in ("affection","kiss","intimate_contact") or channel not in ("in_person","phone","online"):
            raise ValueError("unsupported consent interaction or channel")
        if interaction_type in ("kiss","intimate_contact") and channel!="in_person":
            raise ValueError("physical affection requires an in-person context")
        if channel=="in_person" and (requester.location_id is None or requester.location_id!=recipient.location_id):
            raise ValueError("in-person consent requires co-location")
        self._consent_counter+=1
        request=ConsentRequest(f"consent-{self._consent_counter:06d}",requester_id,recipient_id,interaction_type,channel,
                               self.clock.isoformat(),(self.clock+timedelta(minutes=30)).isoformat())
        self.consent_requests[request.request_id]=request
        self.emit("consent.requested","consent_request",(requester_id,recipient_id),
                  {"request_id":request.request_id,"interaction_type":interaction_type,"channel":channel,"expires_at":request.expires_at})
        return request
    def respond_to_consent(self,recipient_id,request_id,accepted):
        self._person(recipient_id)
        if not isinstance(accepted,bool): raise ValueError("consent response must be boolean")
        if request_id not in self.consent_requests: raise ValueError("unknown consent request")
        request=self.consent_requests[request_id]
        request.__post_init__()
        if request.recipient_id!=recipient_id: raise ValueError("only the recipient can respond to consent")
        if request.status!="pending": raise ValueError("consent request is no longer pending")
        if self.clock>=datetime.fromisoformat(request.expires_at):
            request.status="expired"
            self.emit("consent.expired","consent_timeout",(request.requester_id,request.recipient_id),{"request_id":request_id})
            raise ValueError("consent request has expired")
        request.status="accepted" if accepted else "declined"
        self.emit("consent.responded","consent_response",(request.requester_id,request.recipient_id),
                  {"request_id":request_id,"accepted":accepted})
        return request.status
    def withdraw_consent(self,person_id,request_id):
        self._person(person_id)
        if request_id not in self.consent_requests: raise ValueError("unknown consent request")
        request=self.consent_requests[request_id]
        request.__post_init__()
        if person_id not in (request.requester_id,request.recipient_id): raise ValueError("only a participant can withdraw consent")
        if request.status not in ("pending","accepted"): raise ValueError("consent can no longer be withdrawn")
        request.status="withdrawn"
        self.emit("consent.withdrawn","consent_withdrawal",(request.requester_id,request.recipient_id),{"request_id":request_id,"by":person_id})
        return request.status
    def complete_consensual_interaction(self,requester_id,request_id):
        self._person(requester_id)
        if request_id not in self.consent_requests: raise ValueError("unknown consent request")
        request=self.consent_requests[request_id]
        request.__post_init__()
        if request.requester_id!=requester_id or request.status!="accepted":
            raise ValueError("an accepted request from this requester is required")
        if self.clock>=datetime.fromisoformat(request.expires_at):
            request.status="expired"
            self.emit("consent.expired","consent_timeout",(request.requester_id,request.recipient_id),{"request_id":request_id})
            raise ValueError("consent request has expired")
        if self.age_years(request.requester_id)<18 or self.age_years(request.recipient_id)<18:
            raise ValueError("both participants must remain adults")
        if request.channel=="in_person":
            if self.people[request.requester_id].location_id is None or self.people[request.requester_id].location_id!=self.people[request.recipient_id].location_id:
                raise ValueError("participants are no longer co-located")
        request.status="completed"
        self.set_relationship(request.requester_id,request.recipient_id,"affection",
                              min(100,self.relationship_value(request.requester_id,request.recipient_id,"affection")+5))
        self.set_relationship(request.recipient_id,request.requester_id,"affection",
                              min(100,self.relationship_value(request.recipient_id,request.requester_id,"affection")+3))
        self.emit("consent.interaction_completed","mutual_consent",(request.requester_id,request.recipient_id),
                  {"request_id":request_id,"interaction_type":request.interaction_type,"channel":request.channel})
        return request.status
    def _expire_consent_requests(self):
        for request in sorted(self.consent_requests.values(),key=lambda x:x.request_id):
            if request.status in ("pending","accepted") and self.clock>=datetime.fromisoformat(request.expires_at):
                request.status="expired"
                self.emit("consent.expired","consent_timeout",(request.requester_id,request.recipient_id),{"request_id":request.request_id})
    def relationship_value(self,source_id,target_id,dimension,default=None):
        self._person(source_id); self._person(target_id)
        if source_id==target_id: raise ValueError("self relationships are not supported")
        baseline={"trust":50,"respect":50,"familiarity":0,"affection":0,"romance":0,"rivalry":0}
        return self.relationships.get((source_id,target_id,dimension),baseline.get(dimension,0) if default is None else default)
    def _adjust_need(self,person_id,need,delta,cause):
        if need not in NEEDS or not isinstance(delta,int) or isinstance(delta,bool): raise ValueError("invalid need adjustment")
        person=self._person(person_id); old=person.needs[need]
        person.needs[need]=max(0,min(100,old+delta))
        if need=="energy": person.energy=100-person.needs["energy"]
        self.emit("needs.adjusted",cause,(person_id,),{"need":need,"from":old,"to":person.needs[need]})
        return person.needs[need]
    def social_interaction_options(self,actor_id,target_id,channel="in_person"):
        actor=self._person(actor_id); target=self._person(target_id)
        if actor_id==target_id: raise ValueError("social interaction requires two different people")
        if channel not in ("in_person","phone","online"): raise ValueError("unsupported social channel")
        co_located=(actor.location_id is not None and actor.location_id==target.location_id)
        trust=self.relationship_value(target_id,actor_id,"trust")
        options=[]
        for action_id,action in SOCIAL_ACTIONS.items():
            reason=None
            if channel=="in_person" and not co_located:
                reason="not_colocated"
            elif trust<action["threshold"]:
                reason="trust_required"
            options.append({
                "action_id":action_id,
                "required_trust":action["threshold"],
                "current_target_trust":trust,
                "available":reason is None,
                "reason":reason,
            })
        return {
            "actor_id":actor_id,"target_id":target_id,"channel":channel,
            "co_located":co_located,"options":options,
        }

    def social_interaction(self,actor_id,target_id,action_id,channel="in_person"):
        actor=self._person(actor_id); target=self._person(target_id)
        if actor_id==target_id: raise ValueError("social interaction requires two different people")
        if channel not in ("in_person","phone","online"): raise ValueError("unsupported social channel")
        if channel=="in_person" and (actor.location_id is None or actor.location_id!=target.location_id):
            raise ValueError("in-person interaction requires both people at the same location")
        if action_id not in SOCIAL_ACTIONS: raise ValueError("unknown social action")
        action=SOCIAL_ACTIONS[action_id]
        trust=self.relationship_value(target_id,actor_id,"trust")
        accepted=trust>=action["threshold"]
        actor_deltas=action["actor"] if accepted else {}
        target_deltas=action["target"] if accepted else {"trust":-1}
        for dimension,delta in actor_deltas.items():
            value=max(0,min(100,self.relationship_value(actor_id,target_id,dimension)+delta))
            self.set_relationship(actor_id,target_id,dimension,value)
        for dimension,delta in target_deltas.items():
            value=max(0,min(100,self.relationship_value(target_id,actor_id,dimension)+delta))
            self.set_relationship(target_id,actor_id,dimension,value)
        if accepted and action["social"]:
            self.satisfy_need(actor_id,"social",action["social"],"social_interaction")
            self.satisfy_need(target_id,"social",action["social"],"social_interaction")
        stress_delta=action["stress"] if accepted else (2 if action_id=="ask_favor" else 1)
        if stress_delta:
            self._adjust_need(actor_id,"stress",stress_delta,"social_interaction")
            self._adjust_need(target_id,"stress",stress_delta,"social_interaction")
        reason=None if accepted else "trust_required"
        event=self.emit("social.interaction_resolved","social_interaction",(actor_id,target_id),
                        {"action_id":action_id,"channel":channel,"accepted":accepted,
                         "reason":reason,"target_trust_before":trust,"threshold":action["threshold"],
                         "actor_deltas":actor_deltas,"target_deltas":target_deltas})
        return {"accepted":accepted,"event_id":event.event_id,"action_id":action_id,"channel":channel,
                "reason":reason,"target_trust_before":trust,"required_trust":action["threshold"]}
    def set_relationship(self,a,b,dimension,value):
        self._person(a); self._person(b)
        if (a==b or not isinstance(dimension,str) or not dimension.strip()
                or not isinstance(value,int) or isinstance(value,bool) or not 0<=value<=100):
            raise ValueError("invalid relationship")
        self.relationships[(a,b,dimension)]=value
        self.emit("relationship.changed","social_interaction",(a,b),{"from":a,"to":b,"dimension":dimension,"value":value})
    def _account_balance(self,account_id):
        if account_id in self.people: return self.people[account_id].money_cents
        if account_id.startswith("business:"): return self._business(account_id.split(":",1)[1]).cash_cents
        if account_id.startswith("household:"):
            household_id=account_id.split(":",1)[1]
            if household_id not in self.households: raise ValueError(f"unknown household: {household_id}")
            return self.households[household_id].shared_money_cents
        if account_id=="treasury": return self.treasury_cents
        raise ValueError(f"unknown financial account: {account_id}")
    def _change_account_balance(self,account_id,delta):
        current=self._account_balance(account_id)
        if current+delta<0: raise ValueError("insufficient funds")
        if account_id in self.people: self.people[account_id].money_cents=current+delta
        elif account_id.startswith("business:"): self._business(account_id.split(":",1)[1]).cash_cents=current+delta
        elif account_id.startswith("household:"): self.households[account_id.split(":",1)[1]].shared_money_cents=current+delta
        else: self.treasury_cents=current+delta
    def transfer(self,payer,payee,amount,reason):
        if payer==payee or not isinstance(amount,int) or isinstance(amount,bool) or amount<=0 or not isinstance(reason,str) or not reason.strip():
            raise ValueError("invalid transaction")
        payer_balance=self._account_balance(payer); self._account_balance(payee)
        if payer_balance<amount: raise ValueError("insufficient funds")
        self._change_account_balance(payer,-amount); self._change_account_balance(payee,amount)
        self._transaction_counter+=1
        tx=Transaction(f"txn-{self._transaction_counter:06d}",payer,payee,amount,reason,self.clock.isoformat())
        self.transactions.append(tx)
        participants=tuple(x for x in (payer,payee) if x in self.people)
        self.emit("economy.transfer","ledger_transaction",participants,{"transaction_id":tx.transaction_id,"amount_cents":amount,"reason":reason,"payer_account":payer,"payee_account":payee})
        return tx
    def complete_work_shift(self,pid,hours=1):
        p=self._person(pid)
        if hours<=0 or not p.job_id or p.job_id not in self.jobs: raise ValueError("active job and positive hours required")
        j=self.jobs[p.job_id]
        if j.business_id: payer=f"business:{j.business_id}"
        else:
            payer=f"employer:{j.job_id}"
            if payer not in self.people: self.add_person(Person(payer,j.employer,money_cents=10**12))
        tx=self.transfer(payer,pid,j.wage_cents_per_hour*hours,f"wages:{j.job_id}:{hours}h")
        self.emit("employment.shift_completed","work_performed",(pid,),{"job_id":j.job_id,"hours":hours,"wage_cents":tx.amount_cents})
        p.skills["work_experience"]=min(100,p.skills.get("work_experience",0)+hours)
        return tx

    def create_work_task(self,pid,jid,planned_minutes):
        p=self._person(pid)
        if jid not in self.jobs: raise ValueError("unknown job")
        job=self.jobs[jid]; job.__post_init__()
        if p.job_id!=jid: raise ValueError("person is not employed in this job")
        if not isinstance(planned_minutes,int) or isinstance(planned_minutes,bool) or planned_minutes<=0: raise ValueError("planned duration must be positive")
        if self.jobs[jid].wage_cents_per_hour<=0: raise ValueError("paid work tasks require a positive hourly wage")
        job=self.jobs[jid]
        if job.required_skill and p.skills.get(job.required_skill,0)<job.minimum_skill:
            raise ValueError("qualification not met")
        self._work_task_counter+=1
        task=WorkTask(f"work-{self._work_task_counter:06d}",pid,jid,planned_minutes,job.wage_cents_per_hour,
                      created_at=self.clock.isoformat(),updated_at=self.clock.isoformat())
        self.work_tasks[task.task_id]=task
        self.emit("employment.task_offered","employer_offer",(pid,),{"task_id":task.task_id,"job_id":jid,"planned_minutes":planned_minutes})
        return task
    def _work_task(self,task_id):
        if task_id not in self.work_tasks: raise ValueError(f"unknown work task: {task_id}")
        task=self.work_tasks[task_id]
        task.__post_init__()
        if task.job_id not in self.jobs: raise ValueError("work task references unknown job")
        self.jobs[task.job_id].__post_init__()
        return task
    def _set_work_task_status(self,task,status,cause):
        old=task.status; task.status=status; task.updated_at=self.clock.isoformat()
        self.emit("employment.task_status_changed",cause,(task.person_id,),
                  {"task_id":task.task_id,"from":old,"to":status,"elapsed_minutes":task.elapsed_minutes})
        return task
    def accept_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status!="offered": raise ValueError("only offered tasks can be accepted")
        return self._set_work_task_status(task,"accepted","worker_acceptance")
    def prepare_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status!="accepted": raise ValueError("only accepted tasks can enter preparation")
        return self._set_work_task_status(task,"preparing","work_preparation")
    def start_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status not in ("accepted","preparing"): raise ValueError("task is not ready to start")
        return self._set_work_task_status(task,"in_progress","work_started")
    def advance_work_task(self,task_id,minutes):
        task=self._work_task(task_id)
        if task.status!="in_progress": raise ValueError("only active tasks can progress")
        if minutes<=0 or task.elapsed_minutes+minutes>task.planned_minutes:
            raise ValueError("progress must be positive and cannot exceed planned duration")
        task.elapsed_minutes+=minutes; task.updated_at=self.clock.isoformat()
        self.advance(minutes)
        task.updated_at=self.clock.isoformat()
        self.emit("employment.task_progressed","work_performed",(task.person_id,),
                  {"task_id":task.task_id,"minutes":minutes,"elapsed_minutes":task.elapsed_minutes,
                   "planned_minutes":task.planned_minutes})
        return task
    def pause_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status!="in_progress": raise ValueError("only active tasks can be paused")
        return self._set_work_task_status(task,"paused","worker_pause")
    def resume_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status!="paused": raise ValueError("only paused tasks can be resumed")
        return self._set_work_task_status(task,"in_progress","worker_resume")
    def submit_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status!="in_progress" or task.elapsed_minutes!=task.planned_minutes:
            raise ValueError("task must be active and its planned work completed before submission")
        return self._set_work_task_status(task,"submitted","work_submission")
    def complete_work_task(self,task_id):
        task=self._work_task(task_id)
        if task.status=="completed":
            for tx in self.transactions:
                if tx.transaction_id==task.payment_transaction_id: return tx
            raise ValueError("completed task is missing its payment record")
        if task.status!="submitted": raise ValueError("only submitted tasks can be completed")
        job=self.jobs[task.job_id]
        if job.business_id: payer=f"business:{job.business_id}"
        else:
            payer=f"employer:{job.job_id}"
            if payer not in self.people: self.add_person(Person(payer,job.employer,money_cents=10**12))
        amount=max(1,task.wage_cents_per_hour*task.elapsed_minutes//60)
        tx=self.transfer(payer,task.person_id,amount,f"work-task:{task.task_id}")
        task.payment_transaction_id=tx.transaction_id
        p=self.people[task.person_id]
        p.skills["work_experience"]=min(100,p.skills.get("work_experience",0)+max(1,task.elapsed_minutes//60))
        if job.required_skill:
            p.skills[job.required_skill]=min(100,p.skills.get(job.required_skill,0)+max(1,task.elapsed_minutes//60))
        self._set_work_task_status(task,"completed","work_approved")
        self.emit("employment.task_paid","work_task_payment",(task.person_id,),
                  {"task_id":task.task_id,"transaction_id":tx.transaction_id,"amount_cents":amount})
        return tx
    def fail_work_task(self,task_id,reason):
        task=self._work_task(task_id)
        if task.status in ("completed","failed","cancelled") or not reason.strip():
            raise ValueError("task cannot fail from its current state or failure reason is empty")
        self._set_work_task_status(task,"failed","work_failure")
        self.emit("employment.task_failed","work_failure",(task.person_id,),{"task_id":task.task_id,"reason":reason})
        return task
    def cancel_work_task(self,task_id,reason="worker_or_employer_cancellation"):
        task=self._work_task(task_id)
        if task.status in ("completed","failed","cancelled"): raise ValueError("terminal task cannot be cancelled")
        self._set_work_task_status(task,"cancelled",reason)
        return task

    def _finish_scheduled_journey(self,p,journey):
        p.location_id=journey["destination_id"]
        p.active_journey=None
        key=journey["schedule_key"]
        if key not in p.completed_schedule_keys: p.completed_schedule_keys.append(key)
        self.emit("transport.journey_completed","scheduled_commute",(p.person_id,),
                  {"from":journey["origin_id"],"to":journey["destination_id"],"mode":journey["mode"],
                   "minutes":journey["total_minutes"],"schedule_key":key,"arrival_at":self.clock.isoformat(),
                   "transit_line_ids":journey.get("transit_line_ids",[])})
        self.emit("npc.schedule_action","scheduled_commitment",(p.person_id,),
                  {"activity":journey["activity"],"time":self.clock.strftime("%H:%M"),
                   "schedule_index":journey["schedule_index"],"location_id":p.location_id,"arrived":True})
        task_id=journey.get("work_task_id")
        if task_id:
            task=self.work_tasks.get(task_id)
            if task is None or task.person_id!=p.person_id:
                self.emit("employment.scheduled_start_failed","missing_or_foreign_task",(p.person_id,),
                          {"task_id":task_id,"schedule_key":key})
            elif task.status in ("accepted","preparing"):
                self.start_work_task(task_id)
            else:
                self.emit("employment.scheduled_start_failed","task_not_ready",(p.person_id,),
                          {"task_id":task_id,"status":task.status,"schedule_key":key})
    def _tick_scheduled_journeys(self):
        for p in sorted(self.people.values(),key=lambda x:x.person_id):
            journey=p.active_journey
            if journey is None: continue
            journey["remaining_minutes"]-=1
            if journey["remaining_minutes"]<=0:
                self._finish_scheduled_journey(p,journey)
    def _miss_scheduled_arrival(self,p,item,index,key,reason):
        if key in p.completed_schedule_keys: return
        p.completed_schedule_keys.append(key)
        self.emit("npc.schedule_missed","commute_or_schedule_failure",(p.person_id,),
                  {"activity":item.get("activity","unspecified"),"schedule_index":index,
                   "destination_id":item.get("destination_id"),"reason":reason,
                   "arrival_time":item.get("arrival_time")})
    def _begin_scheduled_journey(self,p,item,index,key,route):
        if p.active_journey is not None or p.current_activity is not None or p.active_vehicle_id is not None:
            self._miss_scheduled_arrival(p,item,index,key,"person_already_occupied")
            return
        journey={"schedule_key":key,"schedule_index":index,"origin_id":p.location_id,
                 "destination_id":item["destination_id"],"mode":item.get("travel_mode","walk"),
                 "total_minutes":route["minutes"],"remaining_minutes":route["minutes"],
                 "activity":item.get("activity","commute"),"work_task_id":item.get("work_task_id")}
        p.active_journey=journey
        self.emit("transport.journey_started","scheduled_commute",(p.person_id,),
                  {"from":p.location_id,"to":item["destination_id"],"mode":journey["mode"],
                   "minutes":route["minutes"],"schedule_key":key})
        if route["minutes"]==0: self._finish_scheduled_journey(p,journey)
    def _begin_scheduled_transit_journey(self,p,item,index,key,plan=None):
        if p.active_journey is not None or p.current_activity is not None or p.active_vehicle_id is not None:
            self._miss_scheduled_arrival(p,item,index,key,"person_already_occupied")
            return
        if plan is None:
            try: plan=self.plan_transit_journey(p.person_id,item["destination_id"])
            except ValueError:
                self._miss_scheduled_arrival(p,item,index,key,"transit_route_unavailable")
                return
        if p.money_cents<plan["fare_cents"]:
            self._miss_scheduled_arrival(p,item,index,key,"insufficient_transit_fare")
            return
        transactions=[]
        for leg_index,leg in enumerate(plan["legs"]):
            if leg["leg_type"]=="transit" and leg["fare_cents"]:
                transactions.append(self.transfer(p.person_id,leg["operator_account"],leg["fare_cents"],
                    f"scheduled-transit:{p.person_id}:{leg['line_id']}:{leg_index}:{self.clock.isoformat()}"))
        journey={"schedule_key":key,"schedule_index":index,"origin_id":p.location_id,
            "destination_id":item["destination_id"],"mode":"transit",
            "total_minutes":plan["total_minutes"],"remaining_minutes":plan["total_minutes"],
            "activity":item.get("activity","commute"),"work_task_id":item.get("work_task_id"),
            "transit_line_ids":plan["line_ids"],"transit_fare_cents":plan["fare_cents"],
            "transit_transaction_ids":[tx.transaction_id for tx in transactions],"transit_plan":plan}
        p.active_journey=journey
        self.emit("transport.journey_started","scheduled_public_transport",(p.person_id,),
            {"from":p.location_id,"to":item["destination_id"],"mode":"transit",
             "minutes":plan["total_minutes"],"line_ids":plan["line_ids"],
             "fare_cents":plan["fare_cents"],"schedule_key":key})
        if plan["total_minutes"]==0: self._finish_scheduled_journey(p,journey)
    def _latest_transit_departure(self,p,destination_id,arrival_deadline):
        original_clock=self.clock
        low=original_clock
        high=arrival_deadline
        best=None
        while low<=high:
            span_minutes=int((high-low).total_seconds()//60)
            candidate=low+timedelta(minutes=span_minutes//2)
            self.clock=candidate
            try:
                plan=self.plan_transit_journey(p.person_id,destination_id)
                feasible=datetime.fromisoformat(plan["arrival_at"])<=arrival_deadline
            except ValueError:
                plan=None
                feasible=False
            finally:
                self.clock=original_clock
            if feasible:
                best=(candidate,plan)
                low=candidate+timedelta(minutes=1)
            else:
                high=candidate-timedelta(minutes=1)
        return best
    def run_due_schedule(self):
        self._tick_scheduled_journeys()
        due=[]; now=self.clock.strftime("%H:%M"); day=self.clock.date().isoformat()
        for p in sorted(self.people.values(),key=lambda x:x.person_id):
            for i,item in enumerate(p.schedule):
                key=f"{day}:{i}"
                if key in p.completed_schedule_keys: continue
                if item.get("arrival_time") is None:
                    if item.get("time")==now:
                        if item.get("travel_mode")=="transit" and item.get("destination_id"):
                            self._begin_scheduled_transit_journey(p,item,i,key)
                        else:
                            p.completed_schedule_keys.append(key)
                            due.append(self.emit("npc.schedule_action","scheduled_commitment",(p.person_id,),
                                {"activity":item.get("activity","unspecified"),"time":now,"schedule_index":i}))
                    continue
                arrival_text=item.get("arrival_time")
                destination=item.get("destination_id")
                if not isinstance(arrival_text,str) or not destination:
                    if item.get("time")==now: self._miss_scheduled_arrival(p,item,i,key,"invalid_arrival_schedule")
                    continue
                try: arrival_clock=datetime.strptime(arrival_text,"%H:%M").time()
                except ValueError:
                    if item.get("time")==now: self._miss_scheduled_arrival(p,item,i,key,"invalid_arrival_time")
                    continue
                arrival_at=datetime.combine(self.clock.date(),arrival_clock,tzinfo=self.clock.tzinfo)
                if self.clock>arrival_at:
                    self._miss_scheduled_arrival(p,item,i,key,"arrival_deadline_passed")
                    continue
                if item.get("travel_mode")=="transit":
                    feasible=self._latest_transit_departure(p,destination,arrival_at)
                    if feasible is None:
                        if self.clock>=arrival_at: self._miss_scheduled_arrival(p,item,i,key,"no_transit_arrival_feasible")
                    elif self.clock==feasible[0]:
                        self._begin_scheduled_transit_journey(p,item,i,key,feasible[1])
                    elif self.clock>feasible[0]:
                        self._miss_scheduled_arrival(p,item,i,key,"transit_departure_window_missed")
                    continue
                if p.active_journey is not None:
                    if self.clock>=arrival_at: self._miss_scheduled_arrival(p,item,i,key,"already_on_another_journey")
                    continue
                if p.location_id is None:
                    if self.clock>=arrival_at: self._miss_scheduled_arrival(p,item,i,key,"person_has_no_location")
                    continue
                mode=item.get("travel_mode","walk")
                try: route=self.find_route(p.location_id,destination,mode)
                except ValueError:
                    if self.clock>=arrival_at: self._miss_scheduled_arrival(p,item,i,key,"no_route_for_mode")
                    continue
                departure_at=arrival_at-timedelta(minutes=route["minutes"])
                if self.clock==departure_at: self._begin_scheduled_journey(p,item,i,key,route)
                elif self.clock>departure_at: self._miss_scheduled_arrival(p,item,i,key,"departure_window_missed")
        return due
    def _hourly_needs_update(self):
        for p in sorted(self.people.values(),key=lambda x:x.person_id):
            delta={"hunger":2,"thirst":3,"hygiene":1,"energy":2,"stress":1,"social":1}
            activity=(p.current_activity.get("activity_id","") if p.current_activity is not None else next((x.get("activity","") for x in p.schedule if x.get("time")==self.clock.strftime("%H:%M")),""))
            if activity in ("sleep","rest"): delta["energy"]=-12; delta["stress"]=-4
            for need,d in delta.items():
                value=max(0,min(100,p.needs[need]+d))
                if value!=p.needs[need]:
                    old=p.needs[need]; p.needs[need]=value
                    if need=="energy": p.energy=100-value
                    self.emit("needs.changed","hourly_world_simulation",(p.person_id,),{"need":need,"from":old,"to":value})
    def _person_is_at_home(self,person):
        if not person.home_id: return False
        if person.location_id is None: return True
        node=self.route_nodes.get(person.location_id)
        return bool(node and node.building_id==person.home_id)
    def start_activity(self,person_id,activity_id,duration_minutes,need_relief=None,product_id=None,target_person_id=None):
        person=self._person(person_id)
        if person.current_activity is not None or person.active_journey is not None or person.active_vehicle_id is not None:
            raise ValueError("person is already occupied or travelling")
        if any(task.person_id==person_id and task.status=="in_progress" for task in self.work_tasks.values()):
            raise ValueError("person cannot start a personal activity during active work")
        if not isinstance(activity_id,str) or not activity_id.strip() or not isinstance(duration_minutes,int) or isinstance(duration_minutes,bool) or duration_minutes<=0:
            raise ValueError("invalid activity definition")
        relief=need_relief or {}
        if any(need not in NEEDS or not isinstance(value,int) or isinstance(value,bool) or value<0 for need,value in relief.items()):
            raise ValueError("invalid activity need relief")
        if activity_id in ("sleep","shower","rest") and not self._person_is_at_home(person):
            raise ValueError("activity requires the person to be at home")
        if product_id is not None and (product_id not in self.products or person.inventory.get(product_id,0)<1):
            raise ValueError("activity requires an owned product")
        if activity_id=="socialize":
            if target_person_id is None or target_person_id==person_id:
                raise ValueError("social activity requires a different household member")
            target=self._person(target_person_id)
            if not person.household_id or person.household_id!=target.household_id:
                raise ValueError("social activity requires a member of the same household")
            if person.location_id is None or person.location_id!=target.location_id:
                raise ValueError("social activity requires people to be co-located")
        elif target_person_id is not None:
            self._person(target_person_id)
        person.current_activity={"activity_id":activity_id,"duration_minutes":duration_minutes,
            "remaining_minutes":duration_minutes,"started_at":self.clock.isoformat(),
            "need_relief":dict(relief),"product_id":product_id,"target_person_id":target_person_id}
        self.emit("npc.activity_started","autonomous_activity",(person_id,)+( (target_person_id,) if target_person_id else ()),
                  {"activity_id":activity_id,"duration_minutes":duration_minutes,"product_id":product_id})
        return person.current_activity
    def _tick_autonomous_activities(self):
        for person in sorted(self.people.values(),key=lambda x:x.person_id):
            activity=person.current_activity
            if activity is None: continue
            activity["remaining_minutes"]-=1
            if activity["remaining_minutes"]>0: continue
            activity_id=activity["activity_id"]; product_id=activity.get("product_id")
            if product_id:
                self.consume_product(person.person_id,product_id,1)
            else:
                for need,relief in activity.get("need_relief",{}).items():
                    if relief: self.satisfy_need(person.person_id,need,relief,"autonomous_activity")
            target=activity.get("target_person_id")
            person.current_activity=None
            self.emit("npc.activity_completed","autonomous_activity",(person.person_id,)+((target,) if target else ()),
                      {"activity_id":activity_id,"product_id":product_id})
    def interrupt_activity(self,person_id,reason):
        """Stop an active personal activity and record why it was interrupted.

        The activity's unconsumed product and unapplied need relief are retained
        in the returned detached record; a later planner call may choose a new
        activity from the person's current needs and world state.
        """
        person=self._person(person_id)
        if not isinstance(reason,str) or not reason.strip() or len(reason.strip())>128:
            raise ValueError("activity interruption reason must contain 1-128 characters")
        activity=person.current_activity
        if activity is None:
            raise ValueError("person has no active personal activity to interrupt")
        interrupted=dict(activity)
        interrupted["need_relief"]=dict(activity.get("need_relief",{}))
        target=activity.get("target_person_id")
        person.current_activity=None
        self.emit("npc.activity_interrupted","activity_interruption",
                  (person_id,)+((target,) if target else ()),
                  {"activity_id":activity["activity_id"],"reason":reason.strip(),
                   "elapsed_minutes":activity["duration_minutes"]-activity["remaining_minutes"],
                   "remaining_minutes":activity["remaining_minutes"],
                   "product_id":activity.get("product_id")})
        return interrupted
    def explain_autonomous_activity(self,person_id):
        """Return a detached, deterministic explanation of the current need plan."""
        person=self._person(person_id)
        if person.current_activity is not None:
            return {"person_id":person_id,"status":"blocked","reason":"activity_in_progress","selected":None,"candidates":[]}
        if person.active_journey is not None:
            return {"person_id":person_id,"status":"blocked","reason":"journey_in_progress","selected":None,"candidates":[]}
        if person.active_vehicle_id is not None:
            return {"person_id":person_id,"status":"blocked","reason":"vehicle_in_use","selected":None,"candidates":[]}
        if any(task.person_id==person_id and task.status=="in_progress" for task in self.work_tasks.values()):
            return {"person_id":person_id,"status":"blocked","reason":"work_in_progress","selected":None,"candidates":[]}
        candidates=[]
        def add(priority,activity_id,available,reason,duration,need_relief=None,product_id=None,target_person_id=None):
            candidates.append({"priority":priority,"activity_id":activity_id,"available":available,"reason":reason,
                               "duration_minutes":duration,"need_relief":dict(need_relief or {}),
                               "product_id":product_id,"target_person_id":target_person_id})
        if person.needs["hunger"]<70:
            add(1,"eat",False,"need_below_threshold",5)
        else:
            options=[(product.need_relief.get("hunger",0),pid) for pid,product in self.products.items()
                     if person.inventory.get(pid,0)>0 and product.need_relief.get("hunger",0)>0]
            if options:
                _,pid=max(options,key=lambda item:(item[0],item[1]))
                add(1,"eat",True,"owned_food_available",5,product_id=pid)
            else: add(1,"eat",False,"no_owned_food",5)
        if person.needs["thirst"]<70:
            add(2,"drink",False,"need_below_threshold",3)
        else:
            options=[(product.need_relief.get("thirst",0),pid) for pid,product in self.products.items()
                     if person.inventory.get(pid,0)>0 and product.need_relief.get("thirst",0)>0]
            if options:
                _,pid=max(options,key=lambda item:(item[0],item[1]))
                add(2,"drink",True,"owned_drink_available",3,product_id=pid)
            else: add(2,"drink",False,"no_owned_drink",3)
        at_home=self._person_is_at_home(person)
        if person.needs["hygiene"]<70:
            add(3,"shower",False,"need_below_threshold",10,{"hygiene":50})
        elif not at_home: add(3,"shower",False,"not_at_home",10,{"hygiene":50})
        else: add(3,"shower",True,"need_and_home_requirements_met",10,{"hygiene":50})
        if person.needs["energy"]<80:
            add(4,"sleep",False,"need_below_threshold",120,{"energy":60,"stress":10})
        elif not at_home: add(4,"sleep",False,"not_at_home",120,{"energy":60,"stress":10})
        else: add(4,"sleep",True,"need_and_home_requirements_met",120,{"energy":60,"stress":10})
        if person.needs["social"]<80:
            add(5,"socialize",False,"need_below_threshold",15,{"social":25,"stress":5})
        else:
            target=next((other.person_id for other in sorted(self.people.values(),key=lambda item:item.person_id)
                         if other.person_id!=person_id and person.household_id
                         and person.household_id==other.household_id
                         and person.location_id is not None and person.location_id==other.location_id),None)
            if target is None: add(5,"socialize",False,"no_colocated_household_member",15,{"social":25,"stress":5})
            else: add(5,"socialize",True,"colocated_household_member_available",15,{"social":25,"stress":5},target_person_id=target)
        if person.needs["energy"]<60:
            add(6,"rest",False,"need_below_threshold",30,{"energy":20,"stress":5})
        elif not at_home: add(6,"rest",False,"not_at_home",30,{"energy":20,"stress":5})
        else: add(6,"rest",True,"need_and_home_requirements_met",30,{"energy":20,"stress":5})
        selected=next((candidate for candidate in candidates if candidate["available"]),None)
        return {"person_id":person_id,"status":"ready" if selected else "no_action",
                "reason":None if selected else "no_available_candidate",
                "selected":None if selected is None else dict(selected),
                "candidates":[dict(candidate) for candidate in candidates]}

    def plan_autonomous_activity(self,person_id):
        selected=self.explain_autonomous_activity(person_id)["selected"]
        if selected is None: return None
        return self.start_activity(person_id,selected["activity_id"],selected["duration_minutes"],
                                   selected["need_relief"],selected["product_id"],selected["target_person_id"])
    def plan_autonomous_activities(self):
        started=[]
        for person in sorted(self.people.values(),key=lambda x:x.person_id):
            activity=self.plan_autonomous_activity(person.person_id)
            if activity is not None: started.append(person.person_id)
        return started
    def advance(self,minutes):
        if minutes<0: raise ValueError("world time cannot move backwards")
        for _ in range(minutes):
            self.clock+=timedelta(minutes=1)
            self._process_route_closures()
            self._process_transit_line_closures()
            if self.clock.hour==0 and self.clock.minute==0: self._update_life_stages()
            self._tick_appliances()
            self._tick_autonomous_activities()
            self._expire_consent_requests()
            if self.clock.minute%15==0: self.plan_autonomous_activities()
            self._process_weather_forecasts()
            self._process_restock_deliveries()
            if self.clock.minute==0: self._hourly_needs_update()
            if self.clock.hour==0 and self.clock.minute==0: self.settle_business_day()
            if self.clock.day==1 and self.clock.hour==0 and self.clock.minute==0:
                self.settle_monthly_rent()
                self.settle_utility_bills()
            self.run_due_schedule()
        if minutes: self.emit("world.time_advanced","clock_tick",(),{"minutes":minutes})
    def snapshot(self):
        return {"schema_version":self.SCHEMA_VERSION,"clock":self.clock.isoformat(),
          "people":{k:asdict(v) for k,v in sorted(self.people.items())},
          "buildings":{k:asdict(v) for k,v in sorted(self.buildings.items())},
          "containers":{k:asdict(v) for k,v in sorted(self.containers.items())},
          "leases":{k:asdict(v) for k,v in sorted(self.leases.items())},
          "households":{k:asdict(v) for k,v in sorted(self.households.items())},
          "family_links":{k:asdict(v) for k,v in sorted(self.family_links.items())},
          "consent_requests":{k:asdict(v) for k,v in sorted(self.consent_requests.items())},
          "legal_incidents":{k:asdict(v) for k,v in sorted(self.legal_incidents.items())},
          "vehicles":{k:asdict(v) for k,v in sorted(self.vehicles.items())},
          "utility_accounts":{k:asdict(v) for k,v in sorted(self.utility_accounts.items())},
          "appliances":{k:asdict(v) for k,v in sorted(self.appliances.items())},
          "jobs":{k:asdict(v) for k,v in sorted(self.jobs.items())},
          "products":{k:asdict(v) for k,v in sorted(self.products.items())},
          "businesses":{k:asdict(v) for k,v in sorted(self.businesses.items())},
          "services":{k:asdict(v) for k,v in sorted(self.services.items())},
          "service_orders":{k:asdict(v) for k,v in sorted(self.service_orders.items())},
          "restock_orders":{k:asdict(v) for k,v in sorted(self.restock_orders.items())},
          "treasury_cents":self.treasury_cents,"interactables":{k:asdict(v) for k,v in sorted(self.interactables.items())},"route_nodes":{k:asdict(v) for k,v in sorted(self.route_nodes.items())},"route_edges":{k:asdict(v) for k,v in sorted(self.route_edges.items())},
          "transit_lines":{k:asdict(v) for k,v in sorted(self.transit_lines.items())},
          "transit_passes":{k:asdict(v) for k,v in sorted(self.transit_passes.items())}, 
          "weather":{k:asdict(v) for k,v in sorted(self.weather.items())},
          "weather_forecasts":[asdict(v) for v in self.weather_forecasts],
          "work_tasks":{k:asdict(v) for k,v in sorted(self.work_tasks.items())},
          "events":[asdict(x) for x in self.events],"transactions":[asdict(x) for x in self.transactions],
          "relationships":[{"from":a,"to":b,"dimension":d,"value":v} for (a,b,d),v in sorted(self.relationships.items())],
          "counters":{"event":self._event_counter,"transaction":self._transaction_counter,"work_task":self._work_task_counter,"service_order":self._service_order_counter,"restock_order":self._restock_order_counter,"lease":self._lease_counter,"family_link":self._family_link_counter,"consent":self._consent_counter,"legal_incident":self._legal_incident_counter}}
    def to_json(self): return json.dumps(self.snapshot(),ensure_ascii=False,sort_keys=True,indent=2)
    @classmethod
    def from_json(cls,source):
        d=json.loads(source)
        if d.get("schema_version")==2:
            d["schema_version"]=3; d["work_tasks"]={}; d.setdefault("counters",{})["work_task"]=0
        if d.get("schema_version")==3: d["schema_version"]=4
        if d.get("schema_version")==4: d["schema_version"]=5
        if d.get("schema_version")==5: d["schema_version"]=6
        if d.get("schema_version")==6:
            d["schema_version"]=7; d.setdefault("products",{}); d.setdefault("businesses",{}); d.setdefault("treasury_cents",0)
        if d.get("schema_version")==7:
            d["schema_version"]=8; d.setdefault("services",{}); d.setdefault("service_orders",{}); d.setdefault("counters",{}).setdefault("service_order",0)
        if d.get("schema_version")==8: d["schema_version"]=9
        if d.get("schema_version")==9:
            d["schema_version"]=10; d.setdefault("restock_orders",{}); d.setdefault("counters",{}).setdefault("restock_order",0)
        if d.get("schema_version")==10: d["schema_version"]=11
        if d.get("schema_version")==11: d["schema_version"]=12
        if d.get("schema_version")==12:
            d["schema_version"]=13; d.setdefault("containers",{})
        if d.get("schema_version")==13:
            d["schema_version"]=14; d.setdefault("leases",{}); d.setdefault("counters",{}).setdefault("lease",0)
        if d.get("schema_version")==14:
            d["schema_version"]=15; d.setdefault("utility_accounts",{})
        if d.get("schema_version")==15:
            d["schema_version"]=16; d.setdefault("appliances",{})
        if d.get("schema_version")==16:
            d["schema_version"]=17; d.setdefault("households",{})
        if d.get("schema_version")==17: d["schema_version"]=18
        if d.get("schema_version")==18:
            d["schema_version"]=19; d.setdefault("family_links",{}); d.setdefault("counters",{}).setdefault("family_link",0)
        if d.get("schema_version")==19:
            d["schema_version"]=20; d.setdefault("consent_requests",{}); d.setdefault("counters",{}).setdefault("consent",0)
        if d.get("schema_version")==20:
            d["schema_version"]=21; d.setdefault("legal_incidents",{}); d.setdefault("counters",{}).setdefault("legal_incident",0)
        if d.get("schema_version")==21:
            d["schema_version"]=22; d.setdefault("vehicles",{})
        if d.get("schema_version")==22: d["schema_version"]=23
        if d.get("schema_version")==23: d["schema_version"]=24
        if d.get("schema_version")==24: d["schema_version"]=25
        if d.get("schema_version")==25:
            d["schema_version"]=26; d.setdefault("transit_lines",{})
        if d.get("schema_version")==26: d["schema_version"]=27
        if d.get("schema_version")==27:
            d["schema_version"]=28; d.setdefault("transit_passes",{})
        if d.get("schema_version")!=cls.SCHEMA_VERSION: raise ValueError("unsupported snapshot schema")
        w=cls(datetime.fromisoformat(d["clock"]))
        w.people={k:Person(**v) for k,v in d["people"].items()}
        w.buildings={k:Building(**v) for k,v in d.get("buildings",{}).items()}
        w.containers={k:StorageContainer(**v) for k,v in d.get("containers",{}).items()}
        w.leases={k:Lease(**v) for k,v in d.get("leases",{}).items()}
        w.households={k:Household(**v) for k,v in d.get("households",{}).items()}
        w.family_links={k:FamilyLink(**v) for k,v in d.get("family_links",{}).items()}
        w.consent_requests={k:ConsentRequest(**v) for k,v in d.get("consent_requests",{}).items()}
        w.legal_incidents={k:LegalIncident(**v) for k,v in d.get("legal_incidents",{}).items()}
        w.vehicles={k:Vehicle(**v) for k,v in d.get("vehicles",{}).items()}
        w.utility_accounts={k:UtilityAccount(**v) for k,v in d.get("utility_accounts",{}).items()}
        w.appliances={k:Appliance(**v) for k,v in d.get("appliances",{}).items()}
        w.jobs={k:Job(**v) for k,v in d.get("jobs",{}).items()}; w.products={k:Product(**v) for k,v in d.get("products",{}).items()}; w.businesses={k:Business(**v) for k,v in d.get("businesses",{}).items()}; w.services={k:Service(**v) for k,v in d.get("services",{}).items()}; w.service_orders={k:ServiceOrder(**v) for k,v in d.get("service_orders",{}).items()}; w.restock_orders={k:RestockOrder(**v) for k,v in d.get("restock_orders",{}).items()}; w.treasury_cents=d.get("treasury_cents",0); w.interactables={k:Interactable(**v) for k,v in d.get("interactables",{}).items()}; w.route_nodes={k:RouteNode(**v) for k,v in d.get("route_nodes",{}).items()}; w.route_edges={k:RouteEdge(**v) for k,v in d.get("route_edges",{}).items()}; w.transit_lines={k:TransitLine(**v) for k,v in d.get("transit_lines",{}).items()}; w.transit_passes={k:TransitPass(**v) for k,v in d.get("transit_passes",{}).items()}; w.weather={k:WeatherState(**v) for k,v in d.get("weather",{}).items()}; w.weather_forecasts=[WeatherForecast(v["region_id"],v["effective_at"],WeatherState(**v["state"])) for v in d.get("weather_forecasts",[])]; w.work_tasks={k:WorkTask(**v) for k,v in d.get("work_tasks",{}).items()}
        w.events=[Event(x["event_id"],x["kind"],x["timestamp"],x["cause"],tuple(x["participants"]),x.get("payload",{})) for x in d["events"]]
        w.transactions=[Transaction(**x) for x in d["transactions"]]
        w.relationships={(x["from"],x["to"],x["dimension"]):x["value"] for x in d["relationships"]}
        w._event_counter=d["counters"]["event"]; w._transaction_counter=d["counters"]["transaction"]; w._work_task_counter=d["counters"].get("work_task",0); w._service_order_counter=d["counters"].get("service_order",0); w._restock_order_counter=d["counters"].get("restock_order",0); w._lease_counter=d["counters"].get("lease",0); w._family_link_counter=d["counters"].get("family_link",0); w._consent_counter=d["counters"].get("consent",0); w._legal_incident_counter=d["counters"].get("legal_incident",0)
        w._validate_references(); return w
    def _validate_references(self):
        for edge_id,edge in self.route_edges.items():
            if edge_id!=edge.edge_id or edge.start_id not in self.route_nodes or edge.end_id not in self.route_nodes: raise ValueError("invalid route edge reference")
        for line_id,line in self.transit_lines.items():
            if line_id!=line.line_id or any(stop not in self.route_nodes for stop in line.stop_ids): raise ValueError("invalid transit line stop reference")
            self._account_balance(line.operator_account)
        for pass_id,fare_pass in self.transit_passes.items():
            if pass_id!=fare_pass.pass_id or fare_pass.owner_id not in self.people:
                raise ValueError("invalid transit pass owner reference")
            self._account_balance(fare_pass.seller_account)
        for node_id,node in self.route_nodes.items():
            if node_id!=node.node_id or (node.building_id is not None and node.building_id not in self.buildings): raise ValueError("invalid route node building reference")
        for appliance_id,appliance in self.appliances.items():
            if appliance_id!=appliance.appliance_id or appliance.building_id not in self.buildings or appliance.owner_id not in self.people: raise ValueError("invalid appliance reference")
            for utility_type in appliance.utility_usage_milliunits_per_hour: self._utility_account_for(appliance.building_id,utility_type)
        for person in self.people.values():
            if person.active_vehicle_id and person.active_vehicle_id not in self.vehicles: raise ValueError("person references unknown active vehicle")
        for vehicle_id,vehicle in self.vehicles.items():
            if vehicle_id!=vehicle.vehicle_id or vehicle.location_id not in self.route_nodes: raise ValueError("invalid vehicle location reference")
            self._account_balance(vehicle.owner_account)
            if any(pid not in self.people for pid in vehicle.permitted_driver_ids): raise ValueError("invalid permitted vehicle driver")
        for incident_id,incident in self.legal_incidents.items():
            if incident_id!=incident.incident_id or incident.person_id not in self.people or incident.target_id not in self.interactables: raise ValueError("invalid legal incident reference")
            if any(witness not in self.people for witness in incident.witness_ids): raise ValueError("invalid legal incident witness")
        for request_id,request in self.consent_requests.items():
            if request_id!=request.request_id or request.requester_id not in self.people or request.recipient_id not in self.people: raise ValueError("invalid consent request reference")
            if self.age_years(request.requester_id)<18 or self.age_years(request.recipient_id)<18: raise ValueError("consent request contains a minor")
        for link_id,link in self.family_links.items():
            if link_id!=link.link_id or link.source_person_id not in self.people or link.target_person_id not in self.people: raise ValueError("invalid family link reference")
            if link.relation_type in ("partner","spouse") and (self.age_years(link.source_person_id)<18 or self.age_years(link.target_person_id)<18): raise ValueError("partner/spouse family link contains a minor")
        for household_id,household in self.households.items():
            if household_id!=household.household_id or household.building_id not in self.buildings or household.organizer_id not in household.member_ids: raise ValueError("invalid household reference")
            for person_id in household.member_ids:
                if person_id not in self.people or self.people[person_id].household_id!=household_id or self.people[person_id].home_id!=household.building_id: raise ValueError("household member reference mismatch")
        for pid,person in self.people.items():
            if person.household_id and (person.household_id not in self.households or pid not in self.households[person.household_id].member_ids): raise ValueError("person household reference mismatch")
        for account_id,account in self.utility_accounts.items():
            if account_id!=account.account_id or account.building_id not in self.buildings: raise ValueError("invalid utility account reference")
            self._account_balance(account.provider_account); self._account_balance(account.responsible_account)
        for lease_id,lease in self.leases.items():
            if lease_id!=lease.lease_id or lease.building_id not in self.buildings or lease.tenant_id not in self.people: raise ValueError("invalid lease references")
            if self.people[lease.tenant_id].home_id!=lease.building_id: raise ValueError("leased tenant is not assigned to rental building")
            self._account_balance(lease.landlord_account)
        for container_id,container in self.containers.items():
            if container_id!=container.container_id or container.building_id not in self.buildings or container.owner_id not in self.people: raise ValueError("invalid storage container location or owner")
            if any(pid not in self.people for pid in container.granted_person_ids): raise ValueError("storage grant references unknown person")
            if any(pid not in self.products for pid in container.inventory): raise ValueError("storage inventory references unknown product")
            if sum(q*self.products[pid].weight_grams for pid,q in container.inventory.items())>container.capacity_grams: raise ValueError("storage inventory exceeds capacity")
        for pid,p in self.people.items():
            if p.current_activity:
                activity=p.current_activity
                if activity.get("remaining_minutes",0)<=0 or activity.get("duration_minutes",0)<=0: raise ValueError("invalid current activity progress")
                if activity.get("product_id") and (activity["product_id"] not in self.products or p.inventory.get(activity["product_id"],0)<1): raise ValueError("current activity references unavailable product")
                if activity.get("target_person_id") and activity["target_person_id"] not in self.people: raise ValueError("current activity references unknown person")
            if any(product_id not in self.products for product_id in p.inventory): raise ValueError("person inventory references unknown product")
            if any(q<0 for q in p.inventory.values()): raise ValueError("negative person inventory")
            if sum(q*self.products[product_id].weight_grams for product_id,q in p.inventory.items())>p.carry_capacity_grams: raise ValueError("person inventory exceeds carry capacity")
            if p.home_id and p.home_id not in self.buildings: raise ValueError(f"dangling home: {pid}")
            if p.job_id and p.job_id not in self.jobs: raise ValueError(f"dangling job: {pid}")
        for bid,b in self.buildings.items():
            if len(b.occupants)>b.capacity or len(set(b.occupants))!=len(b.occupants): raise ValueError(f"invalid occupants: {bid}")
            for pid in b.occupants:
                if pid not in self.people or self.people[pid].home_id!=bid: raise ValueError(f"occupancy mismatch: {pid}")
        for pid,p in self.people.items():
            if p.home_id and pid not in self.buildings[p.home_id].occupants: raise ValueError(f"missing occupancy: {pid}")
        for jid,j in self.jobs.items():
            if j.business_id and j.business_id not in self.businesses: raise ValueError(f"unknown employer business: {jid}")
            if any(pid not in self.people or self.people[pid].job_id!=jid for pid in j.active_workers): raise ValueError(f"invalid worker: {jid}")
        if self.treasury_cents<0: raise ValueError("negative treasury balance")
        for business_id,business in self.businesses.items():
            if business_id!=business.business_id or (business.owner_id and business.owner_id not in self.people): raise ValueError("invalid business owner or identity")
            if any(pid not in self.products for pid in business.inventory) or any(pid not in self.products for pid in business.prices): raise ValueError("business references unknown product")
            if any(sid not in self.services for sid in business.service_prices): raise ValueError("business references unknown service")
            for product_id,policy in business.reorder_policies.items():
                if product_id not in self.products or policy.get("target_stock",0)<=policy.get("reorder_point",-1) or policy.get("unit_cost_cents",0)<=0 or policy.get("delivery_minutes",0)<=0: raise ValueError("invalid business reorder policy")
                self._account_balance(policy.get("supplier_account",""))
            if any(q<0 for q in business.inventory.values()) or any(v<=0 for v in business.prices.values()): raise ValueError("invalid business stock or price")
        for p in self.people.values():
            if p.location_id and p.location_id not in self.route_nodes: raise ValueError("dangling person location")
            if p.active_journey:
                j=p.active_journey
                if j.get("origin_id") not in self.route_nodes or j.get("destination_id") not in self.route_nodes: raise ValueError("dangling active journey endpoint")
                if j.get("remaining_minutes",0)<=0 or j.get("total_minutes",0)<=0: raise ValueError("invalid active journey progress")
                if j.get("work_task_id") and (j["work_task_id"] not in self.work_tasks or self.work_tasks[j["work_task_id"]].person_id!=p.person_id): raise ValueError("invalid journey work task")
        for edge in self.route_edges.values():
            if edge.start_id not in self.route_nodes or edge.end_id not in self.route_nodes: raise ValueError("dangling route edge")
        for target in self.interactables.values():
            if target.owner_id and target.owner_id not in self.people: raise ValueError("dangling interactable owner")
        for p in self.people.values():
            if any(t not in self.interactables for t in p.permissions): raise ValueError("dangling access permission")
        for a,b,_ in self.relationships:
            if a not in self.people or b not in self.people: raise ValueError("dangling relationship")
        for service_id,service in self.services.items():
            if service_id!=service.service_id or any(pid not in self.products for pid in service.materials): raise ValueError("invalid service catalogue reference")
        for order_id,order in self.service_orders.items():
            if order_id!=order.order_id or order.service_id not in self.services or order.business_id not in self.businesses or order.customer_id not in self.people: raise ValueError("invalid service order reference")
            if order.assigned_worker_id and order.assigned_worker_id not in self.people: raise ValueError("invalid service order worker")
            if order.status=="in_progress":
                worker=self.people[order.assigned_worker_id] if order.assigned_worker_id else None
                if worker is None or worker.job_id not in self.jobs or self.jobs[worker.job_id].business_id!=order.business_id: raise ValueError("active service worker is not employed by provider")
            if not order.payment_transaction_id or not any(tx.transaction_id==order.payment_transaction_id for tx in self.transactions): raise ValueError("missing service payment")
            if order.elapsed_minutes>self.services[order.service_id].duration_minutes: raise ValueError("service order progress exceeds duration")
            if order.refund_transaction_id and not any(tx.transaction_id==order.refund_transaction_id for tx in self.transactions): raise ValueError("missing service refund")
            if order.status=="completed" and (not order.assigned_worker_id or order.elapsed_minutes!=self.services[order.service_id].duration_minutes): raise ValueError("completed service order is incomplete")
            if order.status=="cancelled" and not order.refund_transaction_id: raise ValueError("cancelled service order has no refund")
        for order_id,order in self.restock_orders.items():
            if order_id!=order.order_id or order.business_id not in self.businesses or order.product_id not in self.products: raise ValueError("invalid restock order reference")
            if not order.payment_transaction_id or not any(tx.transaction_id==order.payment_transaction_id for tx in self.transactions): raise ValueError("restock order has no payment record")
        for tx in self.transactions:
            self._account_balance(tx.payer_id); self._account_balance(tx.payee_id)
        for task_id,task in self.work_tasks.items():
            if task_id!=task.task_id or task.person_id not in self.people or task.job_id not in self.jobs: raise ValueError("invalid work task reference")
            if task.payment_transaction_id and not any(tx.transaction_id==task.payment_transaction_id for tx in self.transactions): raise ValueError("dangling work task payment")
            if task.status=="completed" and not task.payment_transaction_id: raise ValueError("completed work task has no payment")
