<p align="center"><img src="docs/images/logo.png" width="160" alt="Citymaker logo"></p>

# Citymaker

A mod for [Citystate Metropolis](https://store.steampowered.com/app/2828020/). Draw an area and it becomes a finished place: a park, a farm, a marina, a stadium. You see it before you build it.

**[Get it on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3861279626)** · [Watch the trailer](https://youtu.be/qgzy84bnMRU) · [Changelog](CHANGELOG.md) · [Report a bug](https://github.com/josenalencar/citystate-citymaker/issues/new/choose)

![Four places built with Citymaker](docs/images/hero.jpg)

## How to use it

1. Open Parks & Decoration, click the Citymaker button at the end of the row and choose a kind of place.
2. Click around the area to draw its outline, or paint it with a brush.
3. Press `N` until you like the design.
4. Press `Enter` to build.

![The preview inside the outline](docs/images/preview.jpg)

| Key | What it does |
|---|---|
| `N` | Next design |
| `G` | Entrances: drag to move, right-click to remove |
| `H` | Fence on or off |
| `J` | Next fence |
| `[` `]` | Brush size |
| `Enter` | Build |

The bulldozer removes a whole place in one click. Riverside walks, marinas and beaches need water next to the area. Farms, yards and retail parks need a road, and they are real workplaces.

## The places

There are 21 kinds and 80 designs.

| Group | Kinds |
|---|---|
| Green | parks, formal gardens, nature reserves, golf courses, campsites, cemeteries |
| City | squares, market squares, sports grounds and stadiums, retail parks, car parks |
| Water | marinas, riverside walks, beaches |
| Country | farms, orchards and vineyards, livestock farms |
| Industry and energy | container and truck yards, timber yards, solar farms, wind farms |

| | |
|---|---|
| ![Stadium](docs/images/stadium.jpg) | ![Marina](docs/images/marina.jpg) |
| ![Rice farm](docs/images/rice.jpg) | ![Beach](docs/images/beach.jpg) |

## Install

**Steam Workshop (recommended):** subscribe on the [Workshop page](https://steamcommunity.com/sharedfiles/filedetails/?id=3861279626). Steam keeps it up to date.

**By hand:** download the zip from [Releases](https://github.com/josenalencar/citystate-citymaker/releases) and unpack the `SceneryStudio` folder into the game's `Mods` folder. Don't use both at once.

Version 1.0.0 was made for Early Access v1.2 of the game. Keep a copy of your save before you add or remove any mod.

**Removing the mod:** everything built with it disappears and the city goes on. If you install it again, you start from scratch. A city last saved with version 1.0 must first be opened and saved once with 1.1.

## Build it yourself

You need the game, the .NET SDK 8 or later, Blender 5.x and Python 3. `tools/build.sh` explains the four paths it asks for and does the rest.

| Path | What is there |
|---|---|
| `core/` | the planner: turns an outline into paths, props and trees. Plain C#, no game code |
| `src/` | the mod: tool, drawing, preview, building, workplaces, bulldozer |
| `runner/` | runs the planner without the game, to check many outlines |
| `mod/` | manifest, icons and the list of props |
| `tools/blender/` | scripts that model the props |

The internal name is still `SceneryStudio`, from before the mod got its name.

## Credits and licence

Made by José Alencar, with help from Claude (Anthropic) on the code and the models. The idea comes from the Placemaker mod for Cities: Skylines II. Citymaker is a separate mod with its own code and models, and is not connected to that mod or its author.

The code, models and item definitions are under the [MIT licence](LICENSE). Citystate Metropolis, its textures and its meshes belong to their owners. They are not in this repository, and this mod is not made or endorsed by the game's developer.
