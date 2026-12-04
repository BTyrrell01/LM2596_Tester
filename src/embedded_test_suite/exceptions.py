# src/embedded_test_suite/exceptions.py
"""Exceptions raised by the embedded test suite.

The split that matters on a bench: an InstrumentError means the *bench* is at
fault, so fix the setup and run again. A DutFault means the *board* is at fault,
so reject the unit. Keeping them apart is what lets a failing run be triaged
without reading tracebacks.
"""


class EmbeddedTestError(Exception):
    """Base for everything this package raises deliberately."""


class InstrumentError(EmbeddedTestError):
    """An instrument or its connection misbehaved -- the bench is at fault."""


class MeasurementUnavailable(InstrumentError):
    """The instrument could not compute the requested measurement.

    The Siglent scopes answer '****' when a measurement has no meaningful
    value, e.g. a frequency measurement on a flat DC line. That is a normal
    operating condition rather than a bug, which is why it has its own type.
    """


class DutFault(EmbeddedTestError):
    """The board under test is faulty -- shorted, dead, or out of control.

    Raised for operational failures that make measurement impossible. Whether a
    successfully measured value is *within spec* is a question for a test's
    assert statement, not for this exception.
    """
