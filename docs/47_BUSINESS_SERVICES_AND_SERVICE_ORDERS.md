# Business Services and Service Orders / Servizi e ordini delle imprese

## Scope
The reference kernel supports a service catalogue alongside physical products. A business may offer a service at its own price. A customer books and prepays; the booking becomes a persistent queued order. A qualified employee of that business can be assigned. The business has a bounded service queue and bounded concurrent service capacity; each worker can handle at most one active service order. A deterministic FIFO dispatcher can assign the next queued order to the first eligible available worker. Required stock materials are consumed when work starts. Work advances in simulated minutes and the order completes at its authored duration.

## Lifecycle
1. Add a Service with category, duration, optional skill requirement and material quantities.
2. Offer it through a Business at a positive integer-cent price.
3. Book while the business is active and open. Payment is transferred to the business at booking.
4. Assign a worker employed by that business. Skill and material requirements are checked before stock is consumed.
5. Advance work in simulated minutes. Completion is recorded at the configured duration.
6. A queued order can be cancelled; the business refunds the customer through the shared transaction ledger. Once work has started, cancellation/refund is not yet supported.

## Persistence and validation
Service definitions, business offers, service/queue capacity, orders, assigned workers, elapsed work, payment/refund transaction references and order counters are saved in schema v9. Schema v7 snapshots migrate to v8 and schema v8 snapshots migrate to v9. Load-time validation checks catalogue, business, customer, worker and ledger references.

## Limits
This is a deterministic first implementation. It does not yet model appointment calendars, staff capacity, queues and wait-time estimates, customer no-shows, deposits, partial refunds, quality scoring, warranty/rework, service-specific tools beyond consumable inventory, dynamic prices or NPC-driven service demand. Service completion currently uses an explicit simulation call rather than an autonomous staff work planner.

## Acceptance coverage
- Booking debits the customer and credits the business once.
- Assignment requires an employee of the provider and any required skill.
- Required materials are consumed only after all assignment checks pass.
- Service progress cannot exceed duration and completes at the correct simulated time.
- Queued cancellation refunds the original price; duplicate cancellation is rejected.
- Orders survive save/load during active work.
- Queue capacity prevents overbooking; business capacity limits simultaneous jobs; a worker cannot be double-booked; FIFO dispatch selects eligible staff.
- The sample workshop offers a bicycle repair service, uses a qualified technician and consumes one repair kit.
