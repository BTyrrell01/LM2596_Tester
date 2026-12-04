# tests/dcdc/conftest.py
# Fixtures for the DCDC converter tests. The instrument fixtures (ka3005p,
# sds822x, et5406a) come from tests/conftest.py.

import pytest
from embedded_test_suite.dut.dcdc import Dcdc, DcdcSpec


@pytest.fixture
def dcdc_spec():
    """The converter's specification. Override this fixture to test a variant."""
    return DcdcSpec()


@pytest.fixture
def dcdc(ka3005p, sds822x, et5406a, dcdc_spec):
    """A Dcdc wired to the bench instruments, powered down after every test."""
    # Start each test from a known-off state, whatever the last test left behind.
    ka3005p.safe_state()
    et5406a.safe_state()

    dut = Dcdc(
        psu=ka3005p,
        scope=sds822x,
        spec=dcdc_spec,
        eload=et5406a,
    )

    yield dut

    # Teardown runs even if the test failed. Remove the source first, then the
    # load, so the load can drain the converter's output capacitors. The
    # finally makes sure the load is still disabled if the PSU call raises.
    try:
        ka3005p.safe_state()
    finally:
        et5406a.safe_state()
