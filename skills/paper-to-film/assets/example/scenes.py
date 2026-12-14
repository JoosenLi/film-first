"""A 20-second example: two scenes, three beats. Blue = image domain, gold = frequency, everywhere."""
from filmkit import *

def gauss_pair(sig):
    """both curves come from their formulas: nothing is drawn by hand"""
    axl = Axes(x_range=[-4, 4], y_range=[0, 1.2], x_length=5.0, y_length=2.0, tips=False, axis_config=dict(stroke_color=LINEC, include_ticks=False, stroke_width=2)).move_to([-3.3, -0.3, 0])
    axr = axl.copy().move_to([3.3, -0.3, 0])
    f = always_redraw(lambda: axl.plot(lambda x: np.exp(-x ** 2 / (2 * sig.get_value() ** 2)), color=BLUE_, stroke_width=4))
    g = always_redraw(lambda: axr.plot(lambda k: min(1.2, sig.get_value()) * np.exp(-2 * np.pi ** 2 * sig.get_value() ** 2 * (k / 4) ** 2), color=GOLD_, stroke_width=4))
    return axl, axr, f, g


class S1(Talk):
    sid = 'S1'; tag = ('i', 'the duality')
    def construct(self):
        self.open()
        sig = ValueTracker(1.0)
        axl, axr, f, g = gauss_pair(sig)
        eq = M(r'e^{-r^2/2\sigma^2}', 40, BLUE_).move_to([-3.3, 2.1, 0])
        eqk = M(r'\sigma\sqrt{2\pi}\,e^{-2\pi^2\sigma^2k^2}', 40, GOLD_).move_to([3.3, 2.1, 0])
        ft = M(r'\overset{\mathcal{F}}{\longleftrightarrow}', 40, GREY).move_to([0, 2.1, 0])
        ll = T('image domain', 24, BLUE_).next_to(axl, DOWN, buff=0.2); lr = T('frequency', 24, GOLD_).next_to(axr, DOWN, buff=0.2)
        with self.beat(0):                       # a build: the layout changes -> in the deck it plays once, then stays
            self.play(Write(eq), Create(axl), FadeIn(ll), run_time=0.9)
            self.add(f)
            self.at(2.6)
            self.play(FadeIn(ft), run_time=0.4)
            self.play(Write(eqk), Create(axr), FadeIn(lr), run_time=0.9)
            self.add(g)
        with self.beat(1):                       # in-place motion -> in the deck it loops
            self.mark('sig0')
            self.play(sig.animate.set_value(1.7), run_time=1.6, rate_func=smooth)
            self.play(sig.animate.set_value(0.6), run_time=2.0, rate_func=smooth)
            self.play(sig.animate.set_value(1.0), run_time=1.2, rate_func=smooth)
            self.mark('sig1')                    # same frame as sig0: the loop is seamless
        self.close()


class S2(Talk):
    sid = 'S2'; tag = ('ii', 'the takeaway')
    def construct(self):
        self.open()
        sig = ValueTracker(1.0)
        axl, axr, f, g = gauss_pair(sig)
        prod = M(r'\Delta r \cdot \Delta k = \text{const}', 44, TEXTC).move_to([0, 2.3, 0])
        chips = VGroup(chip('one parameter'), chip('two widths'), chip('computed, not drawn')).arrange(RIGHT, buff=0.3).move_to([0, -2.05, 0])
        with self.beat(0):
            self.play(FadeIn(axl), FadeIn(axr), run_time=0.5)
            self.add(f, g)
            self.play(Write(prod), run_time=0.9)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in self.fo(chips)], lag_ratio=0.25), run_time=0.9)   # chips: film only, native in the deck
            self.mark('built')
            # deck render only: hold the finished layout while sigma breathes, to export the in-place loop
            self.settle('breathe', anims=[(lambda: sig.animate.set_value(1.6), 1.4), (lambda: sig.animate.set_value(1.0), 1.4)])
        self.close()
