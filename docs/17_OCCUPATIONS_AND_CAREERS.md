# Occupations and Careers / Professioni e carriere

**Status:** PROPOSED — extensible occupation framework and initial taxonomy.

## 1. Design principles

The long-term catalogue target is hundreds of roles and specializations. This does not mean every role receives a unique bespoke simulation on day one. Each occupation is a data definition and receives an explicit simulation depth.

Work must be a genuine life system: it affects time, money, skills, relationships, health, reputation, business activity and the wider local economy. It must not be a menu that simply converts hours into currency.

## 2. Occupation definition schema

Each role definition should support:
- stable occupation ID and localized display name;
- sector, sub-sector and specialization;
- employment type: employee, contractor, freelance, casual, owner/operator, public service or unpaid care;
- qualification and legal eligibility requirements;
- skill requirements and learnable skills;
- workplace type and location category;
- schedule pattern, shift rules and flexibility;
- task templates and performance evaluation;
- pay model: hourly, salary, per-task, commission, profit share or variable income;
- expenses, equipment and uniform requirements;
- risks, fatigue and relevant safety constraints;
- progression routes and transferable experience;
- social contacts and institutional links;
- simulation tier and content dependencies.

Data validation must reject missing identifiers, invalid pay ranges, circular progression prerequisites and references to unknown skills.

## 3. Sector taxonomy / Tassonomia dei settori

The initial taxonomy should include, at minimum:

1. Agriculture, farming, animal care, fisheries and forestry.
2. Extraction, quarrying and natural resources.
3. Manufacturing, assembly, food production and industrial operations.
4. Construction, architecture, engineering, installation and maintenance.
5. Energy, water, sanitation, waste and environmental services.
6. Transport, driving, aviation, maritime, rail and logistics.
7. Retail, wholesale, sales, customer service and repair shops.
8. Food service, restaurants, cafés, catering and hospitality.
9. Tourism, accommodation, travel services and guiding.
10. Healthcare, dentistry, pharmacy support, rehabilitation and care.
11. Education, childcare, training and academic research.
12. Science, laboratories, technology and product development.
13. Software, IT operations, cybersecurity, telecoms and digital services.
14. Finance, accounting, insurance, banking and administration.
15. Law, mediation, compliance and public administration.
16. Public safety, emergency response and civil protection.
17. Domestic services, cleaning, maintenance and personal services.
18. Media, journalism, publishing, marketing and communications.
19. Arts, design, music, film, performance and entertainment.
20. Sport, coaching, fitness and recreation.
21. Property, facilities, real estate and building management.
22. Consulting, entrepreneurship, independent trade and business ownership.
23. Community organizations, charities and social support.
24. Household labour, unpaid care and family business activity.

This is a taxonomy seed, not a closed list. Every sector must allow further sub-sectors and local specializations.

## 4. Career lifecycle

A career can move through:
- discovery and entry;
- application, interview or client acquisition;
- onboarding and training;
- probation or supervised practice;
- routine work and performance;
- specialization or promotion;
- leave, unemployment or career interruption;
- retraining and transfer;
- retirement or permanent exit, depending on the life model.

Not every occupation needs every stage. A freelance artist, a public employee and a tradesperson should not be forced into the same career ladder.

## 5. Work activity loop

A work session can involve:
1. check schedule and obligations;
2. travel to workplace or client;
3. prepare tools, materials or information;
4. perform a task with quality/time/skill constraints;
5. interact with coworkers, customers or supervisors;
6. resolve interruptions and changing demands;
7. record outcome and payment;
8. update fatigue, skills, relationships and business state.

The first slice should implement only a few task templates deeply, such as a service shift, a delivery/logistics task and a repair/maintenance task. The framework must support adding new definitions without custom code for each occupation.

## 6. Business ownership

Business simulation should include:
- legal/operational status;
- premises and opening hours;
- staff roles and shifts;
- suppliers and stock abstraction;
- service quality and customer demand;
- operating costs, revenue and cash flow;
- maintenance and compliance obligations;
- owner decisions and delegated management.

The first version can use simplified ledgers and stock categories. Exact individual item tracking is not required for every business.

## 7. Labour market and local economy

Jobs should be created by actual local demand and employer capacity, not infinite job boards. A business can have vacancies, applicants, staffing constraints and changing demand. Distant regions can use aggregate employment models.

The player may discover opportunities through notices, contacts, websites, agencies, direct applications or starting a business. Avoid a single universal “career menu” as the only route.

## 8. Fairness and simulation safeguards

- Do not map personal identity traits to deterministic competence or job suitability.
- Do not make a single career or income level the only viable success path.
- Model discrimination or institutional barriers only as contextual world phenomena if included, never as an endorsement or fixed stereotype.
- Ensure unpaid care and household labour are recognized as meaningful work in the simulation.
- Provide pacing options for repetitive work tasks without erasing their economic and social consequences.

## 9. Initial content prioritization

Priority A — vertical slice: a service job, a logistics/delivery task, a maintenance/repair task, a simple self-employed activity.

Priority B — early expansion: retail, hospitality, office administration, education, healthcare support, construction trades, transport, creative work.

Priority C — long-term: specialist science, complex public institutions, advanced industry, aviation/maritime, high-complexity finance and large enterprise management.

Priorities are production sequencing, not a hierarchy of social value.

## 10. Acceptance tests

- Occupations load from data definitions and localized strings.
- New occupation variants can be added without modifying core career code.
- Qualification and skill requirements are evaluated consistently.
- Work schedules interact with travel and world time.
- Payments, expenses and employer/business ledgers reconcile.
- Career interruption and retraining preserve relevant history.
- NPC employment affects schedules, workplace occupancy and local demand.
