"""Where the heater box and the blower case lie, for their own build and for the ducts' (assemblies/climate-ducts). Car's millimeters."""
X = 152  # half of the heater box's width inside
# Its openings, by (z, y): each as wide as the box.
FACE = {'z0': 872, 'z1': 932, 'y': 894}
DEFROST = {'z0': 1010, 'z1': 1082, 'y': 894}
FOOT = {'y0': 777, 'y1': 812, 'z': 868}
# The channel behind the rear wall that leads warm air to both sides and down to the rear passengers.
CHANNEL = {'back': 838, 'top': 818, 'low': 770, 'bottom': 508, 'half': 62}
# The fan: its shaft, and the vertical room of its wheel.
FAN = {'x': -328, 'z': 972, 'low': 583, 'high': 671, 'r': 76}
FILTER = {'x': -329, 'y': 775, 'z': 975, 'wide': 215, 'long': 194, 'high': 29}
DRUM = {'y': 806, 'z': 985, 'r': 84}
