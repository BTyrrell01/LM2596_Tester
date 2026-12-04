# /src/embedded_test_suite/drivers/Et5406.py
# driver for ET5406A+ electronic load
import pyvisa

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

    def _drain_buffer(self) -> None:
        original_timeout = self._resource.timeout
        self._resource.timeout = 100  # Set a short 100 ms timeout
        
        try:
            # Read until buffer is empty
            while True:
                self._resource.read_raw()
        except pyvisa.VisaIOError:
            pass  # Buffer is now empty
        finally:
            # Restore the original timeout
            self._resource.timeout = original_timeout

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
        self.disable_output()

    def disable_output(self) -> None:
        # Disable the output and then check to make sure it is off
        response = self._resource.query(f"Ch1:SW OFF")
        self._check_status(response)
        
        # Check that it is off
        hw_output_state = self._resource.query(f"Ch1:SW?")

        if hw_output_state != "OFF":
            raise RuntimeError(f"Expected output disabled, output is enabled")

    def enable_output(self) -> None:
        response = self._resource.query(f"CH1:SW ON")
        self._check_status(response)
        
        # Check that it is on
        hw_output_state = self._resource.query(f"Ch1:SW?")

        if hw_output_state != "ON":
            raise RuntimeError(f"Expected output enabled, output is disabled")
