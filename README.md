# LM2596 Tester

Automated bench test for an LM2596 buck converter board, written in Python with
PyVISA and pytest.

The suite drives a programmable power supply, an electronic load and an
oscilloscope to power a buck converter (the DUT) up across a set of input voltages and
load currents. Each instrument on the bench has its own driver and its own live test suite.

## Bench setup
<p align="center">
  <img src="docs/bench-setup-image.jpeg" alt="Bench setup" width="600">
</p>

## Connectivity
| Role              | Instrument             | Connection           | Driver                     |
| ----------------- | ---------------------- | -------------------- | -------------------------- |
| Power supply      | Korad KA3005P (30 V / 5 A) | USB serial, 9600 baud | `drivers/ka3005p.py`   |
| Electronic load   | East Tester ET5406A+   | USB serial, 9600 baud | `drivers/et5406a.py`      |
| Oscilloscope    | Siglent SDS822X scope  | LAN (VXI-11)         | `drivers/sds822x.py`       |

<p align="left">
  <img src="docs/bench-setup.svg" alt="Bench setup" width="600">
</p>


## What gets tested

`DcdcSpec` in `src/embedded_test_suite/dut/dcdc.py` holds the board's limits:
The board I'm testing can be found [here](https://www.alibaba.com/pla/LM2596S-DC-DC-3A-Step-Down-Adjustable_1601270366801.html?mark=google_shopping&biz=pla&searchText=ics&product_id=1601270366801&pcy=us_en&src=sem_ggl&field=UG&from=sem_ggl&cmpgn=22895868361&adgrp=183444682029&fditm=&tgt=pla-2475012640212&locintrst=&locphyscl=9033316&mtchtyp=&ntwrk=g&device=c&dvcmdl=&creative=769255515341&plcmnt=&plcmntcat=&aceid=&position=&gad_source=1&gad_campaignid=22895868361&gbraid=0AAAAAD8m77oCQIFtQESLy-qgrMMZVYOEx&gclid=Cj0KCQiA5snYBhDCARIsAAfbTj7eAC3dXgCFD5VvW6R5caL3SCAo4Qpd6hroEi_8eIqYfYDnbnj8FvQaAlQLEALw_wcB). There are about 17000 different versions of the board.

| Parameter        | Default             |
| ---------------- | ------------------- |
| Input voltage    | 19 – 30 V           |
| Output voltage   | 17.5 V ± 10 %       |
| Output current   | 0 – 2 A             |
| Ripple           | 10 mV peak-to-peak  |

`test_power_up` runs every combination of 20 / 25 / 30 V in and 0 / 1 / 2 A
out (9 cases). For each one, `Dcdc.power_up()`:

1. Validates the requested operating point against the spec.
2. Sets the supply voltage and current limit and puts the load in constant current.
3. Enables the load, then the supply, and autosets the scope.
4. Polls the mean output voltage until it is stable over a 0.3 s window, or
   gives up after 5 s.

The test aborts immediately instead of waiting out the timeout if the supply drops
into constant current (likely a short) or the output overshoots the maximum.
If the output settles below the minimum, the test fails too.

The rationale behind the chosen bounds is to test these boards as if they just came off the SMT line. The "default" output voltage should be 17.5V, because the voltage set potentiometer is by default set to 50% +- 10%.

You can test with different bounds if you like, just override the `dcdc_spec` fixture.

### Safe states

Every instrument fixture puts its instrument in a safe state before handing it
over and again on teardown, even when a test fails. Between DUT tests the
supply is switched off before the load, so the load can drain the converter's
output capacitors.

## Repository layout

```
src/embedded_test_suite/
├── drivers/          # One class per instrument, plus shared argument validation
├── dut/dcdc.py       # DcdcSpec and the Dcdc test object
└── exceptions.py     # InstrumentError / DutFault hierarchy
tests/
├── conftest.py       # Instrument fixtures and command-line options
├── instruments/      # Live tests for each instrument on its own
└── dcdc/             # Live tests for the converter
scripts/rtest         # Sync the working tree to the test rack and run pytest there
```

## Getting started

Requires Python 3.15+ and [Poetry](https://python-poetry.org/).

```bash
poetry install --with test
```

The supply and load are opened with the pure-Python `@py` backend. The scope is
opened with the `@ivi` backend, <ins>so the machine running the tests also needs NI-VISA installed</ins>

### Pointing the suite at your instruments

Each instrument address can be passed as an environment variable or a pytest option. If
an address is missing the tests that require the instrument are skipped.

| Variable     | Option         | Value (examples used here)                           |
| ------------ | -------------- | --------------------------------------------- |
| `PSU_ADDR`   | `--psu-addr`   | VISA resource string, e.g. `ASRL/dev/ttyACM0::INSTR` |
| `LOAD_ADDR`  | `--load-addr`  | VISA resource string, e.g. `ASRL/dev/ttyUSB0::INSTR` |
| `SCOPE_ADDR` | `--scope-addr` | The scope's IP address only, e.g. `192.168.1.50` |

## Running the tests

All tests talk to real hardware. Use markers to choose which part of the bench
to exercise:

| Marker           | Covers                       |
| ---------------- | ---------------------------- |
| `hardware_psu`   | KA3005P driver               |
| `hardware_load`  | ET5406A+ driver              |
| `hardware_scope` | SDS822X driver               |
| `hardware_dcdc`  | Full converter power-up test |

Logs are streamed live at INFO level, so you can see which operating point is
running.

### Running on the test rack

`scripts/rtest` rsyncs the working tree to the rack, uncommitted changes
included, and runs pytest there. Anything matching `.gitignore` stays local.
Any arguments are passed through to pytest.

```bash
scripts/rtest                                   # whole suite
scripts/rtest -m hardware_dcdc -x
scripts/rtest tests/instruments/test_scope_live.py -k measurement
SYNC_ONLY=1 scripts/rtest                       # push files without running
```

| Variable     | Default                     | Meaning                         |
| ------------ | --------------------------- | ------------------------------- |
| `RACK`       | `se-hw-01`                  | SSH host (from `~/.ssh/config`) |
| `REMOTE_DIR` | `embedded_test_suite`       | Path on the rack, under `$HOME` |
| `POETRY`     | `$HOME/.local/bin/poetry`   | Poetry on the rack              |

`rtest` runs ssh with a TTY, so Ctrl-C reaches pytest on the rack and the
fixtures still return every instrument to its safe state.

## License

[MIT](LICENSE)
