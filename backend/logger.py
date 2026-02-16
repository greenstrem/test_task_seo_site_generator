import sys
import inspect
from pathlib import Path
from loguru import logger


def setup_logger():
    logger.remove()

    console_format = (
        "<green>{time:HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{extra[caller_file]}</cyan>:<cyan>{extra[caller_line]}</cyan> "
        "<level>|</level> "
        "<level>{message}</level>"
    )

    logger.add(
        sys.stdout,
        format=console_format,
        level="INFO",
        colorize=True,
        backtrace=True,
        diagnose=True
    )

    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    file_format = (
        "{time:YYYY-MM-DD HH:mm:ss} | "
        "{level: <8} | "
        "{extra[caller_file]}:{extra[caller_function]}:{extra[caller_line]} | "
        "{message}"
    )

    logger.add(
        logs_dir / "debug.log",
        format=file_format,
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        encoding="utf-8"
    )

    logger.add(
        logs_dir / "app.log",
        format=file_format,
        level="INFO",
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        encoding="utf-8"
    )

    error_format = (
        "{time:YYYY-MM-DD HH:mm:ss} | "
        "{level: <8} | "
        "{extra[caller_file]}:{extra[caller_function]}:{extra[caller_line]} | "
        "{message}\n"
        "{exception}"
    )
    logger.add(
        logs_dir / "errors.log",
        format=error_format,
        level="ERROR",
        rotation="10 MB",
        retention="90 days",
        compression="zip",
        encoding="utf-8"
    )

    return logger


log = setup_logger()


class CyberLogger:
    @staticmethod
    def _get_caller_info():
        frame = inspect.currentframe()
        if frame and frame.f_back:
            caller_frame = frame.f_back.f_back
            if caller_frame:
                return {
                    "caller_file": Path(caller_frame.f_code.co_filename).name,
                    "caller_function": caller_frame.f_code.co_name,
                    "caller_line": caller_frame.f_lineno
                }
        return {
            "caller_file": "unknown",
            "caller_function": "unknown",
            "caller_line": 0
        }

    @staticmethod
    def debug(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).debug(f"🔍 {message}", *args, **kwargs)

    @staticmethod
    def info(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).info(f"ℹ️  {message}", *args, **kwargs)

    @staticmethod
    def success(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).success(f"✅ {message}", *args, **kwargs)

    @staticmethod
    def warning(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).warning(f"⚠️  {message}", *args, **kwargs)

    @staticmethod
    def error(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).error(f"❌ {message}", *args, **kwargs)

    @staticmethod
    def critical(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).critical(f"💀 {message}", *args, **kwargs)

    @staticmethod
    def api(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).info(f"📡 {message}", *args, **kwargs)

    @staticmethod
    def design(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).info(f"🎨 {message}", *args, **kwargs)

    @staticmethod
    def file(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).info(f"📄 {message}", *args, **kwargs)

    @staticmethod
    def match(message, *args, **kwargs):
        caller_info = CyberLogger._get_caller_info()
        log.bind(**caller_info).info(f"🎮 {message}", *args, **kwargs)


cyber_log = CyberLogger()
