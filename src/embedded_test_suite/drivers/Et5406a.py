# /src/embedded_test_suite/drivers/Et5406.py
# driver for ET5406A+ electronic load
import pyvisa
from .validation import as_float_in_range
from enum import Enum

class LoadMode(Enum):
    CONSTANT_CURRENT = "CC"
    CONSTANT_VOLTAGE = "CV"
    CONSTANT_POWER = "CP"
    CONSTANT_RESISTANCE = "CR"
    CC_CV = "CCCV"
    CR_CV = "CRCV"
    TRANSIENT = "TRAN"
    LIST = "LIST"
    SCAN = "SCAN"
    SHOR = "SHOR"
    BATT = "BATT"
    LED = "LED"

class Et5406a:
    MAX_VOLTAGE = 120
    MIN_VOLTAGE = 0
    MAX_CURRENT = 20
    MIN_CURRENT = 0

    def __init__(self, resource, timeout=5000):
        self._resource = resource
        self._resource.timeout = timeout
        self._resource.baud_rate = 9600
        self._resource.read_termination = "\r\n"
        self._resource.write_termination = "\r\n"
        self._resource.query_delay = 0.2

    def _check_status(self, status) -> None:
        if status == "Rexecu success":
            return
        elif status == "Rcmd err":
            raise RuntimeError(f"Unknown SCPI command ('{status}')")
        elif status == "Rexecu err":
            raise RuntimeError(f"SCPI command failed ('{status}')")
        else:
            raise RuntimeError(f"Instrument returned an unknown response ('{status}'")
        

    def idn(self) -> str:
        return self._resource.query("*IDN?")

    def safe_state(self) -> None:
        self.disable_input()

    def disable_input(self) -> None:
        # Disable the input and then check to make sure it is off
        response = self._resource.query(f"Ch1:SW OFF")
        self._check_status(response)
        
        # Check that it is off
        hw_input_state = self._resource.query(f"Ch1:SW?")

        if hw_input_state != "OFF":
            raise RuntimeError(f"Expected input disabled, input is enabled")

    def enable_input(self) -> None:
        response = self._resource.query(f"CH1:SW ON")
        self._check_status(response)
        
        # Check that it is on
        hw_input_state = self._resource.query(f"Ch1:SW?")

        if hw_input_state != "ON":
            raise RuntimeError(f"Expected input enabled, input is disabled")

    def get_input_mode(self) -> LoadMode:
        input_mode = self._resource.query(f"Ch1:MODE?")

        try:
            input_mode = LoadMode(input_mode)
        except ValueError:
            raise

        return input_mode

    def set_input_mode(self, target_mode: LoadMode) -> None:
        if not isinstance(target_mode, LoadMode):
            raise TypeError(f"target_mode must be a member of LoadMode, got {type(target_mode).__name__}")

        response = self._resource.query(f"Ch1:MODE {target_mode.value}")
        self._check_status(response)

        # Check that the mode is set to the target
        hw_mode = self.get_input_mode()

        if hw_mode != target_mode:
            raise RuntimeError(f"Expected input mode {target_mode}, instead load mode is {hw_mode}")

    def set_cc_input_current(self, target_current: float) -> None:

        target_current = as_float_in_range(target_current, "target_current", self.MIN_CURRENT, self.MAX_CURRENT, "AMPS")

        self.set_input_mode(LoadMode.CONSTANT_CURRENT)

        response = self._resource.query(f"CURR1:CC {target_current}")
        self._check_status(response)
