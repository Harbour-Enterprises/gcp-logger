# test_custom_logger.py
import logging

import pytest

from gcp_logger.custom_logger import CustomLogger


@pytest.fixture
def custom_logger():
    """Create a CustomLogger instance."""
    return CustomLogger("test_logger")


def test_custom_logger_initialization(custom_logger):
    """Test basic logger initialization."""
    assert isinstance(custom_logger, CustomLogger)
    assert custom_logger.name == "test_logger"


def test_custom_log_levels():
    """Test custom log levels are properly registered."""
    assert hasattr(logging, "NOTICE")
    assert hasattr(logging, "ALERT")
    assert hasattr(logging, "EMERGENCY")
    assert logging.getLevelName(CustomLogger.NOTICE) == "NOTICE"
    assert logging.getLevelName(CustomLogger.ALERT) == "ALERT"
    assert logging.getLevelName(CustomLogger.EMERGENCY) == "EMERGENCY"


@pytest.fixture
def records(custom_logger):
    """Collect the records the logger emits."""
    collected = []
    handler = logging.Handler()
    handler.emit = collected.append
    custom_logger.addHandler(handler)
    return collected


@pytest.mark.parametrize("method", ["notice", "alert", "emergency"])
def test_exc_info_true_logs_the_current_exception(custom_logger, records, method):
    """exc_info=True attaches the exception being handled."""
    error = ValueError("boom")
    try:
        raise error
    except ValueError:
        getattr(custom_logger, method)("failed", exc_info=True)

    assert records[0].exc_info == (ValueError, error, error.__traceback__)
    assert "ValueError: boom" in logging.Formatter().format(records[0])


def test_exc_info_accepts_an_exception(custom_logger, records):
    """exc_info accepts an exception instance outside an except block."""
    error = ValueError("boom")
    custom_logger.alert("failed", exc_info=error)
    assert records[0].exc_info == (ValueError, error, None)


def test_stack_info_ends_at_the_caller(custom_logger, records):
    """stack_info=True records the stack up to the logging call."""
    custom_logger.alert("failed", stack_info=True)
    assert records[0].stack_info.startswith("Stack (most recent call last):\n")
    assert records[0].stack_info.endswith('custom_logger.alert("failed", stack_info=True)')
    assert records[0].funcName == "test_stack_info_ends_at_the_caller"


def test_extra_and_keyword_fields_are_set_on_the_record(custom_logger, records):
    """Fields can be passed through extra or as plain keyword arguments."""
    custom_logger.notice("done", extra={"order": 1}, attempt=2)
    assert (records[0].order, records[0].attempt) == (1, 2)
    assert not records[0].exc_info
    assert records[0].stack_info is None
