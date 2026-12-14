"""The deck for the example film: one slide per scene, one click state per beat."""
from deckkit import *
m1, m2 = marks('S1'), marks('S2')
META = dict(title='A Gaussian and its transform', author='',
            title_runs=[('A ', 'text1'), ('Gaussian', 'accent1'), (' and its ', 'text1'), ('transform', 'accent2')])
TOP = (STAGE[0], STAGE[1], -1.6, 3.4)      # the part of the stage above the chips

def plan():
    return [
        dict(layout='Title', subtitle='An example deck cut from a film', states=[dict(note='Opening.')]),
        dict(chapter='I · The duality', refs='R. N. Bracewell, The Fourier Transform and Its Applications, 3rd ed., 2000', states=[
            dict(head='The Fourier transform of a Gaussian is a Gaussian', note='A Gaussian has a remarkable property: its Fourier transform is again a Gaussian.',
                 pic=gif('S1', m1['b0'], m1['h0'])),                                   # layout changes: plays once, then a still
            dict(head='Wider in the image domain, narrower in frequency', note='Make it wider in the image domain, and it gets narrower in frequency.',
                 pic=gif('S1', m1['sig0'], m1['sig1'], loop=True)),                    # in place: loops
        ]),
        dict(chapter='II · The takeaway', states=[
            dict(head='One number sets both widths', note='So one number, sigma, sets both widths, and their product never changes.',
                 pic=gif('S2', m2['b0'], m2['built'], reg=TOP, settle=loop_of(m2, 'breathe')),   # builds once, then only the curves breathe
                 natives=chips_row(['one parameter', 'two widths', 'computed, not drawn'], 6.2)),
        ]),
        dict(layout='Title', subtitle='Made with paper-to-film and film-to-slides', states=[dict(note='Thank you.')]),
    ]
