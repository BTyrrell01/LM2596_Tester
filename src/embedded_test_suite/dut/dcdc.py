# src/embedded_test_suite/dut/dcdc.py
import time
from collections import deque
from dataclasses import dataclass
import logging

from ..drivers.ka3005p import OutputMode
from ..drivers.sds822x import Measurement
from ..drivers.sds822x import CouplingMode
from ..drivers.validation import as_float_in_range, as_float
from ..exceptions import DutFault

log = logging.getLogger(__name__)

@dataclass
class DcdcSpec:
    """ Specifications for LM2596 DCDC converter board """
    vin_min: float = 19.0        # Volts
    vin_max: float = 30.0       # Volts
    vout_nominal: float = 17.5  # Volts
    vout_tolerance: float = 10 # Percent
    i_out_max: float = 2.0      # Amps
    i_out_min: float = 0.0      # Amps
    ripple: float = 0.01        # Volts peak-to-peak

    @property
    def vout_min(self) -> float:
        return self.vout_nominal - (self.vout_nominal * (self.vout_tolerance / 100))

    @property
    def vout_max(self) -> float:
        return self.vout_nominal + (self.vout_nominal * (self.vout_tolerance / 100))

class Dcdc:
    """The converter under test, driven through a supply and a scope."""

    def __init__(self, psu, scope, spec: DcdcSpec, eload, vout_channel: int = 1):
        self._psu = psu
        self._scope = scope
        self._eload = eload
        self.spec = spec
        self._vout_channel = vout_channel

    def _wait_until_settled(
        self,
        timeout: float,
        epsilon: float = 0.1,
        window: float = 0.3,
        interval: float = 0.02,
    ) -> float:
        """Poll Vout until it is stable, and return the settled value."""
        if timeout <= window:
            raise ValueError(
                f"timeout ({timeout}s) must exceed the settling window ({window}s), "
                f"or a full window can never be observed"
            )

        samples = deque(maxlen=max(2, round(window / interval)))
        deadline = time.monotonic() + timeout

        while True:
            # A converter pulling the supply into CC is faulty. Diagnose it now
            # rather than waiting out the timeout holding a fault condition.
            if self._psu.get_output_mode() is OutputMode.CONSTANT_CURRENT:
                raise DutFault(
                    f"supply went into constant-current at {self.spec.i_out_max} A "
                    f"-- DUT likely shorted"
                )

            vout = self.measure_vout()

            # Over-voltage aborts immediately: never wait out the timeout while
            # the output climbs past what is downstream of it.
            if vout > self.spec.vout_max:
                raise DutFault(
                    f"output reached {vout:.3f} V, above the "
                    f"{self.spec.vout_max} V maximum"
                )

            samples.append(vout)
            if len(samples) == samples.maxlen and max(samples) - min(samples) < epsilon:
                if vout < self.spec.vout_min:
                    raise DutFault(
                        f"output settled at {vout:.3f} V, below the "
                        f"{self.spec.vout_min} V minimum -- DUT may not be connected"
                    )
                return vout

            if time.monotonic() >= deadline:
                spread = max(samples) - min(samples) if len(samples) > 1 else float("nan")
                raise DutFault(
                    f"Vout did not settle within {timeout}s "
                    f"(last {vout:.3f} V, window spread {spread:.4f} V)"
                )

            time.sleep(interval)

    def power_up(self, input_voltage, current_setpoint, load_current) -> float:
        """ Turn on the converter and report the output voltage """
        # Check the inputs are within the converters operating range
        input_voltage = as_float_in_range(input_voltage, "input_voltage", self.spec.vin_min, self.spec.vin_max, "VOLTS")
        current_setpoint = as_float(current_setpoint, "current_setpoint")
        load_current = as_float_in_range(load_current, "load_current", self.spec.i_out_min, self.spec.i_out_max, "AMPS")
        
        log.info("Powering up: Vin=%.2f V, Iload=%.2f A", input_voltage, load_current)

        # Config power supply
        self._psu.set_voltage_setpoint(input_voltage)
        self._psu.set_output_current_setpoint(current_setpoint)

        # Configure the load
        self._eload.set_cc_input_current(load_current)
        self._eload.enable_input()

        self._psu.enable_output()
        
        # Configure the scope
        self._scope.set_measurement_state(True) 
        self._scope.auto_set()

        return self._wait_until_settled(timeout=5)
        
        

    def measure_vout(self) -> float:
        """ MEAN output voltage """
        # Make sure we set the coupling mode
        self._scope.set_probe_coupling(self._vout_channel, CouplingMode.DC)

        return self._scope.get_measurement_value(Measurement.MEAN, self._vout_channel)

    def measure_ripple(self) -> float:
        """ Peak-to-peak AC ripple """
        # Set the scope to AC coupling mode
        self._scope.set_probe_coupling(self._vout_channel, CouplingMode.AC)

        return self._scope.get_measurement_value(Measurement.PKPK, self._vout_channel)
