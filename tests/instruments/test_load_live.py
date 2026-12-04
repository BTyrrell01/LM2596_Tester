# tests/hardware/instruments/test_load_live.py

import pytest
import time

# Mark these tests as live hardware load tests
pytestmark = pytest.mark.hardware_load

def test_idn_responds(et5406a):
    assert et5406a.idn()

def test_safe_state(et5406a):
    et5406a.safe_state()

def test_output_enable(et5406a):
    et5406a.enable_output()
