#tests/hardware/test_psu_live.py

import pytest
import time

# Mark these tests as live hardware tests
pytestmark = pytest.mark.hardware_psu

# psu is the fixture name here.
def test_output_enable_disable(ka3005p):
    # Turn output off, on, then off again
    ka3005p.safe_state()
    ka3005p.set_voltage_setpoint(1)
    time.sleep(1)
    
    ka3005p.enable_output()
    time.sleep(1)
    
    ka3005p.set_voltage_setpoint(0)
    ka3005p.disable_output()

def test_idn_responds(ka3005p):
    # print(ka3005p.idn())
    assert ka3005p.idn()

@pytest.mark.parametrize("bad_value", [-0.01, 30.01, 31])
def test_set_voltage_rejects_voltage_out_of_bounds_target(ka3005p, bad_value):
    with pytest.raises(ValueError):
        ka3005p.set_voltage_setpoint(bad_value)

@pytest.mark.parametrize("bad_value", [True, "True", b"True", None])
def test_set_voltage_only_accepts_floats(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.set_voltage_setpoint(bad_value)

def test_set_voltage(ka3005p):
    ka3005p.set_voltage_setpoint(30)
    ka3005p.set_voltage_setpoint(0)

def test_get_voltage(ka3005p):
    ka3005p.set_voltage_setpoint(30)
    ka3005p.enable_output()
    time.sleep(1)
    
    assert ka3005p.get_voltage() > 29.9 and ka3005p.get_voltage() < 30.1
    ka3005p.safe_state()

@pytest.mark.parametrize("bad_value", [True, "True", b"True", None])
def test_set_current_only_accepts_floats(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.set_output_current_setpoint(bad_value)

@pytest.mark.parametrize("bad_value", [-0.01, 5.1])
def test_set_current_rejects_current_out_of_bounds_target(ka3005p, bad_value):
    with pytest.raises(ValueError):
        ka3005p.set_output_current_setpoint(bad_value)

def test_set_current_setpoint(ka3005p):
    ka3005p.set_output_current_setpoint(1)

def test_set_beep(ka3005p):
    ka3005p.set_beep(False)
    ka3005p.set_beep(True)
    ka3005p.set_beep(False)

@pytest.mark.parametrize("bad_value", [0, 6])
def test_store_setting_rejects_out_of_bounds_numbers(ka3005p, bad_value):
    with pytest.raises(ValueError):
        ka3005p.store_setting(bad_value)

@pytest.mark.parametrize("bad_value", [True, "True", b"True", None])
def test_store_setting_accepts_only_ints(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.store_setting(bad_value)

def test_store_setting(ka3005p):
    ka3005p.store_setting(1)

@pytest.mark.parametrize("bad_value", [0, 6])
def test_recall_setting_rejects_out_of_bounds_numbers(ka3005p, bad_value):
    with pytest.raises(ValueError):
        ka3005p.store_setting(bad_value)

@pytest.mark.parametrize("bad_value", [True, "True", b"True", None])
def test_recall_setting_accepts_only_ints(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.recall_setting(bad_value)

def test_recall_setting(ka3005p):
    ka3005p.recall_setting(1)

def test_get_output_power(ka3005p):
    ka3005p.get_output_power()

@pytest.mark.parametrize("bad_value", ["True", 255, None])
def test_set_OCP_state_only_accepts_bool(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.set_OCP_state(bad_value)

@pytest.mark.parametrize("bad_value", [True, "True", b"True", None])
def test_set_OCP_threshold_only_accepts_float(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.set_OCP_threshold(bad_value)

@pytest.mark.parametrize("bad_value", [1000, 5.01, -1, -0.01])
def test_set_OCP_threshold_out_of_bounds(ka3005p, bad_value):
    with pytest.raises(ValueError):
        ka3005p.set_OCP_threshold(bad_value)

def test_set_OCP_threshold(ka3005p):
    ka3005p.set_OCP_threshold(5)

def test_set_OCP_state(ka3005p):
    ka3005p.set_OCP_state(True)
    ka3005p.set_OCP_state(False)

@pytest.mark.parametrize("bad_value", ["True", 255, None])
def test_set_OVP_state_only_accepts_bool(ka3005p, bad_value):
    with pytest.raises(TypeError):
        ka3005p.set_OVP_state(bad_value)

@pytest.mark.parametrize("bad_value", [1000, 30.01, -1, -0.01])
def test_set_OVP_threshold_out_of_bounds(ka3005p, bad_value):
    with pytest.raises(ValueError):
        ka3005p.set_OVP_threshold(bad_value)

def test_set_OVP_threshold(ka3005p):
    ka3005p.set_OVP_threshold(30)

def test_set_OVP_state(ka3005p):
    ka3005p.set_OVP_state(True)
    ka3005p.set_OVP_state(False)

