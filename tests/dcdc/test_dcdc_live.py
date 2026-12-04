# /tests/dcdc/test_dcdc_live.py

import pytest

# Mark these tests as live dcdc tests
pytestmark = pytest.mark.hardware_dcdc

@pytest.mark.parametrize("input_voltage", [20, 25, 30])
@pytest.mark.parametrize("output_current", [0, 1, 2])
def test_power_up(dcdc, input_voltage, output_current):
    dcdc.power_up(input_voltage, 5.0, output_current)
