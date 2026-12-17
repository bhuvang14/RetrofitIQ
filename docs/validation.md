# Validation status

**Not validated.** No observed flood extents, depths, drain levels or road closures have been compared with the model. What follows is a qualitative plausibility check against public reports, retrieved 2026-12-17. It is not calibration and it does not show that the model is accurate.

## Public reports found

| Report | Published | What it says |
|---|---|---|
| [TheNewsMinute, flooding in Koramangala](https://www.thenewsminute.com/amp/story/karnataka/rotting-furniture-sewage-flooded-homes-how-rain-has-spelled-doom-bengalurus-koramangala) | 4 October 2017 | Repeated flooding in Koramangala 4th Block. A resident "behind the 80 feet road" says water "from the overflowing drain in that area starts to flood our roads". |
| [TheNewsMinute, lost lakes and encroached drains](https://www.thenewsminute.com/amp/story/karnataka/lost-lakes-encroached-drains-why-some-parts-bengaluru-flooded-worse-others-70334) | 21 October 2017 | ST Bed Layout and Ejipura in Koramangala were lake beds; ST Bed Layout is named among the worst-hit areas. |
| [Citizen Matters, vulnerable stormwater drain list](https://citizenmatters.in/bengaluru-rain-flooding-stormwater-drains-vulnerable-areas-list-46205) | 5 June 2020 | From BBMP's list: "Sony Signal in Koramangala (500 m)" as a vulnerable stormwater drain spot. |
| [Business Today, September 2022 rain](https://www.businesstoday.in/amp/trending/story/bengaluru-rains-new-water-themed-park-called-blunder-la-say-netizens-346373-2022-09-05) | 5 September 2022 | Koramangala among the areas affected. No street, block or drain is named. |

## Comparison with the model

Model run: the mapped corridor, 30 mm in one hour, no upgrades.

| Model flags | Reported | Reading |
|---|---|---|
| Drains D1 and D2 fail and D3 is stressed; D1, D2, D3, D4 and D6 spill | A drain overflowing "behind the 80 feet road" (2017) | Same kind of event, but the report does not say which drain or where. |
| Four road points blocked (6th Cross Road, Sri Rama Temple Road, 17 D Main Road and an unnamed road), 325 to 450 m from Sony World Signal | A vulnerable drain spot with a 500 m radius at "Sony Signal" (2020) | Inside the radius, but see below. |
| Koramangala Poly Clinic and Everest High School lose road access | Nothing found about either place | Cannot be checked. |

**Why this proves little.** Taking "Sony Signal" to be the OpenStreetMap node "Sony World Signal" (our assumption), a 500 m circle around it contains 4 of the 7 modelled drain points, 10 of the 11 road points and 3 of the 4 facilities. Almost any result would fall inside it. The other reports name an area, not a street. So the reports do not contradict the model, and they cannot support it either: they cannot separate a right answer from a wrong one at the scale the model works at.

## Not obtained

- A BBMP or KSNDMC flood-prone point list for the September 2022 floods with exact locations.
- Dated 2022 or 2024 reports naming streets inside the corridor.
- Deccan Herald pages that refused automated access; none of their content is used.

**TODO (human):** get the BBMP/KSNDMC flood-prone location list, or ward-level complaint records, and local knowledge of which corridor streets flooded and at what rainfall. See `TODO-human.md`.
