"""Fullscreen Jerusalem map and keyboard-controlled animation for the exhibit."""

import argparse
from bisect import bisect_right
from collections import deque
from itertools import accumulate, pairwise
import math
import random
import time

import pygame

if __package__:
    from . import consts
else:
    import consts


ARROW_DIRECTIONS = {
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
}


def clamp_point(point, size):
    return tuple(max(0, min(value, limit - 1)) for value, limit in zip(point, size))


def interpolate(first, second, fraction):
    return tuple(a + (b - a) * fraction for a, b in zip(first, second))


class Route:
    def __init__(self, points):
        self.points = points
        segment_lengths = (math.dist(first, second) for first, second in pairwise(points))
        self.distances = list(accumulate(segment_lengths, initial=0.0))

    def position(self, fraction):
        if fraction <= 0:
            return self.points[0]
        if fraction >= 1 or self.distances[-1] == 0:
            return self.points[-1]

        distance = self.distances[-1] * fraction
        index = bisect_right(self.distances, distance)
        before, after = self.distances[index - 1:index + 1]
        segment_fraction = (distance - before) / (after - before)
        return interpolate(self.points[index - 1], self.points[index], segment_fraction)

    def redirect(self, fraction, destination, size):
        """Shift the untraveled part of the route toward the new destination."""
        remaining = self.distances[-1] * (1 - fraction)
        if remaining <= 0:
            return Route([self.position(fraction), destination])

        cutoff = self.distances[-1] - remaining
        shift_x = destination[0] - self.points[-1][0]
        shift_y = destination[1] - self.points[-1][1]
        points = [self.position(fraction)]
        for distance, (x, y) in zip(self.distances, self.points):
            if cutoff < distance < self.distances[-1]:
                weight = (distance - cutoff) / remaining
                points.append(clamp_point((x + shift_x * weight, y + shift_y * weight), size))
        points.append(destination)
        return Route(points)


def random_route(size, destination):
    width, height = size
    min_start_distance = math.hypot(width - 1, height - 1) * 0.25
    candidates = [(random.randrange(width), random.randrange(height)) for _ in range(12)]
    start = next(
        (point for point in candidates if math.dist(point, destination) >= min_start_distance),
        max(candidates, key=lambda point: math.dist(point, destination)),
    )
    reach = min(size) * 0.32 * consts.PATH_RANDOMNESS
    points = [start]
    for index in range(1, consts.PATH_WAYPOINTS + 1):
        fraction = index / (consts.PATH_WAYPOINTS + 1)
        x, y = interpolate(start, destination, fraction)
        offset = reach * math.sin(math.pi * fraction)
        waypoint = x + random.uniform(-offset, offset), y + random.uniform(-offset, offset)
        points.append(clamp_point(waypoint, size))
    points.append(destination)

    # Round the turns by cutting each corner, keeping the exact start and end.
    for _ in range(3):
        rounded = [start]
        for first, second in pairwise(points):
            rounded.extend((interpolate(first, second, 0.25), interpolate(first, second, 0.75)))
        rounded.append(destination)
        points = rounded
    return Route(points)


class Animation:
    def __init__(self, size, destination, now):
        self.size = size
        self.destination = destination
        self.signal_visible = False
        self.trail = deque(maxlen=consts.TAIL_LENGTH)
        self.start_cycle(now)

    def start_cycle(self, now):
        self.cycle_start = now
        self.route_start = 0.0
        self.route = random_route(self.size, self.destination)
        self.next_trail_sample_at = now

    @property
    def visible_trail(self):
        if self.signal_visible or not consts.HIDE_TRAIL_WHEN_SIGNAL_LOST:
            return self.trail
        return ()

    def set_signal_visible(self, visible, now):
        if visible == self.signal_visible:
            return

        self.signal_visible = visible
        if visible:
            self.next_trail_sample_at = now
        elapsed = self.advance(now)
        if not visible and consts.TAIL_LENGTH:
            final_sample = (now, self.head_position(elapsed))
            if not self.trail or self.trail[-1] != final_sample:
                self.trail.append(final_sample)

    def route_fraction(self, elapsed):
        return (elapsed - self.route_start) / (consts.WALK_SECONDS - self.route_start)

    def advance(self, now):
        elapsed = now - self.cycle_start
        cycle_duration = consts.WALK_SECONDS + consts.DESTINATION_SECONDS
        if elapsed >= cycle_duration:
            elapsed %= cycle_duration
            self.start_cycle(now - elapsed)

        if consts.TAIL_LENGTH:
            if self.signal_visible and elapsed < consts.WALK_SECONDS and now >= self.next_trail_sample_at:
                self.trail.append((now, self.head_position(elapsed)))
                self.next_trail_sample_at = now + consts.TAIL_DOT_INTERVAL
            lifetime = consts.TAIL_LENGTH * consts.TAIL_DOT_INTERVAL
            while self.trail and now - self.trail[0][0] >= lifetime:
                self.trail.popleft()
        return elapsed

    def move_destination(self, destination, now):
        elapsed = self.advance(now)
        if elapsed < consts.WALK_SECONDS:
            self.route = self.route.redirect(self.route_fraction(elapsed), destination, self.size)
            self.route_start = elapsed
        self.destination = destination

    def head_position(self, elapsed):
        if elapsed >= consts.WALK_SECONDS:
            return self.destination
        return self.route.position(self.route_fraction(elapsed))

    def head_alpha(self, elapsed):
        if consts.BLINK_WHILE_WALKING or elapsed >= consts.WALK_SECONDS:
            return blink_alpha(elapsed)
        return 255


def blink_alpha(elapsed):
    phase = elapsed % (consts.BLINK_ON_SECONDS + consts.BLINK_OFF_SECONDS)
    if phase >= consts.BLINK_ON_SECONDS:
        return 0

    fade_in = phase / consts.FADE_IN_SECONDS if consts.FADE_IN_SECONDS else 1.0
    fade_out = (consts.BLINK_ON_SECONDS - phase) / consts.FADE_OUT_SECONDS if consts.FADE_OUT_SECONDS else 1.0
    amount = min(1.0, fade_in, fade_out)
    return round(255 * amount * amount * (3 - 2 * amount))


def dot_sprite(radius):
    diameter = radius * 2 + 1
    supersampled = pygame.Surface((diameter * 4, diameter * 4), pygame.SRCALPHA)
    pygame.draw.circle(supersampled, consts.DOT_COLOR, (diameter * 2, diameter * 2), radius * 4)
    return pygame.transform.smoothscale(supersampled, (diameter, diameter)).convert_alpha()


class MapView:
    def __init__(self, original_map, screen_size):
        screen_width, screen_height = self.screen_size = screen_size
        map_width, map_height = original_map.get_size()
        self.scale = min(screen_width / map_width, screen_height / map_height)
        fitted_size = (max(1, round(map_width * self.scale)), max(1, round(map_height * self.scale)))
        self.map = pygame.transform.smoothscale(original_map, fitted_size).convert()
        self.rect = self.map.get_rect(center=(screen_width // 2, screen_height // 2))
        self.x_scale = (self.rect.width - 1) / max(1, map_width - 1)
        self.y_scale = (self.rect.height - 1) / max(1, map_height - 1)
        self.head = dot_sprite(max(1, round(consts.DOT_RADIUS * self.scale)))
        self.tail = dot_sprite(max(1, round(consts.TAIL_DOT_RADIUS * self.scale)))

    def screen_point(self, point):
        x, y = point
        return self.rect.x + round(x * self.x_scale), self.rect.y + round(y * self.y_scale)

    def draw_dot(self, screen, sprite, point, alpha):
        if alpha > 0:
            sprite.set_alpha(alpha)
            screen.blit(sprite, sprite.get_rect(center=self.screen_point(point)))

    def draw_trail(self, screen, trail, now):
        lifetime = consts.TAIL_LENGTH * consts.TAIL_DOT_INTERVAL
        for sample_time, point in trail:
            opacity = consts.TAIL_OPACITY * (1 - (now - sample_time) / lifetime)
            self.draw_dot(screen, self.tail, point, round(255 * opacity))

    def draw_cross(self, screen, point):
        x, y = self.screen_point(point)
        radius = max(2, round(consts.CROSS_RADIUS * self.scale))
        arms = (((x - radius, y), (x + radius, y)), ((x, y - radius), (x, y + radius)))
        for color, width in ((consts.CROSS_OUTLINE_COLOR, 4), (consts.CROSS_COLOR, 2)):
            for start, end in arms:
                pygame.draw.line(screen, color, start, end, max(1, round(width * self.scale)))

    def draw(self, screen, animation, now, elapsed, cross):
        screen.fill(consts.BACKGROUND_COLOR)
        screen.blit(self.map, self.rect)
        screen.set_clip(self.rect)
        head = animation.head_position(elapsed) if animation.signal_visible else None
        self.draw_trail(screen, animation.visible_trail, now)
        if head is not None:
            self.draw_dot(screen, self.head, head, animation.head_alpha(elapsed))
        if cross is not None:
            self.draw_cross(screen, cross)
        screen.set_clip(None)
        pygame.display.flip()


def run(windowed):
    pygame.display.set_caption("Jerusalem Map")
    flags = pygame.RESIZABLE if windowed else pygame.FULLSCREEN
    screen = pygame.display.set_mode((800, 800) if windowed else (0, 0), flags)
    pygame.mouse.set_visible(windowed)
    original_map = pygame.image.load(consts.MAP_FILE).convert_alpha()
    map_size = original_map.get_size()
    view = MapView(original_map, screen.get_size())
    animation = Animation(map_size, clamp_point(consts.DESTINATION, map_size), time.monotonic())
    cross_until = -math.inf
    cross_was_visible = False
    overlay_was_visible = False
    needs_redraw = True
    clock = pygame.time.Clock()
    pygame.key.set_repeat(260, 45)

    while True:
        now = time.monotonic()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.WINDOWEXPOSED:
                needs_redraw = True
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                return
            if event.key in (pygame.K_1, pygame.K_KP1):
                animation.set_signal_visible(True, now)
            elif event.key in (pygame.K_0, pygame.K_KP0):
                animation.set_signal_visible(False, now)
                cross_until = -math.inf
                needs_redraw = True
            elif event.key in ARROW_DIRECTIONS:
                x, y = animation.destination
                dx, dy = ARROW_DIRECTIONS[event.key]
                moved = clamp_point(
                    (x + dx * consts.ARROW_STEP_PIXELS, y + dy * consts.ARROW_STEP_PIXELS), map_size
                )
                if moved != animation.destination:
                    animation.move_destination(moved, now)
                cross_until = now + consts.CROSS_SECONDS
                needs_redraw = True

        if screen.get_size() != view.screen_size:
            view = MapView(original_map, screen.get_size())
            needs_redraw = True
        elapsed = animation.advance(now)
        show_overlay = animation.signal_visible or bool(animation.visible_trail)
        show_cross = now < cross_until
        if show_overlay or overlay_was_visible or needs_redraw or show_cross != cross_was_visible:
            cross = animation.destination if show_cross else None
            view.draw(screen, animation, now, elapsed, cross)
            needs_redraw = False
        overlay_was_visible = show_overlay
        cross_was_visible = show_cross
        clock.tick(consts.FRAMES_PER_SECOND if show_overlay else min(30, consts.FRAMES_PER_SECOND))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windowed", action="store_true", help="Open in a resizable window.")
    args = parser.parse_args()
    pygame.display.init()
    try:
        run(args.windowed)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
