# Sensors, cameras, antennas, and small switches

43 parts all over the car, and the layers of the instruments. `blender/make.sh sensors`.

- **Where each sits**: antennas, key antennas, buzzer, receiver, and noise filter from the catalog's drawings of the whole car, through `blender/drawing.py` (± 60 mm). The same camera puts the roof antenna's foot 35 mm from where photos have it. The rest stands beside what its drawing shows it on. Then `uv run blender/room.py free` gave the nearest place with room.
- **Shapes from photos**: radar, both cameras, both oxygen sensors. All others are drawn as their kind looks.
- **Some lie inside something that's drawn as a solid block**: the front camera under its cover, and the noses of the oxygen sensors. `blender/overlaps.json` says so.
- **Don't move yet**: the rear camera with the tailgate, the mirror switch with the door, and the height sensor's rod with the rear arm.
- **Left out**: the instruments' whole (`dash-meter` in `dashboard` is that), the camera's cover (`windshield-camera` in `cabin-trim`), the spiral cable behind the steering wheel (no room between the column's covers as they're drawn), and a navigation computer, which this car doesn't have.
