# White city: third-party assets and credits

Everything else (city, streets, taxi cabin, wheel, watch, chain, lighting, camera) is built in code in this folder.

## Cars: "Generic passenger car pack" by Comrade1280 (CC BY 4.0)
- https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5
- Licence: Creative Commons Attribution 4.0, http://creativecommons.org/licenses/by/4.0/
- Used as `assets/cars.blend` (one joined mesh per car, extracted by `carlib.py`), repainted; the hero taxi and the traffic.
- Video description line:
  "Generic passenger car pack" (https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5) by Comrade1280 is licensed under Creative Commons Attribution (http://creativecommons.org/licenses/by/4.0/). Cars repainted and modified.

## Hands: "Hand Topology Study" by Johnson Martin (CC BY 4.0)
- https://sketchfab.com/3d-models/hand-topology-study-de4f151a05494152b4c213ccafc4f646
- Licence: Creative Commons Attribution 4.0, http://creativecommons.org/licenses/by/4.0/
- Used as `assets/hands/martin_hand_raw.npz` (vertices and faces only; see `assets/hands/CREDITS.txt`), via `mq/handmodel.py`.
- Video description line:
  "Hand Topology Study" (https://sketchfab.com/3d-models/hand-topology-study-de4f151a05494152b4c213ccafc4f646) by Johnson Martin is licensed under Creative Commons Attribution (http://creativecommons.org/licenses/by/4.0/). Hand mesh re-fitted, mirrored and rigged for the mannequin.

## Mannequin body and clothes: MakeHuman (CC0)
- MakeHuman 1.1 system assets (base mesh `mq/assets/base.obj`, morph targets, the `male_casualsuit06` and `shoes06`
  garments), relicensed CC0 by the MakeHuman team in 2020. http://www.makehumancommunity.org/
- `mhdata/` holds only the subset the driver reads, taken from the Ubuntu package
  makehuman-data_1.1.1-1.2_all.deb (`mhdata/targets.npz` keeps only the targets used).
- No credit is required; optional line: Mannequin body and clothing from MakeHuman (CC0).
