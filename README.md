# Minchu video factory

Short Kannada cartoon films for children, made entirely in code on a Mac: Blender draws the
picture, open voice models speak the lines, an open music model writes the music, and a set of
checks measures the physics before anyone watches. The hero is Minchu (ಮಿಂಚು), an 11-year-old who
weaves things out of light with the help of his friends Chukki, Kitti and the puppy Biscuit.

- **How it works, and how to set up a Mac:** [`FACTORY.md`](FACTORY.md)
- **Instructions for Claude Code sessions:** [`CLAUDE.md`](CLAUDE.md)
- **The story world and the episodes:** [`series/minchu/`](series/minchu/)
- **Every mistake made so far, and what stops it coming back:** [`series/CORRECTIONS.md`](series/CORRECTIONS.md)
- **Episode 1:** [`series/minchu/e01_bus_and_bridge/`](series/minchu/e01_bus_and_bridge/), with the
  draft films in its `build/` folder.

The first command to run is `tools/.venv/bin/python tools/factory.py status`.

Some things are not in this repository and must be fetched once (see "Setting up a Mac" in
`FACTORY.md`): the Python environments, the 10 GB music model, and the recorded sound effects,
whose licence does not allow passing the files on.
