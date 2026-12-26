"""Rectify points on the card's top plane. Run with Python 3, no dependencies."""
from math import dist


def rectify(corners):
    # Solve for the eight free coefficients of the pixel-to-mm homography.
    rows = []
    for (x, y), (u, v) in zip(corners, [(0, 0), (30, 0), (30, 32), (0, 32)]):
        rows.extend([[x, y, 1, 0, 0, 0, -u*x, -u*y, u],
                     [0, 0, 0, x, y, 1, -v*x, -v*y, v]])
    for i in range(8):
        j = max(range(i, 8), key=lambda k: abs(rows[k][i]))
        rows[i], rows[j] = rows[j], rows[i]
        rows[i] = [n / rows[i][i] for n in rows[i]]
        for j in range(8):
            if j != i:
                rows[j] = [a - rows[j][i]*b for a, b in zip(rows[j], rows[i])]
    a, b, c, d, e, f, g, h = (r[-1] for r in rows)

    def project(x, y):
        w = g*x + h*y + 1
        return (a*x + b*y + c)/w, (d*x + e*y + f)/w

    return project


def measure(corners, spans):
    project = rectify(corners)
    for name, p, q in spans:
        print(f'{name:24} {dist(project(*p), project(*q)):.2f} mm')


if __name__ == '__main__':
    # Original top photo minus (220, 110) px. Use outer pink edges.
    measure([(177, 86), (552, 124), (511, 516), (109, 463)], [
        ('Metal width', (140, 605), (425, 620)),
        ('Flange width', (183, 551), (388, 562)),
        ('Hole centres', (209, 534), (362, 542)),
        ('Hole diameter', (194, 534), (224, 536)),
        ('Flange to rear', (286, 514), (276, 701)),
        ('Flex pair', (213, 655), (340, 662)),
        ('Inner four intervals', (231, 575), (334, 581)),
    ])
    # Original face photo minus (220, 170) px. Only use horizontal spans.
    measure([(274, 75), (567, 65), (608, 344), (277, 351)], [
        ('Face width', (36, 300), (260, 298)),
        ('Slot width', (87, 326), (207, 325)),
        ('Four pin intervals', (104, 327), (187, 326)),
    ])
