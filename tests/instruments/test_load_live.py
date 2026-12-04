# tests/hardware/instruments/test_load_live.py

import pytest
import time
from embedded_test_suite.drivers.et5406a import LoadMode

# Mark these tests as live hardware load tests
pytestmark = pytest.mark.hardware_load

def test_idn_responds(et5406a):
    assert et5406a.idn()

def test_safe_state(et5406a):
    et5406a.safe_state()

def test_input_enable(et5406a):
    et5406a.enable_input()

def test_set_input_mode(et5406a):
    et5406a.set_input_mode(LoadMode.CONSTANT_CURRENT)

def test_set_cc_input_current(et5406a):
    et5406a.set_cc_input_current(3.0)
