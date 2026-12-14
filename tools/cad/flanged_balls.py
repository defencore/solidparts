"""Build flanged radial bearings with two steel shields and matching housing seats."""
from bearing_series import build_series
from radial_balls import bearing


# Designation, bore, housing diameter, overall width, flange diameter and thickness (mm).
# The F608ZZ is the initial configuration. Flange dimensions can vary by supplier.
SIZES = [
    ('F608ZZ', 8, 22, 7, 25, 1.5),
    ('F682ZZ', 2, 5, 2.3, 6.1, .6),
    ('F692ZZ', 2, 6, 3, 7.5, .8),
    ('F602ZZ', 2, 7, 3.5, 8.5, .9),
    ('F683ZZ', 3, 7, 3, 8.1, .8),
    ('F693ZZ', 3, 8, 4, 9.5, .9),
    ('F603ZZ', 3, 9, 5, 10.5, 1),
    ('F623ZZ', 3, 10, 4, 11.5, 1),
    ('F633ZZ', 3, 13, 5, 15, 1),
    ('F684ZZ', 4, 9, 4, 10.3, 1),
    ('F694ZZ', 4, 11, 4, 12.5, 1),
    ('F604ZZ', 4, 12, 4, 13.5, 1),
    ('F624ZZ', 4, 13, 5, 15, 1),
    ('F634ZZ', 4, 16, 5, 18, 1),
    ('F685ZZ', 5, 11, 5, 12.5, 1),
    ('F695ZZ', 5, 13, 4, 15, 1),
    ('F605ZZ', 5, 14, 5, 16, 1),
    ('F625ZZ', 5, 16, 5, 18, 1),
    ('F635ZZ', 5, 19, 6, 22, 1.5),
    ('F686ZZ', 6, 13, 5, 15, 1.1),
    ('F696ZZ', 6, 15, 5, 17, 1.2),
    ('F606ZZ', 6, 17, 6, 19, 1.2),
    ('F626ZZ', 6, 19, 6, 22, 1.5),
    ('F636ZZ', 6, 22, 7, 25, 1.5),
    ('F687ZZ', 7, 14, 5, 16, 1.1),
    ('F697ZZ', 7, 17, 5, 19, 1.2),
    ('F607ZZ', 7, 19, 6, 22, 1.5),
    ('F627ZZ', 7, 22, 7, 25, 1.5),
    ('F688ZZ', 8, 16, 5, 18, 1.1),
    ('F698ZZ', 8, 19, 6, 22, 1.5),
    ('F689ZZ', 9, 17, 5, 19, 1.1),
    ('F699ZZ', 9, 20, 6, 23, 1.5),
    ('F609ZZ', 9, 24, 7, 27, 1.5),
    ('F6800ZZ', 10, 19, 5, 21, 1),
    ('F6900ZZ', 10, 22, 6, 25, 1.5),
    ('F6000ZZ', 10, 26, 8, 28, 2),
    ('F6200ZZ', 10, 30, 9, 32.25, 2.25),
    ('F6801ZZ', 12, 21, 5, 23, 1.1),
    ('F6901ZZ', 12, 24, 6, 26.5, 1.5),
    ('F6001ZZ', 12, 28, 8, 30, 2),
    ('F6201ZZ', 12, 32, 10, 34.5, 2.5),
    ('F6802ZZ', 15, 24, 5, 26, 1.1),
    ('F6902ZZ', 15, 28, 7, 30.5, 1.5),
    ('F6002ZZ', 15, 32, 9, 34.25, 2.25),
    ('F6202ZZ', 15, 35, 11, 37.75, 2.75),
    ('F6803ZZ', 17, 26, 5, 28, 1.1),
    ('F6903ZZ', 17, 30, 7, 32.5, 1.5),
    ('F6003ZZ', 17, 35, 10, 37.5, 2.5),
    ('F6203ZZ', 17, 40, 12, 43, 3),
    ('F6804ZZ', 20, 32, 7, 35, 1.5),
    ('F6004ZZ', 20, 42, 12, 45, 3),
    ('F6204ZZ', 20, 47, 14, 50.5, 3.5),
    ('F6805ZZ', 25, 37, 7, 40, 1.5),
    ('F6005ZZ', 25, 47, 12, 50, 3),
    ('F6205ZZ', 25, 52, 15, 55.75, 3.75),
    ('F6006ZZ', 30, 55, 13, 58.25, 3.25),
    ('F6907ZZ', 35, 55, 10, 58, 2.5),
    ('F6908ZZ', 40, 62, 12, 64.5, 2.5),
    ('F6909ZZ', 45, 68, 12, 71, 2.5),
    ('F6910ZZ', 50, 72, 12, 75, 2.5),
]


def geometry(bore, od, width, FlangeDiameter, FlangeThickness):
    return bearing(bore, od, width, closure='ZZ', flange=(FlangeDiameter, FlangeThickness))


if __name__ == '__main__':
    rows = [(code, bore, od, width, dict(FlangeDiameter=diameter, FlangeThickness=thickness))
            for code, bore, od, width, diameter, thickness in SIZES]
    build_series('flanged-ball-bearing', rows, geometry, seat_depth='Width - FlangeThickness',
                 extra_specs={'Cage': 'Bronze', 'Closure': 'Two steel shields'})
