"""Native, single-start thread-forming profile for the plastic screw family."""


def add_thread(script):
    """Join the shank to the underside of a head at Z = 0.

    Length and ThreadLength are measured from the tip. Use at least two
    pitches of thread and keep ThreadLength at or below the shank length.
    Nominal, CoreDiameter and Pitch are lengths supplied by the sizing table.
    """
    add = script.add
    add('solid.cylinder', name='Shank core', diameter='CoreDiameter', height='Length',
        base=[0, 0, '-Length'], operation='join')

    # In an XZ sketch, positive sketch Y points towards the tip (-Z).
    # Use a 30° included angle and a narrow flat crest. Extend the tooth
    # below the core for a reliable union, without changing the flank angle.
    center = 'Length - 0.32 * Pitch'
    root = 'CoreDiameter / 2 - 0.04 * Pitch'
    radius = 'Nominal / 2'
    crest_half = '0.025 * Pitch'
    root_half = f'({crest_half} + ({radius} - ({root})) * tan(15 deg))'
    add('sketch.create', name='Flank section', plane='XZ')
    add('sketch.line', closed=True, infer=False, points=[
        [root, f'{center} + {root_half}'],
        [radius, f'{center} + {crest_half}'],
        [radius, f'{center} - {crest_half}'],
        [root, f'{center} - {root_half}']])
    add('sketch.solve')
    add('sketch.finish')
    add('solid.coil', name='Plastic thread', sketch='Flank section', axis='Z', pitch='Pitch',
        height='ThreadLength - 0.64 * Pitch', operation='join', clockwise=False)
    add('browser.visibility', items=['Flank section'], visible=False)

    # The revolved cutter crosses the core near the tip and progressively
    # relieves the first turn, leaving a small flat on the end.
    add('sketch.create', name='Lead-in section', plane='XZ')
    add('sketch.line', closed=True, infer=False, points=[
        ['0.265 * CoreDiameter', 'Length + 0.1 * Pitch'],
        ['0.55 * Nominal', 'Length - 1.35 * Pitch'],
        ['0.75 * Nominal', 'Length - 1.35 * Pitch'],
        ['0.75 * Nominal', 'Length + 0.1 * Pitch']])
    add('sketch.solve')
    add('sketch.finish')
    add('solid.revolve', name='Tapered lead', sketch='Lead-in section', axis='Z', operation='cut')
