# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_host_health_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Boundaries and failures of the host readings: exact thresholds, a trailing newline, a file that is not a number, `vcgencmd` that fails."""
import os
import subprocess
import tempfile
import unittest
from collections import namedtuple
from pathlib import Path
from unittest import mock

from hydra_umc_ops_agent import host_health
from hydra_umc_ops_agent.config import HostChecksConfig
from hydra_umc_ops_agent.host_health import (
    BackupReading, DiskReading, HostHealth, ThermalReading, collect_host_health, decode_throttled, disk_paths, read_backups,
    read_celsius, read_disk, run_vcgencmd_throttled,
)
from hydra_umc_ops_agent.incident import IncidentBatch

Usage = namedtuple("Usage", "total used free")


def _settings(**changes) -> HostChecksConfig:
    base = {"enabled": True, "disk_paths": "/data", "backup_dir": None}
    base.update(changes)
    return HostChecksConfig(**base)


def _incidents(settings, health):
    return IncidentBatch().add_host_health("cm5-a", settings, health)


def _thermal(celsius=None, now=(), past=()):
    return ThermalReading(celsius, None, tuple(now), tuple(past), False)


def _done(stdout, returncode=0):
    return subprocess.CompletedProcess(["vcgencmd", "get_throttled"], returncode, stdout, "")


class ReadDiskTests(unittest.TestCase):
    def test_the_percentage_is_rounded_to_one_decimal(self):
        reading = read_disk("/data", lambda path: Usage(3, 2, 1))
        self.assertEqual((reading.free_bytes, reading.total_bytes, reading.free_percent, reading.error), (1, 3, 33.3, None))

    def test_a_disk_of_size_zero_has_no_percentage_and_no_division_by_zero(self):
        reading = read_disk("/data", lambda path: Usage(0, 0, 0))
        self.assertEqual((reading.free_bytes, reading.total_bytes, reading.free_percent, reading.error), (0, 0, None, None))

    def test_a_failure_of_the_system_names_only_the_class_of_the_error(self):
        def refuse(path):
            raise PermissionError(13, "secret detail of the path")

        reading = read_disk("/data", refuse)
        self.assertEqual(reading, DiskReading("/data", None, None, None, "PermissionError"))
        self.assertNotIn("secret", str(reading))

    def test_a_reading_without_the_fields_or_with_a_text_that_is_not_a_number_is_an_error_not_a_crash(self):
        self.assertEqual(read_disk("/x", lambda path: object()).error, "AttributeError")
        self.assertEqual(read_disk("/x", lambda path: Usage("many", 0, 0)).error, "ValueError")
        self.assertEqual(read_disk("/x", lambda path: Usage(1000, 0, float("nan"))).error, "ValueError")


class DiskPathsTests(unittest.TestCase):
    def test_parts_are_trimmed_and_empty_ones_dropped(self):
        self.assertEqual(disk_paths(_settings(disk_paths=" / , ,/var/lib,")), ("/", "/var/lib"))
        self.assertEqual(disk_paths(_settings(disk_paths=" , ")), ())


class ReadCelsiusTests(unittest.TestCase):
    def _read(self, content: bytes):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "temp"
            target.write_bytes(content)
            return read_celsius(target)

    def test_a_final_newline_and_spaces_are_ignored(self):
        self.assertEqual(self._read(b"45500\n"), 45.5)
        self.assertEqual(self._read(b"  45500 \r\n"), 45.5)

    def test_zero_and_below_zero_are_real_readings_not_missing_ones(self):
        self.assertEqual(self._read(b"0\n"), 0.0)
        self.assertEqual(self._read(b"-5000"), -5.0)

    def test_what_is_not_a_plain_integer_is_unavailable(self):
        for content in (b"", b"\n", b"45.5", b"4.55e4", b"nan", b"inf", b"45500 1", b"\xff\xfe"):
            self.assertIsNone(self._read(content), msg=repr(content))

    def test_a_folder_instead_of_a_file_is_unavailable(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(read_celsius(Path(folder)))


class DecodeThrottledTests(unittest.TestCase):
    def test_every_bit_has_its_own_name_and_the_others_have_none(self):
        for bit, text in host_health.THROTTLED_NOW_BITS.items():
            self.assertEqual(decode_throttled(1 << bit), ((text,), ()))
        for bit, text in host_health.THROTTLED_PAST_BITS.items():
            self.assertEqual(decode_throttled(1 << bit), ((), (text,)))
        self.assertEqual(decode_throttled(0xFFF0 & ~0x0F), ((), ()), "bits between the two groups mean nothing")

    def test_all_the_known_bits_at_once(self):
        now, past = decode_throttled(0xF000F)
        self.assertEqual(len(now), 4)
        self.assertEqual(len(past), 4)


class VcgencmdTests(unittest.TestCase):
    def _run(self, result=None, error=None, which="/usr/bin/vcgencmd"):
        run = mock.Mock(side_effect=error) if error is not None else mock.Mock(return_value=result)
        with mock.patch.object(host_health.shutil, "which", return_value=which), mock.patch.object(host_health.subprocess, "run", run):
            return run_vcgencmd_throttled(2.5), run

    def test_a_valid_answer_is_read_in_hexadecimal_with_a_final_newline(self):
        value, run = self._run(_done("throttled=0x50005\n"))
        self.assertEqual(value, 0x50005)
        self.assertEqual(run.call_args.args[0], ["/usr/bin/vcgencmd", "get_throttled"])
        self.assertEqual(run.call_args.kwargs["timeout"], 2.5)
        self.assertIs(run.call_args.kwargs["check"], False)

    def test_zero_is_a_reading_not_a_missing_one(self):
        self.assertEqual(self._run(_done("throttled=0x0\n"))[0], 0)

    def test_without_the_command_it_is_never_run(self):
        value, run = self._run(_done("throttled=0x0"), which=None)
        self.assertIsNone(value)
        run.assert_not_called()

    def test_a_timeout_or_an_error_of_the_system_is_unavailable(self):
        self.assertIsNone(self._run(error=subprocess.TimeoutExpired("vcgencmd", 2.5))[0])
        self.assertIsNone(self._run(error=OSError("gone"))[0])

    def test_a_failing_command_is_unavailable_even_if_it_printed_a_value(self):
        self.assertIsNone(self._run(_done("throttled=0x4", returncode=1))[0])

    def test_anything_else_than_the_expected_line_is_unavailable(self):
        for text in ("", "\n", "throttled=0x", "throttled=0xzz", "throttled=4", "THROTTLED=0x4", "x throttled=0x4", "throttled=0x-4"):
            self.assertIsNone(self._run(_done(text))[0], msg=repr(text))

    def test_an_empty_stdout_that_is_none_is_unavailable(self):
        self.assertIsNone(self._run(subprocess.CompletedProcess([], 0, None, None))[0])


class ReadBackupsTests(unittest.TestCase):
    def test_the_age_is_in_days_with_two_decimals_and_never_negative(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "a.tar"
            target.write_bytes(b"x")
            os.utime(target, (1000.0, 1000.0))
            self.assertEqual(read_backups(folder, 1000.0 + 86400.0 * 1.5, "*").newest_age_days, 1.5)
            self.assertEqual(read_backups(folder, 1000.0 + 86400.0 / 3, "*").newest_age_days, 0.33)
            self.assertEqual(read_backups(folder, 400.0, "*").newest_age_days, 0.0, "a file from the future is age 0, not negative")

    def test_the_newest_file_decides_the_age(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, when in (("old", 1000.0), ("new", 50000.0), ("mid", 20000.0)):
                (Path(folder) / name).write_bytes(b"x")
                os.utime(Path(folder) / name, (when, when))
            reading = read_backups(folder, 50000.0 + 86400.0, "*")
            self.assertEqual((reading.count, reading.newest_age_days), (3, 1.0))

    def test_folders_do_not_count_as_backups(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "sub.tar").mkdir()
            reading = read_backups(folder, 1.0, "*.tar")
            self.assertEqual((reading.count, reading.newest_age_days, reading.error), (0, None, None))

    def test_an_empty_folder_has_no_age(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(read_backups(folder, 1.0, "*"), BackupReading(folder, 0, None, None))

    def test_a_path_that_is_a_file_is_reported_as_missing_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "file"
            target.write_bytes(b"x")
            reading = read_backups(str(target), 1.0, "*")
            self.assertEqual((reading.count, reading.newest_age_days), (None, None))
            self.assertEqual(reading.error, "the backup folder does not exist")

    def test_a_file_that_disappears_between_the_listing_and_the_stat_is_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a").write_bytes(b"x")
            real_stat = Path.stat

            def stat(self, *args, **kwargs):
                if self.name == "a":
                    raise FileNotFoundError(2, "gone")
                return real_stat(self, *args, **kwargs)

            with mock.patch.object(Path, "stat", stat), mock.patch.object(Path, "is_file", lambda self: True):
                reading = read_backups(folder, 1.0, "*")
            self.assertEqual((reading.count, reading.newest_age_days, reading.error), (1, None, None))


class ReadingsThatCannotCrashTests(unittest.TestCase):
    def test_an_infinite_size_is_an_error_not_an_overflow(self):
        self.assertEqual(read_disk("/x", lambda path: Usage(1000, 0, float("inf"))).error, "OverflowError")
        self.assertEqual(read_disk("/x", lambda path: Usage(float("inf"), 0, 5)).error, "OverflowError")

    def test_a_pattern_the_listing_refuses_is_an_error_of_the_backup_reading(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(read_backups(folder, 1.0, "/etc/*").error, "NotImplementedError")
            self.assertEqual(read_backups(folder, 1.0, "").error, "ValueError")

    def test_such_a_pattern_becomes_an_incident_and_does_not_stop_the_collection(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = _settings(backup_dir=folder, backup_pattern="/etc/*")
            health = collect_host_health(
                settings, usage=lambda path: Usage(10, 5, 5), thermal_file=Path("/nonexistent/temp"),
                throttled=lambda timeout: None, clock=lambda: 0.0)
            found = _incidents(settings, health)
            self.assertEqual(len(found), 1)
            self.assertIn("cannot be read (NotImplementedError)", found[0].symptom)


class CollectTests(unittest.TestCase):
    def test_the_throttling_command_is_not_run_when_the_check_is_off(self):
        calls = []
        health = collect_host_health(
            _settings(check_throttling=False), usage=lambda path: Usage(10, 5, 5), thermal_file=Path("/nonexistent/temp"),
            throttled=lambda timeout: calls.append(timeout) or 4, clock=lambda: 0.0)
        self.assertEqual(calls, [])
        self.assertFalse(health.thermal.vcgencmd_available)
        self.assertIsNone(health.thermal.throttled_raw)

    def test_the_timeout_of_the_configuration_is_the_one_passed(self):
        calls = []
        collect_host_health(
            _settings(vcgencmd_timeout_seconds=7.5), usage=lambda path: Usage(10, 5, 5), thermal_file=Path("/nonexistent/temp"),
            throttled=lambda timeout: calls.append(timeout) or 0, clock=lambda: 0.0)
        self.assertEqual(calls, [7.5])

    def test_a_raw_value_of_zero_still_counts_as_available(self):
        health = collect_host_health(
            _settings(), usage=lambda path: Usage(10, 5, 5), thermal_file=Path("/nonexistent/temp"),
            throttled=lambda timeout: 0, clock=lambda: 0.0)
        self.assertTrue(health.thermal.vcgencmd_available)
        self.assertEqual((health.thermal.throttled_now, health.thermal.throttled_past), ((), ()))

    def test_an_empty_backup_directory_in_the_settings_means_the_check_is_off(self):
        health = collect_host_health(
            _settings(backup_dir=""), usage=lambda path: Usage(10, 5, 5), thermal_file=Path("/nonexistent/temp"),
            throttled=lambda timeout: None, clock=lambda: 0.0)
        self.assertIsNone(health.backups)

    def test_a_failing_disk_does_not_stop_the_others(self):
        def usage(path):
            if path == "/bad":
                raise OSError("no")
            return Usage(100, 50, 50)

        health = collect_host_health(
            _settings(disk_paths="/bad,/good"), usage=usage, thermal_file=Path("/nonexistent/temp"),
            throttled=lambda timeout: None, clock=lambda: 0.0)
        self.assertEqual([(d.path, d.error, d.free_percent) for d in health.disks], [("/bad", "OSError", None), ("/good", None, 50.0)])


class ThresholdBoundaryTests(unittest.TestCase):
    """A reading exactly on a threshold already counts (the checks use <= for the disk and >= for the temperature)."""

    def _disk(self, percent):
        return HostHealth((DiskReading("/data", 1, 100, percent),), _thermal(), None)

    def test_the_disk_exactly_on_each_threshold(self):
        settings = _settings(disk_warn_free_percent=15.0, disk_critical_free_percent=5.0)
        self.assertEqual(_incidents(settings, self._disk(15.1)), [])
        self.assertEqual([i.severity for i in _incidents(settings, self._disk(15.0))], ["warning"])
        self.assertEqual([i.severity for i in _incidents(settings, self._disk(5.1))], ["warning"])
        self.assertEqual([i.severity for i in _incidents(settings, self._disk(5.0))], ["critical"])
        self.assertEqual([i.severity for i in _incidents(settings, self._disk(0.0))], ["critical"])

    def test_a_disk_with_no_reading_makes_no_incident_even_with_the_thresholds_at_the_top(self):
        settings = _settings(disk_warn_free_percent=100.0, disk_critical_free_percent=100.0)
        health = HostHealth((DiskReading("/data", None, None, None, "OSError"),), _thermal(), None)
        self.assertEqual(_incidents(settings, health), [])

    def test_the_temperature_exactly_on_each_threshold(self):
        settings = _settings(temperature_warn_celsius=75.0, temperature_critical_celsius=85.0)
        for celsius, expected in ((74.9, []), (75.0, ["warning"]), (84.9, ["warning"]), (85.0, ["critical"])):
            found = _incidents(settings, HostHealth((), _thermal(celsius), None))
            self.assertEqual([i.severity for i in found], expected, msg=str(celsius))

    def test_a_temperature_of_zero_is_a_reading_and_makes_no_incident(self):
        found = _incidents(_settings(), HostHealth((), _thermal(0.0), None))
        self.assertEqual(found, [])

    def test_the_backup_count_and_the_age_exactly_on_their_limits(self):
        settings = _settings(backup_dir="/b", backup_min_count=2, backup_max_age_days=3.0)

        def health(count, age):
            return HostHealth((), _thermal(), BackupReading("/b", count, age))

        self.assertEqual(_incidents(settings, health(2, 3.0)), [], "exactly the minimum count and exactly the maximum age are fine")
        self.assertEqual(len(_incidents(settings, health(1, 1.0))), 1)
        self.assertEqual(len(_incidents(settings, health(2, 3.01))), 1)
        both = _incidents(settings, health(1, 9.0))
        self.assertEqual(len(both), 1, "count and age problems share one incident")
        self.assertIn("1 backup(s) found", both[0].symptom)
        self.assertIn("day(s) old", both[0].symptom)

    def test_backups_without_any_file_have_no_age_to_complain_about(self):
        settings = _settings(backup_dir="/b", backup_min_count=0, backup_max_age_days=3.0)
        self.assertEqual(_incidents(settings, HostHealth((), _thermal(), BackupReading("/b", 0, None))), [])

    def test_past_flags_alone_make_no_incident_and_the_current_ones_do(self):
        self.assertEqual(_incidents(_settings(), HostHealth((), _thermal(None, (), ("throttling has occurred",)), None)), [])
        found = _incidents(_settings(), HostHealth((), _thermal(None, ("throttled now", "under-voltage now")), None))
        self.assertEqual(len(found), 1)
        self.assertIn("throttled now, under-voltage now", found[0].symptom)


class ToDictTests(unittest.TestCase):
    def test_the_unavailable_readings_are_null_and_the_names_are_camel_case(self):
        health = HostHealth((DiskReading("/d", None, None, None, "OSError"),), _thermal(), None)
        data = health.to_dict()
        self.assertEqual(data["disks"], [{"path": "/d", "freeBytes": None, "totalBytes": None, "freePercent": None, "error": "OSError"}])
        self.assertEqual(data["thermal"], {"celsius": None, "throttledRaw": None, "throttledNow": [], "throttledPast": [], "vcgencmdAvailable": False})
        self.assertIsNone(data["backups"])
        with_backups = HostHealth((), _thermal(), BackupReading("/b", 2, 0.5)).to_dict()
        self.assertEqual(with_backups["backups"], {"directory": "/b", "count": 2, "newestAgeDays": 0.5, "error": None})


if __name__ == "__main__":
    unittest.main()
