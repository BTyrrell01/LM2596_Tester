# /tests/dcdc/test_dcdc_live.py

import pytest

# Mark these tests as live dcdc tests
pytestmark = pytest.mark.hardware_dcdc

@pytest.mark.parametrize("input_voltage", [25, 27.5, 30])
def test_power_up(dcdc, input_voltage):
    dcdc.power_up(input_voltage, 5.0, 0.0)
