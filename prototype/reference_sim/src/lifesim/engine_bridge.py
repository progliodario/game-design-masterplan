"""Engine-neutral host contract for the reference simulation kernel.

This is a small adapter boundary, not a game-engine integration. The host sees
frozen receipts and detached data transfer objects; it never receives live
kernel entities or mutable persistence internals.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass
import hashlib
import json
import re
from threading import RLock
from typing import Any

from .kernel import Event, Person, RELATIONSHIP_DIMENSIONS, StorageContainer, World


@dataclass(frozen=True)
class AdvanceReceipt:
    """Result of advancing the authoritative world clock by whole minutes."""

    start_time: str
    end_time: str
    advanced_minutes: int
    first_event_sequence: int | None
    last_event_sequence: int | None
    emitted_event_count: int


@dataclass(frozen=True)
class BridgeEvent:
    """Detached event DTO; payload mutations cannot change the kernel event."""

    sequence: int
    event_id: str
    kind: str
    timestamp: str
    cause: str
    participants: tuple[str, ...]
    payload: dict[str, Any]


@dataclass(frozen=True)
class EventPage:
    """A bounded page of events and the cursor to use for the next page."""

    events: tuple[BridgeEvent, ...]
    next_sequence: int
    has_more: bool


@dataclass(frozen=True)
class CommandReceipt:
    """Persisted result of one validated host command."""

    command_id: str
    action: str
    status: str
    success: bool
    result: dict[str, Any]
    error_code: str | None
    error_message: str | None
    first_event_sequence: int | None
    last_event_sequence: int | None
    emitted_event_count: int
    replayed: bool = False


class SimulationBridge:
    """Versioned, engine-neutral read/clock façade over one authoritative World.

    All calls made through this façade are serialized. Once a host hands a World
    to the bridge, it must stop mutating that World directly and route simulation
    access through this object. Rendering threads should consume copied DTOs and
    snapshots rather than share kernel entities.
    """

    CONTRACT_VERSION = 1
    MAX_EVENT_PAGE_SIZE = 4096
    _EVENT_ID = re.compile(r"^evt-(\d+)$")
    _COMMAND_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
    SUPPORTED_COMMANDS = frozenset({"interact", "travel", "register_presence", "start_activity", "adjust_needs", "social_interaction", "share_memory", "share_memory_many", "observe_event", "infer_memory", "contest_memory", "purchase_product", "consume_product", "accept_job", "create_work_task", "start_work_task", "advance_work_task", "pause_work_task", "resume_work_task", "submit_work_task", "complete_work_task", "store_product", "take_product"})

    def __init__(self, world: World):
        if not isinstance(world, World):
            raise TypeError("SimulationBridge requires a World instance")
        self.__world = world
        self.__lock = RLock()
        self.__command_cache: dict[str, tuple[str, CommandReceipt]] = {}
        self._restore_command_cache()

    @staticmethod
    def _require_non_negative_integer(value: int, field_name: str) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f"{field_name} must be a non-negative integer")

    @classmethod
    def _event_sequence(cls, event: Event, expected: int) -> int:
        match = cls._EVENT_ID.fullmatch(event.event_id)
        if match is None or int(match.group(1)) != expected:
            raise ValueError("world event log is not contiguous")
        return expected

    @staticmethod
    def _event_dto(event: Event, sequence: int) -> BridgeEvent:
        return BridgeEvent(
            sequence=sequence,
            event_id=event.event_id,
            kind=event.kind,
            timestamp=event.timestamp,
            cause=event.cause,
            participants=tuple(event.participants),
            payload=deepcopy(event.payload),
        )

    @staticmethod
    def _required_text(value: Any, field_name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string")
        return value

    @staticmethod
    def _validate_command_arguments(arguments: Any) -> dict[str, Any]:
        if arguments is None:
            return {}
        if not isinstance(arguments, dict) or any(not isinstance(key, str) for key in arguments):
            raise ValueError("command arguments must be a JSON object with string keys")
        try:
            return json.loads(json.dumps(
                arguments, ensure_ascii=False, sort_keys=True, allow_nan=False
            ))
        except (TypeError, ValueError):
            raise ValueError("command arguments must contain only JSON-compatible values") from None

    @classmethod
    def _command_fingerprint(
        cls, actor_id: str, action: str, target_id: str | None,
        arguments: dict[str, Any],
    ) -> str:
        canonical = json.dumps(
            {"actor_id": actor_id, "action": action, "target_id": target_id,
             "arguments": arguments},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def _restore_command_cache(self) -> None:
        """Rebuild idempotency state from command records in the world event log."""
        for event in self.__world.events:
            if event.kind != "bridge.command_recorded" or event.cause != "simulation_bridge_command":
                continue
            payload = event.payload
            try:
                command_id = self._required_text(payload["command_id"], "stored command_id")
                fingerprint = payload["fingerprint"]
                raw_receipt = payload["receipt"]
                if self._COMMAND_ID.fullmatch(command_id) is None:
                    raise ValueError("invalid stored command ID")
                if not isinstance(fingerprint, str) or re.fullmatch(r"[0-9a-f]{64}", fingerprint) is None:
                    raise ValueError("invalid stored command fingerprint")
                if not isinstance(raw_receipt, dict):
                    raise ValueError("invalid stored command receipt")
                receipt = CommandReceipt(**raw_receipt)
                if receipt.command_id != command_id or not isinstance(receipt.result, dict):
                    raise ValueError("stored command receipt identity does not match")
                if receipt.replayed:
                    receipt = CommandReceipt(**{**asdict(receipt), "replayed": False})
            except (KeyError, TypeError, ValueError):
                raise ValueError("world contains an invalid persisted bridge command record") from None
            previous = self.__command_cache.get(command_id)
            if previous is not None and previous != (fingerprint, receipt):
                raise ValueError("world contains conflicting records for one bridge command ID")
            self.__command_cache[command_id] = (fingerprint, receipt)

    @staticmethod
    def _check_argument_keys(
        arguments: dict[str, Any], required: set[str],
        optional: set[str] | frozenset[str] = frozenset(),
    ) -> None:
        keys = set(arguments)
        missing = required - keys
        unexpected = keys - required - optional
        if missing:
            raise ValueError(f"missing command arguments: {', '.join(sorted(missing))}")
        if unexpected:
            raise ValueError(f"unexpected command arguments: {', '.join(sorted(unexpected))}")

    def _execute_command(
        self, actor_id: str, action: str, target_id: str | None,
        arguments: dict[str, Any],
    ) -> tuple[dict[str, Any], bool]:
        if action == "interact":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"verb"})
            verb = self._required_text(arguments["verb"], "verb")
            result = bool(self.__world.interact(actor_id, target_id, verb))
            return {"success": result, "verb": verb, "target_id": target_id}, result

        if action == "travel":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, set(), {"mode"})
            mode = arguments.get("mode", "walk")
            self._required_text(mode, "mode")
            route = self.__world.travel(actor_id, target_id, mode)
            return {"destination_id": target_id, "mode": mode, "route": route}, True

        if action == "register_presence":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, set())
            return self.__world.register_presence(actor_id, target_id), True

        if action == "start_activity":
            if target_id is not None:
                raise ValueError("start_activity does not accept a target_id")
            self._check_argument_keys(
                arguments, {"activity_id", "duration_minutes"},
                {"need_relief", "product_id", "target_person_id"},
            )
            activity_id = self._required_text(arguments["activity_id"], "activity_id")
            duration_minutes = arguments["duration_minutes"]
            need_relief = arguments.get("need_relief", {})
            if not isinstance(need_relief, dict) or any(not isinstance(key, str) for key in need_relief):
                raise ValueError("need_relief must be a JSON object with string keys")
            product_id = arguments.get("product_id")
            if product_id is not None:
                product_id = self._required_text(product_id, "product_id")
            target_person_id = arguments.get("target_person_id")
            if target_person_id is not None:
                target_person_id = self._required_text(target_person_id, "target_person_id")
            activity = self.__world.start_activity(
                actor_id, activity_id, duration_minutes, need_relief, product_id, target_person_id
            )
            return {"activity": deepcopy(activity)}, True

        if action == "adjust_needs":
            if target_id is not None:
                raise ValueError("adjust_needs does not accept a target_id")
            self._check_argument_keys(arguments, {"changes"})
            result = self.__world.adjust_needs(actor_id, arguments["changes"])
            return {"person_id": actor_id, "needs": result}, True

        if action == "social_interaction":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"action_id"}, {"channel"})
            action_id = self._required_text(arguments["action_id"], "action_id")
            channel = arguments.get("channel", "in_person")
            self._required_text(channel, "channel")
            outcome = self.__world.social_interaction(
                actor_id, target_id, action_id, channel=channel
            )
            return outcome, bool(outcome.get("accepted"))

        if action == "share_memory":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"source_event_id"}, {"channel", "retelling"})
            source_event_id = self._required_text(arguments["source_event_id"], "source_event_id")
            channel = arguments.get("channel", "in_person")
            self._required_text(channel, "channel")
            retelling = arguments.get("retelling")
            event = self.__world.share_memory(actor_id, target_id, source_event_id, channel, retelling)
            return {"event_id": event.event_id, "source_event_id": source_event_id,
                    "sender_id": actor_id, "recipient_id": target_id, "channel": channel,
                    "retelling_count": len(event.payload["retelling_history"])}, True

        if action == "share_memory_many":
            if target_id is not None:
                raise ValueError("share_memory_many does not accept a target_id")
            self._check_argument_keys(
                arguments, {"recipient_ids", "source_event_id"}, {"channel", "retelling"}
            )
            recipient_ids = arguments["recipient_ids"]
            source_event_id = self._required_text(arguments["source_event_id"], "source_event_id")
            channel = arguments.get("channel", "in_person")
            self._required_text(channel, "channel")
            events = self.__world.share_memory_many(
                actor_id, recipient_ids, source_event_id, channel, arguments.get("retelling")
            )
            return {
                "event_ids": [event.event_id for event in events],
                "source_event_id": source_event_id,
                "sender_id": actor_id,
                "recipient_ids": list(recipient_ids),
                "channel": channel,
                "retelling_count": len(events[0].payload["retelling_history"]),
            }, True

        if action == "observe_event":
            self._check_argument_keys(arguments, {"source_event_id"})
            source_event_id = self._required_text(arguments["source_event_id"], "source_event_id")
            event = self.__world.observe_event(actor_id, source_event_id)
            return {"event_id": event.event_id, "source_event_id": source_event_id,
                    "observer_id": actor_id, "provenance": "observation"}, True

        if action == "infer_memory":
            if target_id is not None:
                raise ValueError("infer_memory does not accept a target_id")
            self._check_argument_keys(arguments, {"source_event_ids", "inference_type"})
            source_event_ids = arguments["source_event_ids"]
            inference_type = self._required_text(arguments["inference_type"], "inference_type")
            event = self.__world.infer_memory(actor_id, source_event_ids, inference_type)
            return {"event_id": event.event_id, "source_event_ids": list(source_event_ids),
                    "observer_id": actor_id, "provenance": "inference",
                    "epistemic_status": "hypothesis"}, True

        if action == "contest_memory":
            if target_id is not None:
                raise ValueError("contest_memory does not accept a target_id")
            self._check_argument_keys(arguments, {"hypothesis_event_id", "counter_event_ids"})
            hypothesis_event_id = self._required_text(arguments["hypothesis_event_id"], "hypothesis_event_id")
            counter_event_ids = arguments["counter_event_ids"]
            event = self.__world.contest_memory(actor_id, hypothesis_event_id, counter_event_ids)
            return {"event_id": event.event_id, "hypothesis_event_id": hypothesis_event_id,
                    "counter_event_ids": list(counter_event_ids), "observer_id": actor_id,
                    "provenance": "contestation", "epistemic_status": "contested",
                    "resolution_status": "unresolved"}, True

        if action == "accept_job":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, set())
            self.__world.hire(actor_id, target_id)
            return {"person_id": actor_id, "job_id": target_id}, True

        if action == "create_work_task":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"planned_minutes"})
            task = self.__world.create_work_task(actor_id, target_id, arguments["planned_minutes"])
            return {"task": asdict(task)}, True

        if action == "start_work_task":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, set())
            task = self.__world._work_task(target_id)
            if task.person_id != actor_id:
                raise ValueError("work task belongs to another person")
            self.__world.accept_work_task(target_id)
            task = self.__world.start_work_task(target_id)
            return {"task": asdict(task)}, True

        if action == "advance_work_task":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"minutes"})
            task = self.__world._work_task(target_id)
            if task.person_id != actor_id:
                raise ValueError("work task belongs to another person")
            task = self.__world.advance_work_task(target_id, arguments["minutes"])
            return {"task": asdict(task)}, True

        if action in {"pause_work_task", "resume_work_task", "submit_work_task", "complete_work_task"}:
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, set())
            task = self.__world._work_task(target_id)
            if task.person_id != actor_id:
                raise ValueError("work task belongs to another person")
            if action == "pause_work_task":
                task = self.__world.pause_work_task(target_id)
            elif action == "resume_work_task":
                task = self.__world.resume_work_task(target_id)
            elif action == "submit_work_task":
                task = self.__world.submit_work_task(target_id)
            else:
                transaction = self.__world.complete_work_task(target_id)
                return {"transaction": asdict(transaction), "task": asdict(task)}, True
            return {"task": asdict(task)}, True

        if action == "purchase_product":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"product_id"}, {"quantity"})
            product_id = self._required_text(arguments["product_id"], "product_id")
            quantity = arguments.get("quantity", 1)
            transaction = self.__world.sell_product(
                target_id, actor_id, product_id, quantity
            )
            return {"transaction": asdict(transaction)}, True

        if action == "consume_product":
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, set(), {"quantity"})
            quantity = arguments.get("quantity", 1)
            remaining = self.__world.consume_product(actor_id, target_id, quantity)
            return {"product_id": target_id, "remaining_quantity": remaining}, True

        if action in {"store_product", "take_product"}:
            self._required_text(target_id, "target_id")
            self._check_argument_keys(arguments, {"product_id"}, {"quantity"})
            product_id = self._required_text(arguments["product_id"], "product_id")
            quantity = arguments.get("quantity", 1)
            if action == "store_product":
                remaining = self.__world.store_product(actor_id, target_id, product_id, quantity)
            else:
                remaining = self.__world.take_product(actor_id, target_id, product_id, quantity)
            return {"container_id": target_id, "product_id": product_id,
                    "quantity_in_destination": remaining}, True

        raise ValueError(f"unsupported host command: {action}")

    def dispatch_command(
        self, command_id: str, actor_id: str, action: str,
        target_id: str | None = None, arguments: dict[str, Any] | None = None,
    ) -> CommandReceipt:
        """Execute one allowlisted gameplay command exactly once per stable ID.

        Reusing an ID with the same request returns its recorded receipt, including
        after restoring a World snapshot. Reusing the ID for a different request
        raises ValueError. Rejected domain preconditions are recorded too, so a
        retry cannot become a different action merely because world state changed.
        """
        self._required_text(command_id, "command_id")
        if self._COMMAND_ID.fullmatch(command_id) is None:
            raise ValueError("command_id must match the stable 1-128 character ID format")
        self._required_text(actor_id, "actor_id")
        self._required_text(action, "action")
        if target_id is not None:
            self._required_text(target_id, "target_id")
        normalized_arguments = self._validate_command_arguments(arguments)
        fingerprint = self._command_fingerprint(
            actor_id, action, target_id, normalized_arguments
        )

        with self.__lock:
            cached = self.__command_cache.get(command_id)
            if cached is not None:
                previous_fingerprint, previous_receipt = cached
                if previous_fingerprint != fingerprint:
                    raise ValueError("command_id has already been used for a different request")
                return CommandReceipt(**{**asdict(previous_receipt), "replayed": True})

            first_before = len(self.__world.events)
            try:
                result, success = self._execute_command(
                    actor_id, action, target_id, normalized_arguments
                )
                status = "completed"
                error_code = None
                error_message = None
            except ValueError as error:
                result = {}
                success = False
                status = "rejected"
                error_code = "precondition_failed"
                error_message = str(error)

            after_action = len(self.__world.events)
            emitted = after_action - first_before
            receipt = CommandReceipt(
                command_id=command_id,
                action=action,
                status=status,
                success=success,
                result=deepcopy(result),
                error_code=error_code,
                error_message=error_message,
                first_event_sequence=first_before + 1 if emitted else None,
                last_event_sequence=after_action if emitted else None,
                emitted_event_count=emitted,
            )
            self.__world.emit(
                "bridge.command_recorded", "simulation_bridge_command", (),
                {"command_id": command_id, "fingerprint": fingerprint,
                 "receipt": asdict(receipt)},
            )
            self.__command_cache[command_id] = (fingerprint, receipt)
            return CommandReceipt(**{**asdict(receipt), "result": deepcopy(receipt.result)})

    def read_nearby(
        self, actor_id: str, location_id: str,
        after_cursor: str | None = None, limit: int = 64,
    ) -> dict[str, Any]:
        """Read a deterministic page of people and interactables at one route node."""
        self._required_text(actor_id, "actor_id")
        self._required_text(location_id, "location_id")
        if after_cursor is not None:
            self._required_text(after_cursor, "after_cursor")
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 256:
            raise ValueError("limit must be an integer between 1 and 256")
        with self.__lock:
            if actor_id not in self.__world.people:
                raise ValueError(f"unknown person: {actor_id}")
            if location_id not in self.__world.route_nodes:
                raise ValueError(f"unknown location: {location_id}")
            entities = []
            for person in self.__world.people.values():
                if person.location_id == location_id:
                    key = f"person:{person.person_id}"
                    entities.append((key, {
                        "entity_id":person.person_id,"entity_type":"person",
                        "name":person.name,"life_stage":person.life_stage,
                    }))
            actor = self.__world.people[actor_id]
            for target in self.__world.interactables.values():
                if target.location_id != location_id:
                    continue
                permitted = (
                    target.access_level == "public" or target.owner_id == actor_id
                    or target.target_id in actor.permissions
                )
                key = f"interactable:{target.target_id}"
                entities.append((key, {
                    "entity_id":target.target_id,"entity_type":"interactable",
                    "name":target.name,"target_type":target.target_type,
                    "available_interactions":(
                        ["inspect","use","open","close","activate","deactivate"]
                        if permitted else []
                    ),
                }))
            entities.sort(key=lambda item:item[0])
            keys=[key for key,_ in entities]
            if after_cursor is None:
                start=0
            else:
                if after_cursor not in keys:
                    raise ValueError("after_cursor is unknown or stale for this location")
                start=keys.index(after_cursor)+1
            selected=entities[start:start+limit]
            end=start+len(selected)
            return {
                "location_id":location_id,
                "entities":[deepcopy(item) for _,item in selected],
                "next_cursor":selected[-1][0] if end<len(entities) and selected else None,
                "has_more":end<len(entities),
            }

    def ensure_building_capacity(self, building_id: str, minimum_capacity: int) -> int:
        """Grow host-seeded building capacity without bypassing home assignment rules."""
        if not isinstance(building_id, str) or not building_id.strip():
            raise ValueError("building_id must be non-empty text")
        if isinstance(minimum_capacity, bool) or not isinstance(minimum_capacity, int) or minimum_capacity < 1:
            raise ValueError("minimum_capacity must be a positive integer")
        with self.__lock:
            building = self.__world.buildings.get(building_id)
            if building is None:
                raise KeyError(f"unknown building: {building_id}")
            if minimum_capacity > building.capacity:
                building.capacity = minimum_capacity
            return building.capacity

    def ensure_person(self, person: Person) -> bool:
        """Idempotently seed a host identity and register any requested home occupancy."""
        if not isinstance(person, Person):
            raise TypeError("person object required")
        with self.__lock:
            existing = self.__world.people.get(person.person_id)
            if existing is not None:
                if person.home_id and existing.home_id is None:
                    self.__world.assign_home(person.person_id, person.home_id)
                return False
            seeded = deepcopy(person)
            home_id = seeded.home_id
            seeded.home_id = None
            self.__world.add_person(seeded)
            if home_id:
                self.__world.assign_home(seeded.person_id, home_id)
            return True

    def read_social_context(
        self, actor_id: str, target_id: str, channel: str = "in_person",
    ) -> dict[str, Any]:
        """Return detached directional relationships and kernel-evaluated social options."""
        self._required_text(actor_id, "actor_id")
        self._required_text(target_id, "target_id")
        with self.__lock:
            options = self.__world.social_interaction_options(actor_id, target_id, channel)
            actor = self.__world.people[actor_id]
            target = self.__world.people[target_id]
            dimensions = RELATIONSHIP_DIMENSIONS
            actor_to_target = {
                dimension: self.__world.relationship_value(actor_id, target_id, dimension)
                for dimension in dimensions
            }
            target_to_actor = {
                dimension: self.__world.relationship_value(target_id, actor_id, dimension)
                for dimension in dimensions
            }
            model = {
                **options,
                "actor": {
                    "person_id": actor.person_id, "name": actor.name,
                    "life_stage": actor.life_stage, "location_id": actor.location_id,
                },
                "target": {
                    "person_id": target.person_id, "name": target.name,
                    "life_stage": target.life_stage, "location_id": target.location_id,
                },
                "actor_to_target": actor_to_target,
                "target_to_actor": target_to_actor,
            }
            return json.loads(json.dumps(model, ensure_ascii=False, allow_nan=False))

    def read_person(self, person_id: str) -> dict[str, Any]:
        """Return a compact detached host read model for one persistent person."""
        self._required_text(person_id, "person_id")
        with self.__lock:
            person = self.__world.people.get(person_id)
            if person is None:
                raise ValueError(f"unknown person: {person_id}")
            inventory_items = []
            carried_weight_grams = 0
            for product_id, quantity in sorted(person.inventory.items()):
                if quantity <= 0:
                    continue
                product = self.__world.products.get(product_id)
                if product is None:
                    continue
                weight_grams = product.weight_grams
                carried_weight_grams += weight_grams * quantity
                inventory_items.append({
                    "product_id": product.product_id,
                    "name": product.name,
                    "category": product.category,
                    "unit": product.unit,
                    "quantity": quantity,
                    "weight_grams": weight_grams,
                    "need_relief": dict(product.need_relief),
                })
            model = {
                "person_id": person.person_id,
                "name": person.name,
                "money_cents": person.money_cents,
                "location_id": person.location_id,
                "home_id": person.home_id,
                "needs": person.needs,
                "energy": person.energy,
                "inventory": person.inventory,
                "inventory_items": inventory_items,
                "carried_weight_grams": carried_weight_grams,
                "carry_capacity_grams": person.carry_capacity_grams,
                "job_id": person.job_id,
                "active_work_tasks": [
                    {"task_id": task.task_id, "job_id": task.job_id, "status": task.status,
                     "planned_minutes": task.planned_minutes, "elapsed_minutes": task.elapsed_minutes,
                     "wage_cents_per_hour": task.wage_cents_per_hour}
                    for task in self.__world.work_tasks.values()
                    if task.person_id == person_id and task.status not in {"completed", "failed", "cancelled"}
                ],
                "household_id": person.household_id,
                "current_activity": person.current_activity,
                "active_journey": person.active_journey,
                "active_vehicle_id": person.active_vehicle_id,
            }
            return json.loads(json.dumps(model, ensure_ascii=False, allow_nan=False))

    def ensure_storage_container(self, container: StorageContainer) -> bool:
        """Create a host-owned starter container once without resetting saved contents."""
        with self.__lock:
            if container.container_id in self.__world.containers:
                return False
            self.__world.add_storage_container(container)
            return True

    def _storage_container_dto(self, container: StorageContainer) -> dict[str, Any]:
        items = []
        weight = 0
        for product_id, quantity in sorted(container.inventory.items()):
            if quantity <= 0:
                continue
            product = self.__world.products.get(product_id)
            if product is None:
                continue
            weight += product.weight_grams * quantity
            items.append({
                "product_id": product_id, "name": product.name,
                "category": product.category, "unit": product.unit,
                "quantity": quantity, "weight_grams": product.weight_grams,
            })
        return {
            "container_id": container.container_id, "name": container.name,
            "building_id": container.building_id, "owner_id": container.owner_id,
            "access_level": container.access_level, "items": items,
            "stored_weight_grams": weight, "capacity_grams": container.capacity_grams,
        }

    def read_storage_container(self, actor_id: str, container_id: str) -> dict[str, Any]:
        """Return an access- and location-checked detached storage view."""
        self._required_text(actor_id, "actor_id")
        self._required_text(container_id, "container_id")
        with self.__lock:
            container = self.__world._container(container_id)
            self.__world._check_container_access(container, actor_id)
            self.__world._check_container_location(container, actor_id)
            return json.loads(json.dumps(
                self._storage_container_dto(container),
                ensure_ascii=False, allow_nan=False,
            ))

    def read_accessible_storage_containers(self, actor_id: str) -> dict[str, Any]:
        """List only containers in the person's current building that they may use."""
        self._required_text(actor_id, "actor_id")
        with self.__lock:
            person = self.__world._person(actor_id)
            node = self.__world.route_nodes.get(person.location_id) if person.location_id is not None else None
            building_id = node.building_id if node is not None else None
            containers = []
            if building_id is not None:
                for container in sorted(self.__world.containers.values(), key=lambda item: item.container_id):
                    if container.building_id != building_id:
                        continue
                    try:
                        self.__world._check_container_access(container, actor_id)
                    except ValueError:
                        continue
                    containers.append(self._storage_container_dto(container))
            return json.loads(json.dumps({
                "actor_id": actor_id,
                "location_id": person.location_id,
                "building_id": building_id,
                "containers": containers,
            }, ensure_ascii=False, allow_nan=False))

    def read_shop_catalog(self, actor_id: str, business_id: str) -> dict[str, Any]:
        """Return a detached shop catalogue, stock and authoritative opening state."""
        self._required_text(actor_id, "actor_id")
        self._required_text(business_id, "business_id")
        with self.__lock:
            actor = self.__world.people.get(actor_id)
            if actor is None:
                raise ValueError(f"unknown person: {actor_id}")
            business = self.__world.businesses.get(business_id)
            if business is None:
                raise ValueError(f"unknown business: {business_id}")
            products = []
            for product_id in sorted(set(business.inventory) | set(business.prices)):
                product = self.__world.products.get(product_id)
                if product is None:
                    continue
                products.append({
                    "product_id": product.product_id,
                    "name": product.name,
                    "category": product.category,
                    "unit": product.unit,
                    "unit_price_cents": business.prices.get(product_id),
                    "stock_quantity": business.inventory.get(product_id, 0),
                    "weight_grams": product.weight_grams,
                    "need_relief": dict(product.need_relief),
                })
            model = {
                "business_id": business.business_id,
                "name": business.name,
                "status": business.status,
                "is_open": self.__world.is_business_open(business_id),
                "actor_location_id": actor.location_id,
                "products": products,
            }
            return json.loads(json.dumps(model, ensure_ascii=False, allow_nan=False))

    def read_activity_plan(self, person_id: str) -> dict[str, Any]:
        """Return a detached, read-only explanation of one NPC's current activity plan."""
        self._required_text(person_id, "person_id")
        with self.__lock:
            if person_id not in self.__world.people:
                raise ValueError(f"unknown person: {person_id}")
            explanation = self.__world.explain_autonomous_activity(person_id)
            return json.loads(json.dumps(explanation, ensure_ascii=False, allow_nan=False))

    def read_memories(
        self, person_id: str, limit: int = 64, before_sequence: int | None = None,
    ) -> dict[str, Any]:
        """Return a bounded page of detached memory evidence, newest page first.

        before_sequence is an exclusive event-log cursor. Pass the returned
        next_before_sequence to read the next older page. This is an
        event-backed history projection, not a claim of comprehension.
        """
        self._required_text(person_id, "person_id")
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 256:
            raise ValueError("limit must be an integer between 1 and 256")
        if before_sequence is not None and (
            not isinstance(before_sequence, int)
            or isinstance(before_sequence, bool)
            or before_sequence < 0
        ):
            raise ValueError("before_sequence must be a non-negative integer or None")
        with self.__lock:
            person = self.__world.people.get(person_id)
            if person is None:
                raise ValueError(f"unknown person: {person_id}")
            event_by_id = {event.event_id: (index + 1, event)
                           for index, event in enumerate(self.__world.events)}

            # Resolve the shared evidence graph iteratively. A valid inference chain
            # can be much deeper than Python's call-stack limit, and the same source
            # subgraph is often reached from several memory records in one page.
            # Per-read memoization preserves root order while avoiding repeated walks.
            root_cache: dict[str, tuple[str, ...]] = {}

            def resolve_source_roots(event_id: str) -> list[str]:
                if event_id in root_cache:
                    return list(root_cache[event_id])

                active: set[str] = set()
                children_by_id: dict[str, tuple[str, ...]] = {}
                pending: list[tuple[str, bool]] = [(event_id, False)]
                while pending:
                    current_id, expanded = pending.pop()
                    if current_id in root_cache:
                        continue

                    if expanded:
                        children = children_by_id[current_id]
                        if not children:
                            roots = (current_id,)
                        else:
                            ordered_roots: list[str] = []
                            for child_id in children:
                                child_roots = root_cache.get(child_id)
                                if child_roots is None:
                                    raise ValueError("memory evidence source lineage could not be resolved")
                                for root_id in child_roots:
                                    if root_id not in ordered_roots:
                                        ordered_roots.append(root_id)
                            roots = tuple(ordered_roots)
                        root_cache[current_id] = roots
                        active.remove(current_id)
                        continue

                    if current_id in active:
                        raise ValueError("memory evidence source lineage contains a cycle")
                    found_event = event_by_id.get(current_id)
                    if found_event is None:
                        raise ValueError("memory evidence references an unknown source event")
                    source_event = found_event[1]
                    payload = source_event.payload

                    if source_event.kind == "npc.memory_shared":
                        immediate_source_id = payload.get("source_event_id")
                        lineage = payload.get("lineage_event_ids")
                        root_id = payload.get("root_source_event_id", immediate_source_id)
                        if not isinstance(root_id, str) or not root_id.strip():
                            raise ValueError("shared memory has invalid root source lineage")
                        if lineage is not None:
                            if (not isinstance(lineage, list) or not 1 <= len(lineage) <= 8
                                    or any(not isinstance(item, str) or not item.strip() for item in lineage)
                                    or len(lineage) != len(set(lineage))):
                                raise ValueError("shared memory has malformed source lineage")
                            if (lineage[0] != root_id or lineage[-1] != immediate_source_id
                                    or any(item not in event_by_id for item in lineage)):
                                raise ValueError("shared memory source lineage does not match its event references")
                            depth = payload.get("transmission_depth")
                            if not isinstance(depth, int) or isinstance(depth, bool) or depth != len(lineage):
                                raise ValueError("shared memory has invalid transmission depth")
                        source_ids = [root_id]
                    elif source_event.kind == "npc.memory_observed":
                        source_ids = [payload.get("source_event_id")]
                    elif source_event.kind == "npc.memory_inferred":
                        source_ids = payload.get("source_event_ids")
                        if not isinstance(source_ids, list) or not 2 <= len(source_ids) <= 8:
                            raise ValueError("inferred memory has invalid source evidence")
                    elif source_event.kind == "npc.memory_contested":
                        hypothesis_id = payload.get("hypothesis_event_id")
                        counter_ids = payload.get("counter_event_ids")
                        if (not isinstance(hypothesis_id, str) or not hypothesis_id.strip()
                                or not isinstance(counter_ids, list) or not 1 <= len(counter_ids) <= 8):
                            raise ValueError("contested memory has invalid source evidence")
                        source_ids = [hypothesis_id, *counter_ids]
                    else:
                        source_ids = []

                    if (any(not isinstance(item, str) or not item.strip() for item in source_ids)
                            or len(source_ids) != len(set(source_ids))):
                        raise ValueError("memory evidence contains invalid or duplicate source IDs")

                    children = tuple(source_ids)
                    children_by_id[current_id] = children
                    active.add(current_id)
                    pending.append((current_id, True))
                    for child_id in reversed(children):
                        if child_id in active:
                            raise ValueError("memory evidence source lineage contains a cycle")
                        if child_id not in root_cache:
                            pending.append((child_id, False))

                return list(root_cache[event_id])

            cursor = len(self.__world.events) + 1 if before_sequence is None else before_sequence
            # Keep only the newest eligible page while still validating every
            # stored reference, including records older than the returned page.
            page: list[dict[str, Any]] = []
            eligible_count = 0
            for event_id in person.memories:
                found = event_by_id.get(event_id)
                if found is None:
                    raise ValueError("person memory references an unknown event")
                sequence, event = found
                if sequence >= cursor:
                    continue
                source_root_ids = resolve_source_roots(event.event_id)
                record = {
                    "sequence": sequence, "event_id": event.event_id,
                    "timestamp": event.timestamp, "kind": event.kind,
                    "cause": event.cause, "participants": list(event.participants),
                    "payload": event.payload,
                    "provenance": ("communication" if event.kind == "npc.memory_shared" else
                                   "observation" if event.kind == "npc.memory_observed" else
                                   "inference" if event.kind == "npc.memory_inferred" else
                                   "contestation" if event.kind == "npc.memory_contested" else
                                   "participant_event"),
                    "epistemic_status": event.payload.get("epistemic_status"),
                    "resolution_status": event.payload.get("resolution_status"),
                    "source_root_event_ids": source_root_ids,
                    "distinct_source_root_count": len(source_root_ids),
                    "confidence": None, "retention": "event_log_lifetime",
                }
                if event.kind == "npc.memory_contested":
                    hypothesis_id = event.payload["hypothesis_event_id"]
                    counter_ids = event.payload["counter_event_ids"]
                    hypothesis_roots = resolve_source_roots(hypothesis_id)
                    counter_roots: list[str] = []
                    for counter_id in counter_ids:
                        for root_id in resolve_source_roots(counter_id):
                            if root_id not in counter_roots:
                                counter_roots.append(root_id)
                    record["hypothesis_source_root_event_ids"] = hypothesis_roots
                    record["counter_source_root_event_ids"] = counter_roots
                page.append(record)
                eligible_count += 1
                if len(page) > limit:
                    page.pop(0)
            has_older = eligible_count > len(page)
            next_cursor = page[0]["sequence"] if has_older and page else None
            detached = json.loads(json.dumps(page, ensure_ascii=False, allow_nan=False))
            return {"person_id": person_id, "records": detached,
                    "total_memory_references": len(person.memories),
                    "returned_count": len(detached), "has_older": has_older,
                    "next_before_sequence": next_cursor}

    def read_clock(self) -> str:
        """Return the kernel's current timezone-aware world timestamp."""
        with self.__lock:
            return self.__world.clock.isoformat()

    def advance_world(self, minutes: int) -> AdvanceReceipt:
        """Advance authoritative simulation time by an exact whole-minute count."""
        self._require_non_negative_integer(minutes, "minutes")
        with self.__lock:
            start_time = self.__world.clock.isoformat()
            previous_event_count = len(self.__world.events)
            self.__world.advance(minutes)
            end_time = self.__world.clock.isoformat()
            final_event_count = len(self.__world.events)
            emitted = final_event_count - previous_event_count
            if emitted < 0:
                raise RuntimeError("world event log shrank during bridge advancement")
            return AdvanceReceipt(
                start_time=start_time,
                end_time=end_time,
                advanced_minutes=minutes,
                first_event_sequence=previous_event_count + 1 if emitted else None,
                last_event_sequence=final_event_count if emitted else None,
                emitted_event_count=emitted,
            )

    def read_events(self, after_sequence: int = 0, limit: int = 128) -> EventPage:
        """Read events after a one-based sequence cursor, in bounded pages.

        Pass the returned next_sequence as after_sequence on the next call.
        Sequence zero means no events have been consumed.
        """
        self._require_non_negative_integer(after_sequence, "after_sequence")
        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or not 1 <= limit <= self.MAX_EVENT_PAGE_SIZE
        ):
            raise ValueError(
                f"limit must be an integer between 1 and {self.MAX_EVENT_PAGE_SIZE}"
            )
        with self.__lock:
            event_count = len(self.__world.events)
            if after_sequence > event_count:
                raise ValueError("after_sequence cannot be ahead of the event log")
            end_sequence = min(event_count, after_sequence + limit)
            page = tuple(
                self._event_dto(
                    self.__world.events[index],
                    self._event_sequence(self.__world.events[index], index + 1),
                )
                for index in range(after_sequence, end_sequence)
            )
            return EventPage(
                events=page,
                next_sequence=end_sequence if page else after_sequence,
                has_more=end_sequence < event_count,
            )

    def read_snapshot(self) -> dict[str, Any]:
        """Return a detached JSON-compatible snapshot for controlled host reads.

        This is intended for bootstrap, diagnostics or full state rebuilds—not
        as a per-render-frame polling mechanism.
        """
        with self.__lock:
            return json.loads(self.__world.to_json())
