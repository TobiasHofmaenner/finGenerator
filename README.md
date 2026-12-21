# finGenerator

Parametric surfboard fin generator: a rider's weight, mounting system, print material and
hardest turn in, a 3D-printable fin set out (STEP / STL).

## Architecture

The project is built around one principle: **the fin engine is a library, not a website.**
Everything else (the web app, the simulation and search workers) is a consumer of that
library.

This public repository is the library, `fingen`:

- **Geometry:** outline curves, symmetric, flat-inside and cambered foil sections, the
  spanwise loft, tabs for four mounting systems (`docs/TAB-SYSTEMS.md`; generic names,
  descriptive compatibility only), STEP and STL export, fins split into halves that
  print flat.
- **Models:** an analytic model of one blade; a vortex lattice whose strips follow
  simulated section data; the set as placed on the board; a beam model for flex; loads
  on blade and tabs. Every formula is cited in `docs/PHYSICS.md`.
- **Search:** one blade against rider targets, and a thruster set designed from the
  rider alone (`fingen.optimize.design_set`).

The simulation (CFD) layer, the search worker and the web application are maintained in
separate private repositories.

## Model generations

A result records which generation of the model scored it (`fingen.generation`); numbers
of different generations are not comparable. **Generation 3** (locked 2026-12-21,
`v0.14.0`) designs a thruster as a set, with cambered side fins, from a rider's own turn.
It is a generation of the model: computed and simulated, checked against published
measurements where they exist, and not yet measured on its own printed fins or ridden.
What it is, what it is not and its known limits are in
[docs/GEN3-SCOPE.md](docs/GEN3-SCOPE.md).

## Documentation

- [docs/PHYSICS.md](docs/PHYSICS.md): the math the generator implements, every formula cited
- [docs/GEN3-SCOPE.md](docs/GEN3-SCOPE.md): generation 3, its inventory, features and limits
- [docs/GEN3-PLAN.md](docs/GEN3-PLAN.md): the work package and its decisions, as they were taken
- [docs/SOURCES.md](docs/SOURCES.md): verified annotated bibliography
- [docs/TAB-SYSTEMS.md](docs/TAB-SYSTEMS.md): the mounting systems
- `bench/`: every study behind a number, each with its own record

## 3D printing

Field-tested so far with **PET-CF** and **PAHT-CF**, both structurally usable. Printing
material is an input: stiffness and strength come from the material's card
(`fingen.materials`, datasheet values until a print has been measured), and the
structural checks are read against it.

## License

Apache-2.0, see [LICENSE](LICENSE). The core is and will remain open source.
