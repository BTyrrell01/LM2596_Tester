# src/embedded_test_suite/dut/dcdc.py
import time
from collections import deque
from dataclasses import dataclass

from ..drivers.ka3005p import OutputMode
from ..drivers.sds822x import Measurement
from ..exceptions import DutFault


@dataclass
class DcdcSpec:
    """ Specifications for LM2596 DCDC converter board """
    vin_min: float = 4.5        # Volts
    vin_max: float = 30.0       # Volts
    vout_min: float = 1.5       # Volts
    vout_max: float = 30.0      # Volts
    i_out_max: float = 2.0      # Amps
    ripple: float = 0.01        # Volts peak-to-peak




class Dcdc:
    """The converter under test, driven through a supply and a scope."""

    def __init__(self, psu, scope, spec: DcdcSpec, vout_channel: int = 1):
        self._psu = psu
        self._scope = scope
        self.spec = spec
        self._vout_channel = vout_channel

    def measure_vout(self) -> float:
        """Mean output voltage."""
        return self._scope.get_measurement_value(Measurement.MEAN, self._vout_channel)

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

    
