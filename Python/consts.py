"""Edit these settings before starting the Jerusalem map display."""

from pathlib import Path


# Map and display
MAP_FILE = Path(__file__).parent / "assets" / "Jerusalem_location_map_with_titles.png"
BACKGROUND_COLOR = (0, 0, 0)
FRAMES_PER_SECOND = 60

# Destination and walk
DESTINATION = (328, 478)  # Original map pixels, measured from the top-left corner.
WALK_SECONDS = 10.0
DESTINATION_SECONDS = 5.0  # Time spent blinking at the destination after each walk.
PATH_RANDOMNESS = 0.8  # 0 is straight, 1 gives the strongest wandering.
PATH_WAYPOINTS = 8  # Number of intermediate points before rounding the turns.

# Blinking dot
DOT_COLOR = (235, 0, 34)  # RGB, with each channel from 0 to 255.
DOT_RADIUS = 12  # Original map pixels.
BLINK_WHILE_WALKING = False  # The dot always blinks at the destination when visible.
BLINK_ON_SECONDS = 0.7  # Includes the fade in and fade out.
BLINK_OFF_SECONDS = 0.3
FADE_IN_SECONDS = 0.1
FADE_OUT_SECONDS = 0.1

# Trail
HIDE_TRAIL_WHEN_SIGNAL_LOST = False  # False keeps already received dots visible as they fade.
TAIL_LENGTH = 20  # Maximum number of previous dots. Set to 0 to hide the trail.
TAIL_DOT_INTERVAL = 0.4  # Seconds to wait after recording each trail dot.
TAIL_DOT_RADIUS = 10  # Original map pixels.
TAIL_OPACITY = 1  # Maximum opacity, from 0 to 1.

# Arrow keys and crosshair
ARROW_STEP_PIXELS = 4  # Original map pixels per arrow-key press.
CROSS_SECONDS = 2.0  # Crosshair display time after the last arrow-key press.
CROSS_RADIUS = 20  # Original map pixels.
CROSS_COLOR = (255, 255, 255)
CROSS_OUTLINE_COLOR = (20, 20, 20)
