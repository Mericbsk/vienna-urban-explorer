# Vienna Urban Explorer — product and validation plan

## 1. Decision and research

The product hypothesis is a scenario comparison workspace for planners and property or community teams. It estimates how access to mapped play spaces changes when one site closes or a hypothetical site is added. Nearby transit and water points provide context. A user can inspect the data behind each estimate.

This is a prototype. A global first cannot be established. TU Wien already offers a Vienna accessibility explorer with age groups, POI filters and heatmaps (https://15mc.geo.tuwien.ac.at/). Playscapes maps playground access globally (https://playgroundresearch.org/try-playscapes-a-new-global-playground-map/). The proposed difference is the specific closure/addition comparison and exportable evidence, which still needs customer and competitor validation.

## 2. Audience and business validation

Initial users are district planners, planning consultancies and community organizations. Interview at least five prospective users about a recent closure or proposed site, current workflow, decision criteria and willingness to pay. Test a sample report with them. A paid pilot, procurement, accessibility validation and legal review are separate steps. No revenue or uniqueness claims are made.

## 3. Data and provenance

Use City of Vienna WFS layers BEZIRKSGRENZEOGD, SPIELPLATZPUNKTOGD, TRINKBRUNNENOGD and HALTESTELLEWLOGD. Endpoint https://data.wien.gv.at/daten/geo . Store normalized coordinates, identifiers, source URLs, capture timestamps, source record counts and checksums. Read each layer's terms and retain attribution. City terms https://digitales.wien.gv.at/ogd-nutzungsbedingungen/ require “Datenquelle: Stadt Wien – data.wien.gv.at”. Check individual dataset licenses for CC BY-NC restrictions before commercial use. Source links are displayed in the app. Do not silently substitute synthetic data if refresh fails.

## 4. Method

Project coordinates to a local equirectangular plane centered on Vienna for display and approximate straight-line distances. Use a regular 500 m grid clipped by district polygons. For each cell center compute nearest mapped playground and approximate distance to transit and selected drinking-water types. A closure excludes one playground ID globally. A proposed site adds a hypothetical point. Compare nearest distances before and after against a user-selected threshold. Distances are straight-line estimates and omit streets, barriers, entrances, opening hours, seasonality, capacity and population. No claim about actual walking time, safety, disability access or demand. Water types are filtered to drinking-water types only. Grid counts are not people or households.

## 5. Interface

Show district outlines, colored grid cells, legend and map controls. Select a playground to simulate closure, or place a candidate on the map. Show baseline and scenario counts, affected cells, distance change and selected cell details. Toggle context layers. Export scenario parameters and aggregate results as JSON. Provide data freshness and limitations in the UI. Work offline using a captured snapshot.

## 6. Verification

Test geographic distance, polygon holes, nearest selection, exclusion, hypothetical sites, zero and boundary thresholds, invalid coordinates, data counts and reproducibility. Compare sample distances against independently calculated values. Validate API responses and browser interactions. Confirm a known closure cannot improve access and a new site cannot worsen it. Test all three projects independently. Review captured data and licensing before any public deployment.

## 7. Release gates

Prototype acceptance requires a real snapshot, explicit attribution and limitations, passing tests, reproducible scenarios and a working local UI. Commercial release additionally requires independent domain review, actual walking-network validation, user interviews, privacy and licensing review, accessibility testing, hosting and operational planning. No zero-defect guarantee is possible.

## 8. Follow-on projects

Knowledge Galaxy will visualize source-linked relationships extracted from user-provided documents with editable nodes and edges. Process Replay Studio will replay event logs, calculate case durations and compare bottlenecks. Both will include fictional examples, documented assumptions and automated tests.

## 9. Additional competitor findings

- [UrbanFootprint](https://urbanfootprint.com/blog/sustainable-cities/a-walk-in-the-park-with-urbanfootprint/) describes park accessibility analysis and scenario planning.
- [Esri](https://www.esri.com/arcgis-blog/products/arcgis-desktop/analytics/locating-a-park-through-suitability-analysis) demonstrates park suitability and network-based access analysis.
- [ANYWAYS](https://www.anyways.eu/) offers transport closure scenarios.

These establish substantial overlap with the general concept. The prototype's narrower Vienna play-space comparison and simple evidence export are a positioning hypothesis. Validate it through interviews and a feature-by-feature review before investing in commercialization.
