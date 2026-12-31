.DEFAULT_GOAL := all

VERYl := veryl
PYTHON := python3

TEST ?=

TEST_SCRIPT := tests/scripts/run_tests.py
TEST_SOURCE := third_party/riscv-tests/isa/rv64ui
TEST_BUILD := tests/build
TEST_LOGS := $(TEST_BUILD)/logs
COREMARK_SCRIPT := tests/scripts/run_coremark.py
ITERATIONS ?= 1

.PHONY: all setup check fmt build test unit soc-test log list coremark clean help

all: check
	$(MAKE) test
	$(MAKE) unit
	$(MAKE) soc-test

setup:
	git submodule update --init --recursive

check:
	$(VERYl) check

fmt:
	$(VERYl) fmt

build:
	$(VERYl) build

test:
	$(PYTHON) $(TEST_SCRIPT) $(TEST)

unit:
	$(VERYl) test -t tb_memory
	$(VERYl) test -t tb_bus_controller
	$(VERYl) test -t tb_uart16550
	$(VERYl) test -t tb_test_finisher

soc-test:
	$(PYTHON) tests/scripts/run_soc_tests.py

log:
	@for name in $(TEST); do \
		echo "========== $$name =========="; \
		cat "$(TEST_LOGS)/$$name.log"; \
	done

list:
	@for file in $(TEST_SOURCE)/*.S; do \
		basename "$$file" .S; \
	done

coremark:
	$(PYTHON) $(COREMARK_SCRIPT) $(ITERATIONS)

clean:
	rm -rf target .build $(TEST_BUILD) obj_dir

help:
	@echo "APEX_F Development Commands"
	@echo ""
	@echo "  make                  Check and run all tests"
	@echo "  make setup            Initialize submodules"
	@echo "  make check            Check Veryl source"
	@echo "  make fmt              Format Veryl source"
	@echo "  make build            Generate SystemVerilog"
	@echo "  make test             Run all RV64UI tests"
	@echo "  make unit             Run Memory, bus, UART and finisher tests"
	@echo "  make soc-test         Run pipeline flush and fault priority tests"
	@echo "  make test TEST=add    Run selected test"
	@echo "  make log TEST=add     Show test log"
	@echo "  make list             List available tests"
	@echo "  make coremark         Run CoreMark (ITERATIONS=$(ITERATIONS))"
	@echo "  make coremark ITERATIONS=10"
	@echo "  make clean            Remove build artifacts"
	@echo "  make help             Show this message"

.PHONY: gowin
gowin: build
	gw_sh fpga/gowin/build.tcl
