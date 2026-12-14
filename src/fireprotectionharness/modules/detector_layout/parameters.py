"""The detector layout has no design parameters of its own: every datum comes from the design basis and the spaces."""
from fireprotectionharness.core.parameters import ParameterReader


def parse(raw):
    ParameterReader(raw, "detector-layout")
    return raw
