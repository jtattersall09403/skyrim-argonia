"""The placing tool: a layout's things put into a room from the room's and the things' real triangles.

One package, run whole in the owner's city kit's interpreter (it has Embree and shapely, and imports our own
`tools.places` modules); the kit's repo is read, never written. CONTRACT.md beside this file gives the frames, the
units and the records the modules share:

    assets      one record per model and per held base: feet, tops, sides, markers, collision
    assemblies  makers' arrangements with full local transforms, each proved by a round trip
    scene       every piece of a room with its identity, its triangles and where it came from
    survey      the bare room measured once: its surfaces, its floors, its wall faces
"""
