"""Two impressions of one period, interleaved in a fixed screen.

Coordinates are relative to the radius. The negative angle is measured on
the printed page, where y increases downwards. Both exposures share a screen
so bringing them into register restores a solid period.
"""
from math import cos, pi, sin
from reportlab.lib.colors import HexColor

ANGLE = -22
PITCH = .075
OFFSET_X, OFFSET_Y = .40, .14


def double_impression(canvas, x, y, radius, colour, separation=1):
    canvas.saveState()
    canvas.translate(x, y)
    canvas.rotate(-ANGLE)
    canvas.scale(radius, radius)
    canvas.setFillColor(HexColor(colour))
    for index, direction in enumerate((-1, 1)):
        cx = direction * OFFSET_X * separation
        cy = -direction * OFFSET_Y * separation
        canvas.saveState()
        aperture = canvas.beginPath()
        aperture.circle(cx, cy, 1)
        canvas.clipPath(aperture, stroke=0)
        bands = canvas.beginPath()
        for row in range(-20, 21):
            top = (row + .5 * index) * PITCH
            bands.rect(-2, -top - .5 * PITCH, 4, .5 * PITCH)
        canvas.drawPath(bands, fill=1, stroke=0)
        canvas.restoreState()
    # Give the shared area one solid ink deposit, including its hairline seams.
    lens = canvas.beginPath()
    lens.circle(-OFFSET_X*separation, OFFSET_Y*separation, 1)
    canvas.clipPath(lens, stroke=0)
    canvas.circle(OFFSET_X*separation, -OFFSET_Y*separation, 1, stroke=0, fill=1)
    canvas.restoreState()


def minute_points(x, y, radius, largest):
    """A minute in 60 impressions. The weight drops away until one beat remains."""
    for second in range(60):
        t = second / 59
        angle = -.5*pi + 2*pi*second/60
        weight = .085 + .915*(1-t)**1.7
        yield x + radius*cos(angle), y + radius*sin(angle), largest*weight
