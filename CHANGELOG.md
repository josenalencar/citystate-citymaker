# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [1.1.1] - 2026-12-24

### Fixed

- Citymaker loads again with Update 2.0 of the game, which came out on the same evening as 1.1.0. It stopped with "Citymaker failed to load" before.
- Fences, paths and their preview use the new fence tool of Update 2.0.
- Workplaces are laid out correctly after the game's own park tool was used.

## [1.1.0] - 2026-12-23

### Added

- Squares and market squares on slopes: levels joined by stairs, with walls and railings along the rest.
- Car parks, shops, yards, sports grounds and cemeteries on uneven ground stay flat, with walls set back from the edge and a railing wherever someone could fall.
- Retail parks grow with the ground: from one row of shops to large stores with wings, restaurants and a service yard behind.
- Truck and container yards with warehouses, docks, a roofed gate and fuel pumps, and a log yard with a saw shed. Lorries drive in and out, and containers, trailers and log piles come and go with them.
- More to find in every kind of place: play areas, splash pads, pavilions and food trucks in parks, parterres and topiary in formal gardens, a visitor centre and lookout tower in reserves, stalls on market squares, a farm stand on orchards, a pool on large campsites, a boat shed and lift in marinas, a stage by the river, a substation on wind farms.
- People who live near a place visit it more often, walk through it and sit on its benches, steps, stands and beach chairs.
- Puddles, oil and tyre marks on paving, and a little rust on sheds and containers.
- While drawing: the length of each side, the angle of each corner and the size of the area. Corners catch on the edge of a road (hold Alt to stop that).

### Changed

- Orchards are planted in close rows with grass between them.
- Nature reserves have wooden boardwalks, with a lookout tower or a timber shelter in the middle instead of a bandstand.
- All water in the places has the same dark blue.
- Squares and market squares have a third of the lamp posts they had.
- The Points button is now called Draw and comes first. After painting it becomes Edit corners.
- When the ground is too steep, the message says how much height is allowed and which places follow the hill.

### Fixed

- No more thin strips of grass between paved rows in retail parks.
- Places no longer drain the budget. The game was billing every slab, kerb and lamp each month as a separate prop, which could add up to thousands for one place. Public places now cost $20 a month per 200 m² (nature reserves a quarter of that), at most $1,200 each, rising with the city's wage level. Farms, yards, shops, car parks, marinas, campsites, golf courses, solar and wind farms have no upkeep.
- Building a place costs about a quarter of what it did, and the monthly cost is shown before you build.
- Working places such as truck yards no longer raise the land value around them.
- Removing the mod no longer stops a city from loading. Everything built with Citymaker disappears and the city goes on. If you install it again later, you start from scratch. **Open and save an older city once with 1.1 before you remove the mod.**
- The Citymaker button no longer jumps to the right, sometimes out of sight, while the menu slides open or is scrolled.
- A city still loads, with the right seats, after another mod with models is removed.
- Beach loungers face the water, also on beaches you already built.
- The preview of a large farm no longer slows the game down while you draw or reshape it.
- Car park previews on uneven ground no longer show stepped slabs with grass between them, and flat paving no longer throws a dark line along its joints.

### Not tested

- Windows with ray tracing or DLSS. The mod is made and tested on a Mac. If something looks wrong there, please leave a comment with a picture.

## [1.0.2] - 2026-12-23

### Fixed

- Mods Panel no longer takes the buttons out of the drawing bar (Paint, Erase, Points, Fence, Clear).
- Keys shared with other mods (G, N, [ and ] by default) only work for Citymaker while its tool is open. The other mods get them back when it closes.
- The Citymaker button stays in its place in the menu instead of moving back and forth.
- With a Better Bulldozer filter on, the bulldozer removes single pieces instead of the whole place.
- With Adaptive Menu Scrollbar installed, the Citymaker button stays in the row that it scrolls.

## [1.0.1] - 2026-12-23

### Fixed

- The Citymaker button no longer ends up under the buttons of other mods in Parks & Decoration. It moves to the next free place in the row.
- The drawing bar (Paint, Erase, Points, Clear, Build) no longer covers the menu or leaves the screen at large interface sizes.

## [1.0.0] - 2026-12-22

First release, made for Citystate Metropolis Early Access v1.2.

### Added

- 21 kinds of places with 80 designs, laid out for the outline you draw.
- Drawing point by point or with a brush, with a full preview before you build.
- Preview that follows slopes and hides existing trees until you build or cancel.
- Entrances you can drag along the road, and fences you can switch.
- Farms, yards and retail parks that work as workplaces, and car parks that cars use.
- One click with the bulldozer removes a whole place.

[1.1.0]: https://github.com/josenalencar/citystate-citymaker/releases/tag/v1.1.0
[1.0.2]: https://github.com/josenalencar/citystate-citymaker/releases/tag/v1.0.2
[1.0.1]: https://github.com/josenalencar/citystate-citymaker/releases/tag/v1.0.1
[1.0.0]: https://github.com/josenalencar/citystate-citymaker/releases/tag/v1.0.0
